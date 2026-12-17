"""Support for downloaded (not recorded) TV series episodes in the movie list.

Recordings made by enigma2 always have a ".meta" file with the recorded
service in it, so a video file without one is treated as downloaded. For
those files this module can:

- work out the series title from the file name (e.g. "Show.Name.S01E02.mkv"),
so the movie list can group the episodes into a collection, together with
recordings of the same show;
- optionally look the episode up on TVMaze in a background thread and save the
result as a standard enigma2 ".eit" file, which the existing C++ service code
then reads like the .eit of a recording.
"""

from html import unescape
from json import loads
from os import listdir, path, rename, remove, replace, stat
from queue import Queue
from re import IGNORECASE, compile as reCompile, sub
from string import capwords
from struct import pack, unpack
from threading import Lock, Thread
from time import gmtime, sleep, time
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

VIDEO_EXTENSIONS = frozenset((".mp4", ".mkv", ".m4v", ".avi", ".mov", ".ts", ".webm", ".mpg", ".mpeg", ".wmv"))

# "Show.Name.S01E02", "Show Name - 1x02", "Show Name Series 1 Episode 2" and,
# without a season, "Show Name - Ep4", "Show Name Episode 4" or "Show Name Part 2".
EPISODE_PATTERN = reCompile(
	r"^(?P<show>.+?)[\s._-]+(?:"
	r"s(?P<s1>\d{1,2})[\s._-]?e(?P<e1>\d{1,3})"  # S01E02, S01.E02
	r"|(?P<s2>\d{1,2})x(?P<e2>\d{1,3})"  # 1x02
	r"|(?:series|season)[\s._-]*(?P<s3>\d{1,2})[\s._-]*(?:episode|ep|part)[\s._-]*(?P<e3>\d{1,3})"  # Series 1 Episode 2
	r"|(?:episode|ep|part)[\s._-]*(?P<e4>\d{1,3})"  # Ep4, Episode 4, Part 2 (season unknown)
	r")(?!\d)",
	IGNORECASE)
BRACKETED_PATTERN = reCompile(r"\[[^\]]*\]|\{[^}]*\}")
# Language codes catch-up and IPTV services put in front of titles ("EN Show Name").
LANGUAGE_CODES = ("EN", "UK", "US", "AU", "CA", "FR", "DE", "ES", "IT", "AR")
# For renaming files the code has to be in capitals, so "It Follows.mp4" or "Us.mp4" are left alone.
# Any "|", ":" or "-" after the code is removed too: "EN | Show.mp4", "EN: Show.mp4", "EN - Show.mp4".
FILE_LANGUAGE_PREFIX_PATTERN = reCompile(r"^(?:%s)(?:\s*[|:-]+\s*|\s+)(?=\S)" % "|".join(LANGUAGE_CODES))
RENAME_SETTLE_TIME = 120  # Seconds a file has to be unchanged before it is renamed, so a download in progress is left alone.

RECORDING_NAME_PREFIX_PATTERN = reCompile(r"^\d{8}\s+\d{4}\s+-\s+[^-]+-\s+")  # "20261114 2057 - BBC One HD - "

# "New:" style prefixes broadcasters put in front of titles. They are removed from
# the collection name, so "New: Show" is grouped with "Show", and from the search.
TITLE_PREFIX_PATTERN = reCompile(r"^(?:all\s+new|brand\s+new|new|premiere|live|repeat)\s*:\s*", IGNORECASE)
SEARCH_LANGUAGE_PATTERN = reCompile(r"^(?:%s)\s+" % "|".join(LANGUAGE_CODES), IGNORECASE)
SEARCH_BRACKETS_PATTERN = reCompile(r"\[[^\]]*\]|\([^\)]*\)")
SEARCH_RELEASE_TAGS_PATTERN = reCompile(
	r"\b(?:2160p|1080p|1080i|720p|576p|480p|4k|uhd|fhd|hd|sd|"
	r"web[- ]?dl|web[- ]?rip|web|hdtv|pdtv|dvdrip|bdrip|brrip|bluray|blu[- ]?ray|remux|"
	r"x264|x265|h\.?264|h\.?265|hevc|avc|xvid|divx|av1|"
	r"aac(?:2\.0)?|ac3|eac3|ddp?5\.1|dd5\.1|dts(?:-hd)?|atmos|mp3|flac|"
	r"10bit|8bit|hdr10?\+?|dv|dolby\s*vision|sdr|"
	r"proper|repack|rerip|internal|extended|uncut|uncensored|director'?s\s*cut|multi|dual\s*audio)\b.*$",
	IGNORECASE)
SEARCH_YEARS_PATTERN = reCompile(r"(?:\s+\(?\d{4}\)?)+")

TVMAZE_API = "https://api.tvmaze.com"
REQUEST_TIMEOUT = 10  # Seconds.
REQUEST_INTERVAL = 0.6  # Seconds between requests, TVMaze allows 20 requests per 10 seconds.
USER_AGENT = "enigma2-movielist"
EIT_READ_LIMIT = 4096  # eServiceEvent::parseFrom() reads at most this many bytes.


def stripTitlePrefixes(title):
	"""Title without "New:" style prefixes, unchanged if nothing would be left."""
	return TITLE_PREFIX_PATTERN.sub("", title).strip() or title


def getSearchTitle(show):
	"""Show name as searched on TVMaze, without prefixes, language codes, release tags and years."""
	title = TITLE_PREFIX_PATTERN.sub("", show)
	title = SEARCH_LANGUAGE_PATTERN.sub("", title)
	title = SEARCH_BRACKETS_PATTERN.sub(" ", title)
	title = SEARCH_RELEASE_TAGS_PATTERN.sub("", title)
	title = SEARCH_YEARS_PATTERN.sub("", title)
	title = sub(r"\s+", " ", title).strip(" -_:")
	return title or show


def parseEpisode(fileName):
	"""Return (show, season, episode) for an episode file name, or None.

	season is None when the file name only has an episode number.
	"""
	base = path.splitext(path.basename(fileName))[0]
	base = RECORDING_NAME_PREFIX_PATTERN.sub("", base.strip())
	base = BRACKETED_PATTERN.sub(" ", base).strip()
	match = EPISODE_PATTERN.match(base)
	if not match:
		return None
	show = sub(r"[._]+", " ", match.group("show"))
	show = sub(r"\s+", " ", show).strip(" -:")
	if not show:
		return None
	if show.islower():
		show = capwords(show)
	season = match.group("s1") or match.group("s2") or match.group("s3")
	season = int(season) if season else None
	episode = int(match.group("e1") or match.group("e2") or match.group("e3") or match.group("e4"))
	return show, season, episode


def isDownloadedVideo(filePath):
	"""True for a video file that was not recorded by enigma2."""
	if not filePath or path.splitext(filePath)[1].lower() not in VIDEO_EXTENSIONS:
		return False
	try:
		with open(filePath + ".meta", "r", encoding="utf-8", errors="ignore") as fd:
			serviceRef = fd.readline().strip()
	except OSError:
		return True  # No .meta file.
	# enigma2 also writes a .meta for a .ts file it did not record, e.g. when
	# eStaticServiceDVBPVRInformation::getLength() caches the length. That one
	# has an empty service reference ("1:0:0:0:0:0:0:0:0:0:"), a recording has
	# a real one with a service id, transport stream id, network id or namespace.
	fields = serviceRef.split(":")
	return len(fields) < 7 or all(field in ("", "0") for field in fields[3:7])


def getDownloadedSeriesTitle(filePath):
	"""Series title of a downloaded episode, or None if the file is not one."""
	if not filePath:
		return None
	parsed = parseEpisode(filePath)  # Cheap regex first, the file system check only for matches.
	if parsed and isDownloadedVideo(filePath):
		return parsed[0]
	return None


def eitPathFor(filePath):
	return path.splitext(filePath)[0] + ".eit"


def hasUsableEit(filePath):
	"""True if the file has an .eit that enigma2 can read.

	An earlier version of this feature wrote .eit files with a 14 byte EIT
	section header in front of the event (table id 0x4E, section syntax 0xF,
	service id 1, version byte 0xC1, ending in 00 4E). enigma2 reads an .eit
	from the first byte, so those files show nothing and are replaced.
	"""
	try:
		with open(eitPathFor(filePath), "rb") as fd:
			head = fd.read(14)
	except OSError:
		return False
	return not (len(head) == 14 and head[0] == 0x4E and head[1] & 0xF0 == 0xF0 and head[3:6] == b"\x00\x01\xC1" and head[12:14] == b"\x00\x4E")


# EIT file creation. The layout is the same as eEPGCache::saveEventToFile() writes
# for recordings: one EIT event (12 byte header + descriptor loop), no section header.

def _dvbText(text, maxBytes):
	"""Encode as DVB UTF-8 text (0x15 prefix), truncated on a character boundary."""
	data = text.encode("utf-8")[:maxBytes - 1].decode("utf-8", "ignore").encode("utf-8")
	return b"\x15" + data


def _splitUtf8(text, chunkBytes):
	"""Split text into UTF-8 chunks of at most chunkBytes without breaking a character."""
	chunks = []
	current = b""
	for char in text:
		encoded = char.encode("utf-8")
		if len(current) + len(encoded) > chunkBytes:
			chunks.append(current)
			current = b""
		current += encoded
	if current:
		chunks.append(current)
	return chunks


def _bcd(value):
	return ((value // 10) << 4) | (value % 10)


def buildEit(eventName, shortText, extendedText, begin, duration=0, eventId=1, language=b"eng"):
	utc = gmtime(begin)
	year, month, day = utc.tm_year - 1900, utc.tm_mon, utc.tm_mday
	leap = 1 if month <= 2 else 0
	mjd = 14956 + day + int((year - leap) * 365.25) + int((month + 1 + leap * 12) * 30.6001)
	duration = max(0, min(int(duration), 99 * 3600 + 59 * 60 + 59))
	hours, rest = divmod(duration, 3600)
	minutes, seconds = divmod(rest, 60)

	# Short event descriptor (0x4D): language(3) + name length(1) + name + text length(1) + text <= 255.
	name = _dvbText(eventName, 120)
	text = _dvbText(shortText, 255 - 5 - len(name))
	payload = language + bytes((len(name),)) + name + bytes((len(text),)) + text
	descriptors = bytes((0x4D, len(payload))) + payload

	# Extended event descriptors (0x4E): number/last(1) + language(3) + items length(1) + text length(1) + text <= 255.
	# Each chunk is decoded separately by enigma2, so each one needs its own 0x15 prefix.
	space = EIT_READ_LIMIT - 12 - len(descriptors)
	maxChunks = min(16, space // 257)  # 4 bit descriptor numbers, and stay inside the read limit.
	chunks = _splitUtf8(extendedText, 248)[:maxChunks]
	for number, chunk in enumerate(chunks):
		chunk = b"\x15" + chunk
		payload = bytes(((number << 4) | (len(chunks) - 1),)) + language + b"\x00" + bytes((len(chunk),)) + chunk
		descriptors += bytes((0x4E, len(payload))) + payload

	header = pack(">HHBBBBBBH", eventId & 0xFFFF, mjd, _bcd(utc.tm_hour), _bcd(utc.tm_min), _bcd(utc.tm_sec), _bcd(hours), _bcd(minutes), _bcd(seconds), (4 << 13) | len(descriptors))  # Running status 4 = running.
	return header + descriptors


def stripLanguagePrefixes(folder, skipPath=None):
	"""Remove a language code from the start of downloaded video file names.

	"EN | Show Name Season 1 Episode 2.mp4" becomes "Show Name Season 1 Episode 2.mp4".
	Side files with the same name (.eit, .srt, .meta, .cuts, ...) are renamed with it.
	Recordings, files still being written, skipPath (the file playing now) and renames
	that would overwrite an existing file are skipped. Returns True if anything was renamed.
	"""
	try:
		entries = listdir(folder)
	except OSError:
		return False
	now = time()
	done = set()
	renamed = False
	for entry in entries:
		match = FILE_LANGUAGE_PREFIX_PATTERN.match(entry)
		if not match or entry in done or entry[match.end():].startswith("."):  # Nothing but the code before the extension.
			continue
		filePath = path.join(folder, entry)
		if filePath == skipPath or not isDownloadedVideo(filePath):
			continue
		try:
			if now - stat(filePath).st_mtime < RENAME_SETTLE_TIME:
				continue
		except OSError:
			continue
		stem = path.splitext(entry)[0] + "."
		group = [x for x in entries if x.startswith(stem) and x not in done]
		targets = [x[match.end():] for x in group]
		if any(path.exists(path.join(folder, x)) for x in targets):
			print("[DownloadedSeries] Not renaming '%s', a file without the language code already exists." % entry)
			continue
		for old, new in zip(group, targets):
			try:
				rename(path.join(folder, old), path.join(folder, new))
				renamed = True
			except OSError as err:
				print("[DownloadedSeries] Unable to rename '%s': %s" % (old, err))
			done.add(old)
	return renamed


# Durations of downloaded videos. servicemp3 only knows the length of a media file
# from its .meta file or, when there is none, a CUT_TYPE_LENGTH entry in its .cuts
# file. Downloads usually have neither (or a .meta without a length), so the movie
# list showed no duration. The duration is read from the file header (MP4/MOV
# "mvhd", Matroska/WebM "Info") and stored where servicemp3 will look for it.

MP4_EXTENSIONS = frozenset((".mp4", ".m4v", ".mov"))
MATROSKA_EXTENSIONS = frozenset((".mkv", ".webm"))
CUT_ENTRY_SIZE = 12  # 64 bit position + 32 bit type.
CUT_TYPE_LENGTH = 5
META_LENGTH_LINE = 5  # Line of the length (in 1/90000 s) in a .meta file, see eDVBMetaParser::parseMeta().
PTS_PER_SECOND = 90000
durationFailed = set()  # Files whose duration could not be read or stored, not tried again this session.


def _mp4Boxes(fd, start, end):
	position = start
	while position + 8 <= end:
		fd.seek(position)
		header = fd.read(8)
		if len(header) < 8:
			return
		size, kind = unpack(">I4s", header)
		headerSize = 8
		if size == 1:  # 64 bit size follows.
			extended = fd.read(8)
			if len(extended) < 8:
				return
			size = unpack(">Q", extended)[0]
			headerSize = 16
		elif size == 0:  # Box runs to the end.
			size = end - position
		if size < headerSize:
			return
		yield kind, position + headerSize, position + size
		position += size


def _mp4Duration(fd, fileSize):
	for kind, start, end in _mp4Boxes(fd, 0, fileSize):
		if kind == b"moov":
			for childKind, childStart, childEnd in _mp4Boxes(fd, start, end):
				if childKind == b"mvhd":
					fd.seek(childStart)
					data = fd.read(32)
					if len(data) >= 32 and data[0] == 1:
						timescale, duration = unpack(">IQ", data[20:32])
					elif len(data) >= 20:
						timescale, duration = unpack(">II", data[12:20])
					else:
						return None
					if timescale and duration not in (0, 0xFFFFFFFF, 0xFFFFFFFFFFFFFFFF):
						return duration / timescale
					return None
			return None
	return None


def _readVint(fd, keepMarker):
	first = fd.read(1)
	if not first:
		return None, 0
	byte = first[0]
	length = 1
	mask = 0x80
	while length <= 8 and not byte & mask:
		mask >>= 1
		length += 1
	if length > 8:
		return None, 0
	rest = fd.read(length - 1)
	if len(rest) < length - 1:
		return None, 0
	value = byte if keepMarker else byte & (mask - 1)
	unknown = not keepMarker and value == mask - 1 and all(x == 0xFF for x in rest)
	for x in rest:
		value = (value << 8) | x
	return (-1 if unknown else value), length


def _matroskaElements(fd, start, end):
	position = start
	while position < end:
		fd.seek(position)
		elementId, idLength = _readVint(fd, True)
		size, sizeLength = _readVint(fd, False)
		if elementId is None or size is None:
			return
		dataStart = position + idLength + sizeLength
		dataEnd = end if size < 0 else dataStart + size
		yield elementId, dataStart, dataEnd
		if size < 0:  # Unknown size, can't skip it.
			return
		position = dataEnd


def _matroskaDuration(fd, fileSize):
	for elementId, start, end in _matroskaElements(fd, 0, fileSize):
		if elementId == 0x18538067:  # Segment
			for childId, childStart, childEnd in _matroskaElements(fd, start, end):
				if childId == 0x1549A966:  # Info
					scale, duration = 1000000, None
					for infoId, infoStart, infoEnd in _matroskaElements(fd, childStart, childEnd):
						if infoId in (0x2AD7B1, 0x4489) and infoEnd - infoStart <= 8:
							fd.seek(infoStart)
							data = fd.read(infoEnd - infoStart)
							if infoId == 0x2AD7B1:  # TimestampScale, nanoseconds per tick.
								scale = int.from_bytes(data, "big") or scale
							elif len(data) in (4, 8):  # Duration in ticks, a float.
								duration = unpack(">f" if len(data) == 4 else ">d", data)[0]
					return duration * scale / 1000000000 if duration and duration > 0 else None
				if childId == 0x1F43B675:  # Cluster, Info always comes before the first one.
					return None
			return None
	return None


def getMediaDuration(filePath):
	"""Duration in seconds of an MP4/MOV or Matroska/WebM file, or None.

	The format is taken from the first bytes, not the extension: some downloaders
	save Matroska files with an .mp4 extension.
	"""
	try:
		with open(filePath, "rb") as fd:
			head = fd.read(12)
			if head[:4] == b"\x1a\x45\xdf\xa3":  # EBML header, Matroska or WebM.
				reader = _matroskaDuration
			elif head[4:8] in (b"ftyp", b"moov", b"mdat", b"free", b"skip", b"wide", b"pnot"):
				reader = _mp4Duration
			else:
				return None
			return reader(fd, stat(filePath).st_size)
	except (OSError, ValueError, OverflowError) as err:
		print("[DownloadedSeries] Unable to read the duration of '%s': %s" % (filePath, err))
		return None


def _writeFile(filePath, data):
	tempPath = filePath + ".tmp"
	try:
		with open(tempPath, "wb") as fd:
			fd.write(data)
		replace(tempPath, filePath)
		return True
	except OSError as err:
		print("[DownloadedSeries] Unable to write '%s': %s" % (filePath, err))
		try:
			remove(tempPath)
		except OSError:
			pass
		return False


def _storeDurationInMeta(filePath, metaPath):
	"""Fill in the length line of a .meta file that has none. eStaticServiceMP3Info::getLength()
	takes the length from the .meta when there is one and never looks at the .cuts file."""
	try:
		with open(metaPath, "rb") as fd:
			lines = fd.read().decode("utf-8", "surrogateescape").splitlines()
	except OSError:
		durationFailed.add(filePath)
		return False
	if len(lines) > META_LENGTH_LINE and lines[META_LENGTH_LINE].strip().isdigit() and int(lines[META_LENGTH_LINE]) > 0:
		return False
	seconds = getMediaDuration(filePath)
	if not seconds:
		durationFailed.add(filePath)
		return False
	lines += [""] * (META_LENGTH_LINE + 1 - len(lines))
	lines[META_LENGTH_LINE] = str(int(seconds * PTS_PER_SECOND))
	if _writeFile(metaPath, ("\n".join(lines) + "\n").encode("utf-8", "surrogateescape")):
		return True
	durationFailed.add(filePath)
	return False


def storeDuration(filePath):
	"""Store the duration of an MP4/MKV file where enigma2 can show it.

	With a .meta file it goes in its length line. Otherwise it is added to the .cuts file,
	at the end, because eServiceMP3::loadCuesheet() stops reading at the first entry with
	a type above 3. Playback saves the .cuts file without it, so it is added again the next
	time the list is loaded. Returns True if it was written.
	"""
	extension = path.splitext(filePath)[1].lower()
	if extension not in MP4_EXTENSIONS and extension not in MATROSKA_EXTENSIONS or filePath in durationFailed:
		return False
	metaPath = filePath + ".meta"
	if path.exists(metaPath):
		return _storeDurationInMeta(filePath, metaPath)
	cutsPath = filePath + ".cuts"
	try:
		with open(cutsPath, "rb") as fd:
			cuts = fd.read()
	except FileNotFoundError:
		cuts = b""
	except OSError:
		durationFailed.add(filePath)
		return False
	cuts = cuts[:len(cuts) - len(cuts) % CUT_ENTRY_SIZE]
	for offset in range(0, len(cuts), CUT_ENTRY_SIZE):
		if unpack(">I", cuts[offset + 8:offset + 12])[0] == CUT_TYPE_LENGTH:
			return False
	seconds = getMediaDuration(filePath)
	if not seconds:
		durationFailed.add(filePath)
		return False
	if _writeFile(cutsPath, cuts + pack(">QI", int(seconds * PTS_PER_SECOND), CUT_TYPE_LENGTH)):
		return True
	durationFailed.add(filePath)
	return False


# TVMaze lookup, done on a single background thread.

class EpisodeInfoFetcher:
	def __init__(self):
		self.queue = Queue()
		self.lock = Lock()
		self.seen = set()  # Files queued this session, so a failed lookup is not repeated on every list reload.
		self.shows = {}  # Lower case show name -> TVMaze show dict with embedded episodes, or None if not found.
		self.thread = None

	def request(self, filePath):
		if not filePath or hasUsableEit(filePath):
			return
		with self.lock:
			if filePath in self.seen:
				return
			self.seen.add(filePath)
			if self.thread is None:
				self.thread = Thread(target=self.run, name="DownloadedSeriesEit", daemon=True)
				self.thread.start()
		self.queue.put(filePath)

	def run(self):
		while True:
			filePath = self.queue.get()
			try:
				self.process(filePath)
			except Exception as err:
				print("[DownloadedSeries] Episode lookup failed for '%s': %s" % (filePath, err))

	def process(self, filePath):
		parsed = parseEpisode(filePath)
		eitPath = eitPathFor(filePath)
		if not parsed or hasUsableEit(filePath) or not isDownloadedVideo(filePath):
			return
		show, season, episode = parsed
		showData = self.getShow(show)
		if not showData:
			return
		episodes = showData.get("_embedded", {}).get("episodes", [])
		candidates = [x for x in episodes if x.get("number") == episode and (season is None or x.get("season") == season)]
		if season is None and len(candidates) > 1:  # Episode number only and more than one season has it: assume season 1.
			candidates = [x for x in candidates if x.get("season") == 1]
		label = "Ep%d" % episode if season is None else "S%02dE%02d" % (season, episode)
		if not candidates:
			print("[DownloadedSeries] No TVMaze data for '%s' %s." % (show, label))
			return
		episodeData = candidates[0]
		if season is None:
			season = episodeData.get("season")
			label = "S%02dE%02d" % (season, episode) if isinstance(season, int) else label
		title = label
		if episodeData.get("name"):
			title = "%s - %s" % (title, episodeData["name"])
		summary = unescape(sub(r"<[^>]+>", "", episodeData.get("summary") or "")).strip()
		duration = (episodeData.get("runtime") or showData.get("runtime") or 0) * 60
		if not path.exists(filePath):  # Deleted while we were waiting for the network.
			return
		data = buildEit(showData.get("name") or show, title, summary, stat(filePath).st_mtime, duration, episodeData.get("id") or 1)
		tempPath = eitPath + ".tmp"
		try:
			with open(tempPath, "wb") as fd:
				fd.write(data)
			replace(tempPath, eitPath)
		except OSError as err:
			print("[DownloadedSeries] Unable to write '%s': %s" % (eitPath, err))
			try:
				remove(tempPath)
			except OSError:
				pass

	def getShow(self, show):
		key = show.lower()
		if key in self.shows:
			return self.shows[key]
		query = getSearchTitle(show)
		try:
			data = self.getJson("singlesearch/shows", {"q": query, "embed": "episodes"})
		except HTTPError as err:
			if err.code != 404:  # Anything but "not found" (e.g. 429 rate limit) may work next time.
				raise
			# No exact match, take the best result of the fuzzy search and get its episodes.
			results = self.getJson("search/shows", {"q": query})
			data = results[0].get("show") if results else None
			if data and data.get("id"):
				data = self.getJson("shows/%d" % data["id"], {"embed": "episodes"})
		self.shows[key] = data  # Only cache answers, network errors raise above and are retried next session.
		return data

	def getJson(self, endpoint, parameters):
		sleep(REQUEST_INTERVAL)
		url = "%s/%s?%s" % (TVMAZE_API, endpoint, urlencode(parameters))
		with urlopen(Request(url, headers={"User-Agent": USER_AGENT}), timeout=REQUEST_TIMEOUT) as response:
			return loads(response.read().decode("utf-8"))


episodeInfoFetcher = EpisodeInfoFetcher()
