AC_INIT([enigma2],[6.0],[http://www.openbh.net])
AM_INIT_AUTOMAKE([dist-bzip2 no-define tar-pax -Wno-portability])
AC_CONFIG_HEADERS([enigma2_config.h])

# Silent rules are available since 1.11, but older versions
# are still in use. So don't use them unconditionally.
m4_ifdef([AM_SILENT_RULES], [AM_SILENT_RULES([yes])])

AC_USE_SYSTEM_EXTENSIONS
AC_SYS_LARGEFILE

AC_PROG_CC
AC_PROG_CXX
PKG_PROG_PKG_CONFIG
m4_ifdef([LT_INIT], [LT_INIT], [AC_PROG_LIBTOOL])
AC_CONFIG_MACRO_DIR([m4])
AC_OPENMP()

AC_PATH_PROG(MSGFMT, msgfmt, AC_MSG_ERROR(Could not find msgfmt))
AC_PATH_PROG(MSGINIT, msginit, AC_MSG_ERROR(Could not find msginit))
AC_PATH_PROG(MSGMERGE, msgmerge, AC_MSG_ERROR(Could not find msgmerge))
AC_PATH_PROG(MSGUNIQ, msguniq, AC_MSG_ERROR(Could not find msguniq))
AC_PATH_PROG(XGETTEXT, xgettext, AC_MSG_ERROR(Could not find xgettext))

AM_PATH_PYTHON
AX_PYTHON_DEVEL
AX_PKG_SWIG
AX_SWIG_ENABLE_CXX
AX_SWIG_PYTHON
AX_PTHREAD

TUXBOX_APPS_DVB

AM_CONDITIONAL(HAVE_GIT_DIR, test -d "$srcdir/.git")
AM_CONDITIONAL(HAVE_FAKE_GIT_DIR, test -f "$srcdir/.git/last_commit_info")

dnl versions of gstreamer and plugins-base
AC_ARG_WITH(gstversion,
	AS_HELP_STRING([--with-gstversion],[use gstreamer version (major.minor)]),
	[GST_MAJORMINOR=$withval],[GST_MAJORMINOR=0.10])

PKG_CHECK_MODULES(GSTREAMER, gstreamer-$GST_MAJORMINOR gstreamer-pbutils-$GST_MAJORMINOR)
PKG_CHECK_MODULES(BASE, [freetype2 fribidi glib-2.0 gio-2.0 gstreamer-$GST_MAJORMINOR gstreamer-pbutils-$GST_MAJORMINOR libdvbsi++ libpng libxml-2.0 sigc++-3.0 libssl libcrypto])
PKG_CHECK_MODULES(LIBDDVD, libdreamdvd, HAVE_LIBDDVD="yes", HAVE_LIBDDVD="no")
AM_CONDITIONAL(HAVE_LIBDDVD, test "$HAVE_LIBDDVD" = "yes")
PKG_CHECK_MODULES(AVAHI, avahi-client)

dnl the player of the 5002 (ffmpeg) services, a module made of exteplayer3 (lib/service/ext3)
PKG_CHECK_MODULES(FFMPEG, [libavformat libavcodec libavutil libswresample libswscale], HAVE_EXT3PLAYER="yes", HAVE_EXT3PLAYER="no")
AM_CONDITIONAL(HAVE_EXT3PLAYER, test "$HAVE_EXT3PLAYER" = "yes")
if test "$HAVE_EXT3PLAYER" = "yes"; then
	AC_DEFINE(HAVE_EXT3PLAYER, 1, [build the ffmpeg player module of the 5002 services])
else
	AC_MSG_WARN([libavformat/libavcodec/libavutil/libswresample/libswscale not found: the 5002 player module is NOT built])
fi

AC_CHECK_LIB([udfread], [udfread_init])
AC_CHECK_LIB([dl], [dlopen], [LIBDL_LIBS="-ldl"], [AC_MSG_ERROR([Could not find libdl])])
AC_SUBST(LIBDL_LIBS)
AC_CHECK_LIB([jpeg], [jpeg_set_defaults], [LIBJPEG_LIBS="-ljpeg"], [AC_MSG_ERROR([Could not find libjpeg])])
AC_SUBST(LIBJPEG_LIBS)
AC_CHECK_LIB([ungif], [DGifOpen], [LIBGIF_LIBS="-lungif"], [AC_CHECK_LIB([gif], [DGifOpen], [LIBGIF_LIBS="-lgif"], [AC_MSG_ERROR([Could not find libgif or libungif])])])
AC_SUBST(LIBGIF_LIBS)
AC_CHECK_LIB([webp], [WebPDecodeRGBInto], [LIBWEBP_LIBS="-lwebp"], [AC_MSG_ERROR([Could not find libwebp])])
AC_SUBST(LIBWEBP_LIBS)

AC_ARG_WITH(e2rev,
	AS_HELP_STRING([--with-e2rev],[value of E2REV, $withval]),
	[E2REV="$withval"],[E2REV=""])
AC_SUBST(E2REV)
AC_DEFINE_UNQUOTED(E2REV,"$E2REV",[enigma2 revision])

AC_ARG_WITH(oarev,
	AS_HELP_STRING([--with-oarev],[value of OAREV, $withval]),
	[OAREV="$withval"],[OAREV=""])
AC_SUBST(OAREV)
AC_DEFINE_UNQUOTED(OAREV,"$OAREV",[oa-core revision])

AC_ARG_WITH(boxtype,
	[  --with-boxtype=NAME box type [[none,dm800...]]],
	[BOXTYPE="$withval"],[BOXTYPE="dm800"])
AC_SUBST(BOXTYPE)
AC_DEFINE_UNQUOTED(BOXTYPE,"$BOXTYPE",[box type])

AC_ARG_WITH(machinebuild,
	[  --with-machinebuild=NAME machine build [[none,atemeo5200,atemeo6000...]]],
	[MACHINEBUILD="$withval"],[MACHINEBUILD="atemeo5200"])
AC_SUBST(MACHINEBUILD)
AC_DEFINE_UNQUOTED(MACHINEBUILD,"$MACHINEBUILD",[machine build])

AM_CONDITIONAL(DREAMBOX, test `echo "$BOXTYPE" | cut -b 1-2` == "dm")
AM_CONDITIONAL(GIGABLUE, test `echo "$BOXTYPE" | cut -b 1-2` == "gb")
AM_CONDITIONAL(VUPLUS, test `echo "$BOXTYPE" | cut -b 1-2` == "vu")
AM_CONDITIONAL(DM800, test "$BOXTYPE" == "dm800")

AM_CONDITIONAL(VUDUO2, test "$BOXTYPE" == vuduo2)
AM_CONDITIONAL(VUDUO4K, test "$MACHINEBUILD" == vuduo4k)
AM_CONDITIONAL(VUDUO4KLITE, test "$BOXTYPE" == vuduo4klite)
AM_CONDITIONAL(VUDUO4KSE, test "$MACHINEBUILD" == vuduo4kse)
AM_CONDITIONAL(VUSOLO2, test "$BOXTYPE" == vusolo2)
AM_CONDITIONAL(VUSOLO4K, test "$MACHINEBUILD" == vusolo4k)
AM_CONDITIONAL(VUSOLOSE, test "$BOXTYPE" == vusolose)
AM_CONDITIONAL(VUULTIMO, test "$BOXTYPE" == vuultimo)
AM_CONDITIONAL(VUULTIMO4K, test "$MACHINEBUILD" == vuultimo4k)
AM_CONDITIONAL(VUUNO4K, test "$BOXTYPE" == vuuno4k)
AM_CONDITIONAL(VUUNO4KSE, test "$BOXTYPE" == vuuno4kse)
AM_CONDITIONAL(VUZERO, test "$BOXTYPE" == vuzero)
AM_CONDITIONAL(VUZERO4K, test "$BOXTYPE" == vuzero4k)

AS_IF([test "$MACHINEBUILD" == "dual"],[AC_DEFINE(HWDUAL, 1,[dual4k])])
AS_IF([test "$MACHINEBUILD" == "gbip4k"],[AC_DEFINE(HWGBIP4K, 1,[gbip4k])])
AS_IF([test "$MACHINEBUILD" == "gbquad4k"],[AC_DEFINE(HWGBQUAD4K, 1,[gbquad4k])])
AS_IF([test "$MACHINEBUILD" == "gbquad4kpro"],[AC_DEFINE(HWGBQUAD4KPRO, 1,[gbquad4kpro])])
AS_IF([test "$MACHINEBUILD" == "gbtrio4k"],[AC_DEFINE(HWGBTRIO4K, 1,[gbtrio4k])])
AS_IF([test "$MACHINEBUILD" == "gbtrio4kpro"],[AC_DEFINE(HWGBTRIO4KPRO, 1,[gbtrio4kpro])])
AS_IF([test "$MACHINEBUILD" == "gbue4k"],[AC_DEFINE(HWGBUE4K, 1,[gbue4k])])
AS_IF([test "$BOXTYPE" == "h7"],[AC_DEFINE(HWH7, 1,[h7])])
AS_IF([test "$BOXTYPE" == "h8se"],[AC_DEFINE(HWH8SE, 1,[h8se])])
AS_IF([test "$BOXTYPE" == "h9combose"],[AC_DEFINE(HWH9COMBOSE, 1,[h9combose])])
AS_IF([test "$BOXTYPE" == "h9twinse"],[AC_DEFINE(HWH9TWINSE, 1,[h9twinse])])
AS_IF([test "$BOXTYPE" == "h11"],[AC_DEFINE(HWH11, 1,[h11])])
AS_IF([test "$BOXTYPE" == "h17"],[AC_DEFINE(HWH17, 1,[h17])])
AS_IF([test "$BOXTYPE" == "multiboxpro"],[AC_DEFINE(HWMULTIBOXPRO, 1,[multiboxpro])])
AS_IF([test "$MACHINEBUILD" == "pulse4k"],[AC_DEFINE(HWPULSE4K, 1,[pulse4k])])
AS_IF([test "$MACHINEBUILD" == "pulse4kmini"],[AC_DEFINE(HWPULSE4KMINI, 1,[pulse4kmini])])
AS_IF([test "$MACHINEBUILD" == "sf8008"],[AC_DEFINE(HWSF8008, 1,[sf8008])])
AS_IF([test "$BOXTYPE" == "ustym4kpro"],[AC_DEFINE(HWUSTYM4KPRO, 1,[ustym4kpro])])
AS_IF([test "$BOXTYPE" == "vuduo2"],[AC_DEFINE(HWVUDUO2, 1,[vuduo2])])
AS_IF([test "$MACHINEBUILD" == "vuduo4k"],[AC_DEFINE(HWVUDUO4K, 1,[vuduo4k])])
AS_IF([test "$MACHINEBUILD" == "vuduo4kse"],[AC_DEFINE(HWVUDUO4KSE, 1,[vuduo4kse])])
AS_IF([test "$BOXTYPE" == "vuduo4klite"],[AC_DEFINE(HWVUDUO4KLITE, 1,[vuduo4klite])])
AS_IF([test "$BOXTYPE" == "vusolo2"],[AC_DEFINE(HWVUSOLO2, 1,[vusolo2])])
AS_IF([test "$MACHINEBUILD" == "vusolo4k"],[AC_DEFINE(HWVUSOLO4K, 1,[vusolo4k])])
AS_IF([test "$BOXTYPE" == "vusolose"],[AC_DEFINE(HWVUSOLOSE, 1,[vusolose])])
AS_IF([test "$BOXTYPE" == "vuultimo"],[AC_DEFINE(HWVUULTIMO, 1,[vuultimo])])
AS_IF([test "$MACHINEBUILD" == "vuultimo4k"],[AC_DEFINE(HWVUULTIMO4K, 1,[vuultimo4k])])
AS_IF([test "$BOXTYPE" == "vuuno4k"],[AC_DEFINE(HWVUUNO4K, 1,[vuuno4k])])
AS_IF([test "$BOXTYPE" == "vuuno4kse"],[AC_DEFINE(HWVUUNO4KSE, 1,[vuuno4kse])])
AS_IF([test "$BOXTYPE" == "vuzero"],[AC_DEFINE(HWVUZERO, 1,[vuzero])])
AS_IF([test "$BOXTYPE" == "vuzero4k"],[AC_DEFINE(HWVUZERO4K, 1,[vuzero4k])])

dnl Software HDR detection (HEVC bitstream parser + TS recorder tap).
dnl Enabled for VU+ 4K boxes and GigaBlue 4K boxes, which have capable
dnl enough SoCs and GStreamer stacks to support the detection pipeline.
dnl Not enabled for vuduo4klite, vuultimo4k and gbquad4kpro.
has_sw_hdr_detection=no
if test "$MACHINEBUILD" != "gbquad4kpro" -a "$MACHINEBUILD" != "vuduo4klite" -a "$MACHINEBUILD" != "vuultimo4k" \
	-a \( "$MACHINEBUILD" == "vuduo4k" -o "$MACHINEBUILD" == "vuduo4kse" \
	 -o "$MACHINEBUILD" == "vusolo4k" -o "$BOXTYPE" == "vuuno4k" \
	 -o "$BOXTYPE" == "vuuno4kse" -o "$BOXTYPE" == "vuzero4k" \
	 -o "$BOXTYPE" == "h7" -o "$BOXTYPE" == "h17" \
	 -o "$BOXTYPE" == "gb7252" \); then
	has_sw_hdr_detection=yes
	AC_DEFINE(HAS_SOFTWARE_HDR_DETECTION, 1, [Enable software HDR detection via HEVC bitstream parsing])
fi
AM_CONDITIONAL(HAS_SOFTWARE_HDR_DETECTION, test "x$has_sw_hdr_detection" = "xyes")

AC_ARG_WITH(accelerationthreshold,
	AS_HELP_STRING([--with-accelerationthreshold=n], [use acceleration threshold of n bytes]),
	[[with_accelerationthreshold=$withval]],
	[[with_accelerationthreshold=48000]]
)

AC_DEFINE_UNQUOTED(GFX_SURFACE_ACCELERATION_THRESHOLD, $with_accelerationthreshold,[Configure threshold for accelerated surfaces (in bytes)])

AC_ARG_WITH(fillaccelerationthreshold,
	AS_HELP_STRING([--with-fillaccelerationthreshold=n], [use fill acceleration threshold of n bytes]),
	[[with_fillaccelerationthreshold=$withval]],
	[[with_fillaccelerationthreshold=80000]]
)

AC_DEFINE_UNQUOTED(GFX_SURFACE_FILL_ACCELERATION_THRESHOLD, $with_fillaccelerationthreshold,[Configure threshold for accelerated fill operations (in bytes)])

AC_ARG_WITH(blitaccelerationthreshold,
	AS_HELP_STRING([--with-blitaccelerationthreshold=n], [use blit acceleration threshold of n bytes]),
	[[with_blitaccelerationthreshold=$withval]],
	[[with_blitaccelerationthreshold=0]]
)

AC_DEFINE_UNQUOTED(GFX_SURFACE_BLIT_ACCELERATION_THRESHOLD, $with_blitaccelerationthreshold,[Configure threshold for accelerated blit operations (in bytes)])

AC_ARG_WITH(alphablendingacceleration,
	AS_HELP_STRING([--with-alphablendingacceleration=never/always/auto], [alphablending acceleration strategy: never accelerate / always accelerate / automatically decide when to accelerate (default)]),
	[[with_alphablendingacceleration=$withval]],
	[[with_alphablendingacceleration=auto]]
)

if test x"$with_alphablendingacceleration" = xnever ; then
	AC_DEFINE_UNQUOTED(FORCE_NO_BLENDING_ACCELERATION, 1, [Do not attempt to accelerate alphablending blits])
elif test x"$with_alphablendingacceleration" = xalways ; then
	AC_DEFINE_UNQUOTED(FORCE_ALPHABLENDING_ACCELERATION, 1, [Accelerate alphablending blits])
fi

AC_ARG_WITH(accelerationaccumulation,
	AS_HELP_STRING([--with-accelerationaccumulation], [accumulate blit/fill acceleration operations]),
	[[with_accelerationaccumulation=$withval]],
	[[with_accelerationaccumulation=no]]
)

if test x"$with_accelerationaccumulation" = xyes ; then
	AC_DEFINE(SUPPORT_ACCUMULATED_ACCELERATION_OPERATIONS, 1,[Accumulate blit/fill acceleration operations])
fi

AC_ARG_WITH(libvugles2,
	AS_HELP_STRING([--with-libvugles2],[use libvugles2, yes or no]),
	[with_libvugles2=$withval],[with_libvugles2=no])
if test "$with_libvugles2" = "yes"; then
	PKG_CHECK_MODULES(LIBVUGLES2, [libvugles2])
	GLES_CFLAGS="-DUSE_LIBVUGLES2"
fi
AM_CONDITIONAL(HAVE_LIBVUGLES2, test "$with_libvugles2" = "yes")

AC_ARG_WITH(libhiaccel,
	AS_HELP_STRING([--with-libhiaccel],[use libhiaccel, yes or no]),
	[with_libhiaccel=$withval],[with_libhiaccel=no])
if test "$with_libhiaccel" = "yes"; then
	PKG_CHECK_MODULES(LIBHIACCEL, [libhiaccel])
	HIACCEL_CFLAGS="-DUSE_LIBHIACCEL"
fi

if test x"$with_libhiaccel" != xno ; then
	AC_DEFINE(HAVE_HISILICON_ACCEL, 1,[define add HISILICON ACCEL])
fi

AC_ARG_WITH(osdanimation,
	AS_HELP_STRING([--with-osdanimation], [use osd animation, yes or no]),
	[[withosdanimation=$withval]],
	[[withosdanimation=no]]
)
if test x"$withosdanimation" != xno ; then

	AC_DEFINE(HAVE_OSDANIMATION, 1,[Define if driver supports animation of osd])
fi
AM_CONDITIONAL(HAVE_OSDANIMATION, test x"$withosdanimation" != xno)


if test `echo "$BOXTYPE" | cut -b 1-2` == "dm"; then
	AC_DEFINE(DREAMBOX, 1, [Dreambox hardware])
	AC_DEFINE(KEY_PLAY_ACTUALLY_IS_KEY_PLAYPAUSE, 1,[define when rc sends a KEY_PLAY event for its KEY_PLAYPAUSE key])
fi

AC_ARG_WITH(nolcd,
	AS_HELP_STRING([--with-nolcd], [disable ascii based lcd, yes or no]),
	[[withnolcd=$withval]],
	[[withnolcd=no]]
)
if test x"$withnolcd" != xno ; then
	AC_DEFINE(NO_LCD, 1,[Define when disable an ascii based lcd device])
fi
AM_CONDITIONAL(NO_LCD, test x"$withnolcd" != xno)

AC_ARG_WITH(textlcd,
	AS_HELP_STRING([--with-textlcd], [use ascii based lcd, yes or no]),
	[[withtextlcd=$withval]],
	[[withtextlcd=no]]
)
if test x"$withtextlcd" != xno ; then
	AC_DEFINE(HAVE_TEXTLCD, 1,[Define when using an ascii based lcd device])
fi
AM_CONDITIONAL(HAVE_TEXTLCD, test x"$withtextlcd" != xno)

AC_ARG_WITH(7segment,
	AS_HELP_STRING([--with-7segment], [use ascii based lcd, yes or no]),
	[[with7segment=$withval]],
	[[with7segment=no]]
)
if test x"$with7segment" != xno ; then
	AC_DEFINE(HAVE_7SEGMENT, 1,[Define when using an ascii based lcd device])
fi
AM_CONDITIONAL(HAVE_7SEGMENT, test x"$with7segment" != xno)

AC_ARG_WITH(colorlcd,
	AS_HELP_STRING([--with-colorlcd], [use 96x64 16bpp color display, yes or no]),
	[[withcolorlcd=$withval]],
	[[withcolorlcd=no]]
)
if test x"$withcolorlcd" != xno ; then
	AC_DEFINE(HAVE_COLORLCD, 1,[Define when using a 96x64 color display device])
fi
AM_CONDITIONAL(HAVE_COLORLCD, test x"$withcolorlcd" != xno)

AC_ARG_WITH(colorlcd128,
	AS_HELP_STRING([--with-colorlcd128], [use 128x64 16bpp color display, yes or no]),
	[[withcolorlcd128=$withval]],
	[[withcolorlcd128=no]]
)
if test x"$withcolorlcd128" != xno ; then
	AC_DEFINE(HAVE_COLORLCD128, 1,[Define when using a 128x64 color display device])
fi
AM_CONDITIONAL(HAVE_COLORLCD128, test x"$withcolorlcd" != xno)

AC_ARG_WITH(colorlcd220,
	AS_HELP_STRING([--with-colorlcd220], [use 220x176 16bpp color display, yes or no]),
	[[withcolorlcd220=$withval]],
	[[withcolorlcd220=no]]
)
if test x"$withcolorlcd220" != xno ; then
	AC_DEFINE(HAVE_COLORLCD220, 1,[Define when using a 220x176 color display device])
fi
AM_CONDITIONAL(HAVE_COLORLCD220, test x"$withcolorlcd220" != xno)

AC_ARG_WITH(colorlcd400,
	AS_HELP_STRING([--with-colorlcd400], [use 400x176 16bpp color display, yes or no]),
	[[withcolorlcd400=$withval]],
	[[withcolorlcd400=no]]
)
if test x"$withcolorlcd400" != xno ; then
	AC_DEFINE(HAVE_COLORLCD400, 1,[Define when using a 400x176 color display device])
fi
AM_CONDITIONAL(HAVE_COLORLCD400, test x"$withcolorlcd400" != xno)

AC_ARG_WITH(colorlcd480,
	AS_HELP_STRING([--with-colorlcd480], [use 480x320 16bpp color display, yes or no]),
	[[withcolorlcd480=$withval]],
	[[withcolorlcd480=no]]
)
if test x"$withcolorlcd480" != xno ; then
	AC_DEFINE(HAVE_COLORLCD480, 1,[Define when using a 480x320 color display device])
fi
AM_CONDITIONAL(HAVE_COLORLCD480, test x"$withcolorlcd480" != xno)

AC_ARG_WITH(colorlcd720,
	AS_HELP_STRING([--with-colorlcd720], [use 720x576 16bpp color display, yes or no]),
	[[withcolorlcd720=$withval]],
	[[withcolorlcd720=no]]
)
if test x"$withcolorlcd720" != xno ; then
	AC_DEFINE(HAVE_COLORLCD720, 1,[Define when using a 720x576 color display device])
fi

AM_CONDITIONAL(HAVE_COLORLCD720, test x"$withcolorlcd720" != xno)

AC_ARG_WITH(colorlcd800,
	AS_HELP_STRING([--with-colorlcd800], [use 800x480 16bpp color display, yes or no]),
	[[withcolorlcd800=$withval]],
	[[withcolorlcd800=no]]
)
if test x"$withcolorlcd800" != xno ; then
	AC_DEFINE(HAVE_COLORLCD800, 1,[Define when using a 800x480 color display device])
fi

AM_CONDITIONAL(HAVE_COLORLCD800, test x"$withcolorlcd800" != xno)

AC_ARG_WITH(bwlcd255,
	AS_HELP_STRING([--with-bwlcd255], [use 255x64 1bpp black and white display, yes or no]),
	[[withbwlcd255=$withval]],
	[[withbwlcd255=no]]
)
if test x"$withbwlcd255" != xno ; then
	AC_DEFINE(HAVE_BWLCD255, 1,[Define when using a 255x64 black and white display device])
fi
AM_CONDITIONAL(HAVE_BWLCD255, test x"$withbwlcd255" != xno)

AC_ARG_WITH(bwlcd140,
	AS_HELP_STRING([--with-bwlcd140], [use 140x32 1bpp black and white display, yes or no]),
	[[withbwlcd140=$withval]],
	[[withbwlcd140=no]]
)
if test x"$withbwlcd140" != xno ; then
	AC_DEFINE(HAVE_BWLCD140, 1,[Define when using a 140x32 black and white display device])
fi
AM_CONDITIONAL(HAVE_BWLCD140, test x"$withbwlcd140" != xno)

AC_ARG_WITH(bwlcd128,
	AS_HELP_STRING([--with-bwlcd128], [use 128x32 1bpp black and white display, yes or no]),
	[[withbwlcd128=$withval]],
	[[withbwlcd128=no]]
)
if test x"$withbwlcd128" != xno ; then
	AC_DEFINE(HAVE_BWLCD128, 1,[Define when using a 128x32 black and white display device])
fi
AM_CONDITIONAL(HAVE_BWLCD128, test x"$withbwlcd128" != xno)

AC_ARG_WITH(gigabluelcd,
	AS_HELP_STRING([--with-gigabluelcd], [use fix colour map in color display, yes or no]),
	[[withgigabluelcd=$withval]],
	[[withgigabluelcd=no]]
)
if test x"$withgigabluelcd" != xno ; then
	AC_DEFINE(HAVE_GIGABLUELCD, 1,[Define when using a 220x176 color display device])
fi
AM_CONDITIONAL(HAVE_GIGABLUELCD, test x"$withgigabluelcd" != xno)

AC_ARG_WITH(oldpvr,
	AS_HELP_STRING([--with-oldpvr], [use /dev/misc/pvr instead of /dev/dvb/adapterX/dvrX, yes or no]),
	[[witholdpvr=$withval]],
	[[witholdpvr=no]]
)
if test x"$witholdpvr" != xno ; then
	AC_DEFINE(HAVE_OLDPVR, 1,[Define when using /dev/misc/pvr])
fi
AM_CONDITIONAL(HAVE_OLDPVR, test x"$witholdpvr" != xno)

if test `echo "$BOXTYPE" | cut -b 1-2` == "vu"; then
	AC_DEFINE(FORCE_NO_BLENDING_ACCELERATION, 1,[define when the framebuffer acceleration does not have alphablending support, though the autodetection might indicate that it does])
	AC_DEFINE(FORCE_ADVANCED_REMOTE, 1,[define to fixup the input device identification when the remote control is actually an 'advanced' remote (with play/forward/rewind keys)])
fi

AC_ARG_WITH([egl],
  AS_HELP_STRING([--with-egl], [enable EGL/GLES2/GLES3 backend, yes/no/auto]),
  [],
  [with_egl=no])

# Unlike most --with-* switches here, EGL is not something a box gets by
# default: with_egl defaults to "no", so a box only gets probed for EGL/GLES
# when whatever's driving this build (e.g. the recipe's EXTRA_OECONF, keyed
# off the distro-level ENABLE_E2EGL var) explicitly passes --with-egl.
# Boxes whose SDK merely happens to carry EGL/GLESv2/GLES3 pkg-config
# metadata without a working backend (this has bitten vuduo4kse, vusolo4k
# and vuultimo4k in the past, with link failures such as "undefined
# reference to glBindVertexArray") simply never pass --with-egl and are
# never probed at all - with_egl stays "no" and PKG_CHECK_MODULES below
# never runs.
have_egl=no
have_gles2=no
have_gles3=no

AS_IF([test "x$with_egl" != "xno"], [
  PKG_CHECK_MODULES([EGL], [egl], [have_egl=yes], [have_egl=no])
  PKG_CHECK_MODULES([GLES2], [glesv2], [have_gles2=yes], [have_gles2=no])
])

AS_IF([test "x$have_gles2" = "xyes"], [
  saved_CPPFLAGS="$CPPFLAGS"
  CPPFLAGS="$CPPFLAGS $GLES2_CFLAGS"
  AC_CHECK_HEADERS([GLES3/gl3.h], [have_gles3=yes], [have_gles3=no])
  CPPFLAGS="$saved_CPPFLAGS"

  # The header alone is not proof the driver implements GLES3: VU+'s
  # vuduo4kse/vusolo4k/vuultimo4k ship a complete GLES3/gl3.h but the same
  # GLES1/2-only libv3ddriver.so (confirmed by inspecting the real vendor
  # binary - none of the GLES3-only core symbols such as glBindVertexArray are
  # exported). With HAVE_GLES3 defined here, the "#if defined(HAVE_GLES3)"
  # shader code compiles in calls to them and the final link fails with
  # "undefined reference to glBindVertexArray". Those three boxes are simply
  # kept off the GLES3 path; every other box keeps the plain header check.
  case "$MACHINEBUILD" in
    vuduo4kse|vusolo4k|vuultimo4k)
      have_gles3=no
      ;;
    # pulse4k/pulse4kmini/sf8008/gbmv200(gbtrio4k etc.): libMali (Mali-450) is GLES 2.0 only - it exports
    # glBindVertexArrayOES/glGenVertexArraysOES but none of the core GLES3
    # symbols - while any GLES3/gl3.h that happens to be in the sysroot (e.g.
    # mesa's) would still turn HAVE_GLES3 on.
    dagsmv200|pulse4k|pulse4kmini|sf8008)
      have_gles3=no
      ;;
  esac
  case "$BOXTYPE" in
    gbmv200|h8se|h9combose|h9twinse|h11|multiboxpro|ustym4kpro)
      have_gles3=no
      ;;
  esac
])

AS_IF([test "x$with_egl" = "xyes"], [
  AS_IF([test "x$have_egl" != "xyes" -o "x$have_gles2" != "xyes"], [
    AC_MSG_ERROR([--with-egl was given, but egl and/or glesv2 were not found])
  ])
])

# Baseline requirement is EGL + GLESv2 - this alone decides use_egl.
AS_IF([test "x$have_egl" = "xyes" -a "x$have_gles2" = "xyes"], [
  AC_DEFINE([HAVE_EGL], [1], [Define if EGL/GLES2 support is available])
  use_egl=yes
], [
  use_egl=no
])

# GLES3 is a strictly optional upgrade on top of that baseline - it must
# only ever ADD the extra define, never downgrade use_egl back to no when
# GLES3/gl3.h isn't available (a very common case: many SDKs ship EGL +
# GLESv2 without GLES3 headers at all). Getting this wrong silently drops
# the whole EGL backend for anyone without GLES3, with no error - it just
# falls back to gfbdc/sdl as if --with-egl had never been requested.
AS_IF([test "x$use_egl" = "xyes" -a "x$have_gles3" = "xyes"], [
  AC_DEFINE([HAVE_GLES3], [1], [Define if GLES3 support is available])
])

AM_CONDITIONAL([HAVE_EGL], [test "x$use_egl" = "xyes"])

# Rendering the OSD canvas scaled down when it is larger than the GPU's maximum
# texture/renderbuffer size (e.g. a 2560x1440 skin on VideoCore IV, limit 2048)
# - see gEGLDC::updatePhysicalSize(). Off unless asked for: the recipe passes it
# only for EGL machines that do not carry E2EGL_WQHD_FEATURE (see
# egl-gles-extras/enigma2.bbappend), so every other box behaves exactly as it
# did before this existed.
AC_ARG_ENABLE([egl-canvas-scaling],
  AS_HELP_STRING([--enable-egl-canvas-scaling], [scale the EGL OSD canvas down when it exceeds the GPU texture size limit]),
  [],
  [enable_egl_canvas_scaling=no])
AS_IF([test "x$use_egl" = "xyes" -a "x$enable_egl_canvas_scaling" = "xyes"], [
  AC_DEFINE([HAVE_EGL_CANVAS_SCALING], [1], [Scale the EGL OSD canvas down when it exceeds the GPU texture size limit])
])

AC_SUBST([EGL_CFLAGS])
AC_SUBST([EGL_LIBS])
AC_SUBST([GLES2_CFLAGS])
AC_SUBST([GLES2_LIBS])

# GigaBlue Quad 4K Pro's Broadcom Nexus EGL stack (see
# lib/gdi/egl/platform/gbquad) - a real EGL window surface reached via
# NxClient_Join()/NXPL_RegisterNexusDisplayPlatform(), against the real
# vendor headers/libraries (gb-v3ddriver-headers.bb/gb-v3ddriver.inc in
# oe-alliance-core's meta-gigablue layer: nxclient.h/default_nexus.h staged
# into the normal sysroot include dir, libnxclient.so/libnxpl.so/libnexus.so
# staged into the normal sysroot lib dir alongside a "nxpl" pkg-config
# module), unlike Dreambox's pixmap-surface VC5/BEGL stack.
# vuduo4klite uses the same Broadcom Nexus/NXPL stack (oe-alliance-core's
# meta-vuplusde vuplus-v3ddriver.inc is a copy of gb-v3ddriver.inc, installing the
# same libnxpl/libnexus/libnxclient + "nxpl" pkg-config module). The other
# GigaBlue Broadcom boxes are the two meta-gigablue gb-v3ddriver machines,
# BOXTYPE gb7252 (also covers gb7252pro's newer driver drop) and gb72604.
use_nxpl_egl=no
if test "x$use_egl" = "xyes" -a \( "$MACHINEBUILD" == "gbquad4kpro" -o "$MACHINEBUILD" == "vuduo4klite" \
	-o "$BOXTYPE" == "gb7252" -o "$BOXTYPE" == "gb72604" \
	-o "$BOXTYPE" == "h7" -o "$BOXTYPE" == "h17" -o "$MACHINEBUILD" == "zgemmah7" -o "$MACHINEBUILD" == "zgemmah17combo" -o "$MACHINEBUILD" == "zgemmah17twin" \); then
	use_nxpl_egl=yes
fi
# Zgemma h7/h17 (meta-airdigital's airdigital-v3ddriver) ship libnxpl/libnexus/libv3ddriver
# but no libnxclient.so: the provider joins Nexus via NEXUS_Platform_AuthenticatedJoin instead.
if test "x$use_nxpl_egl" = "xyes" -a \( "$BOXTYPE" == "h7" -o "$BOXTYPE" == "h17" -o "$MACHINEBUILD" == "zgemmah7" -o "$MACHINEBUILD" == "zgemmah17combo" -o "$MACHINEBUILD" == "zgemmah17twin" \); then
	AC_DEFINE(HAVE_NXPL_NO_NXCLIENT, 1, [No libnxclient: join Nexus with NEXUS_Platform_AuthenticatedJoin])
fi
AM_CONDITIONAL(HAVE_GBQUAD_EGL, test "x$use_nxpl_egl" = "xyes")
if test "x$use_nxpl_egl" = "xyes"; then
	AC_DEFINE(HAVE_GBQUAD_EGL, 1, [GigaBlue Broadcom / VU+ Duo 4K Lite Nexus EGL window backend available])
	PKG_CHECK_MODULES([NXPL], [nxpl], [], [
		AC_MSG_ERROR([$MACHINEBUILD EGL build requires the Nexus/NXPL pkg-config module "nxpl" (from gb-v3ddriver/vuplus-v3ddriver in oe-alliance-core's meta-gigablue/meta-vuplusde layer) - not found in the sysroot])
	])
	# bstd.h (base header every nexus_*.h/nxclient.h pulls in) hard-errors
	# unless BSTD_CPU_ENDIAN is defined before it's parsed - the SDK ships
	# bstd_cfg.h (where it looks first) as a literal empty "/* stub file */",
	# deliberately leaving this to the consumer's build system. Every
	# gbquad4kpro target is ARM Cortex-A15, which is little-endian here (as
	# is every other Broadcom Nexus STB SoC in this generation - there is no
	# big-endian variant this box family ships as). enigma2_config.h (where
	# this ends up) is force-included via -include ahead of every other
	# header in every translation unit (see lib/gdi/Makefile.inc and
	# main/Makefile.am's AM_CPPFLAGS), so this is visible by the time
	# gbquad_window_provider.h's nexus header includes are reached.
	AC_DEFINE(BSTD_CPU_ENDIAN, BSTD_ENDIAN_LITTLE, [Required by the Nexus SDK's bstd.h before any nexus_*.h/nxclient.h include - see gbquad4kpro's HAVE_GBQUAD_EGL block])
fi
AC_SUBST([NXPL_CFLAGS])
AC_SUBST([NXPL_LIBS])

# VU+'s Broadcom Nexus EGL stack (see lib/gdi/egl/platform/vuplus) - the same
# underlying Nexus/NXPL/V3D driver family as GigaBlue Quad 4K Pro above
# (confirmed by inspecting the actual vendor tarball: libgles-<machine>
# ships libnxpl.so/libv3ddriver.so/libdvb_base.so/libdvb_client.so, and its
# nxpl.pc reads "Broadcom/Vu+ Nexus platform layer"), reached through VU+'s
# own thin wrapper library "libvupl" (<eglvuplus.h>, "Vu+ API for
# EGL/OpenGLES") instead of raw nxclient.h/default_nexus.h - so, unlike
# gbquad4kpro, no direct Nexus header dependency or BSTD_CPU_ENDIAN define is
# needed here. Model list mirrors oe-alliance-core's
# meta-brands/meta-vuplus/recipes-graphics/{libgles,libvupl} COMPATIBLE_MACHINE
# sets (the models that actually ship a libvupl package) - not every VUPLUS*
# BOXTYPE defined above has one (e.g. vuduo, vuduo4klite, vusolo, vuultimo,
# vuuno, vuzero do not and are deliberately left out here).
AM_CONDITIONAL(HAVE_VUPLUS_EGL, test "x$use_egl" = "xyes" -a \( "$BOXTYPE" == "vuduo2" -o "$MACHINEBUILD" == "vuduo4k" -o "$MACHINEBUILD" == "vuduo4kse" -o "$BOXTYPE" == "vusolo2" -o "$MACHINEBUILD" == "vusolo4k" -o "$BOXTYPE" == "vusolose" -o "$MACHINEBUILD" == "vuultimo4k" -o "$BOXTYPE" == "vuuno4k" -o "$BOXTYPE" == "vuuno4kse" -o "$BOXTYPE" == "vuzero4k" \))
if test "x$use_egl" = "xyes" -a \( "$BOXTYPE" == "vuduo2" -o "$MACHINEBUILD" == "vuduo4k" -o "$MACHINEBUILD" == "vuduo4kse" -o "$BOXTYPE" == "vusolo2" -o "$MACHINEBUILD" == "vusolo4k" -o "$BOXTYPE" == "vusolose" -o "$MACHINEBUILD" == "vuultimo4k" -o "$BOXTYPE" == "vuuno4k" -o "$BOXTYPE" == "vuuno4kse" -o "$BOXTYPE" == "vuzero4k" \); then
	AC_DEFINE(HAVE_VUPLUS_EGL, 1, [VU+ Nexus EGL window backend (libvupl) available])
	PKG_CHECK_MODULES([VUPL], [libvupl], [], [
		AC_MSG_ERROR([VU+ EGL build requires the "libvupl" pkg-config module (from libvupl/libvupl.inc in oe-alliance-core's meta-vuplus layer) - not found in the sysroot])
	])
fi
AC_SUBST([VUPL_CFLAGS])
AC_SUBST([VUPL_LIBS])

# ABCom's pulse4k/pulse4kmini, Octagon sf8008 and GigaBlue's gbmv200 (gbip4k/gbtrio4k/gbtrio4kpro) and
# Zgemma/AirDigital's h8se/h9twinse/h11 and Qviart's dagsmv200 (all HiSilicon Hi3798MV200,
# ARM Mali-450 "Utgard" GPU) EGL backend (see lib/gdi/egl/platform/hisi) - a real EGL window
# surface against a Mali fbdev binary driver (libMali.so, GLES 2.0 only),
# unlike GigaBlue/VU+'s Broadcom Nexus stack above. oe-alliance-core's
# abcom-mali-utgard.inc symlinks libMali.so onto the standard libEGL/libGLESv2
# sonames but ships NO headers or .pc files (mesa in its DEPENDS never reaches
# enigma2's sysroot), so egl-gles-extras/meta-local's abcom-mali-3798mv200
# bbappend stages the matching vendor EGL/GLES/GLES2/KHR headers and generates
# egl.pc/glesv2.pc - after that the generic "egl"/"glesv2" PKG_CHECK_MODULES
# above resolve as usual. GLES3 headers are deliberately not staged.
# BOXTYPE is the OE MACHINE, so this covers every MACHINEBUILD of these machines; which
# MACHINEBUILDs actually get EGL is decided by ENABLE_E2EGL in egl-gles-extras/openbh.conf.
hisi_mali_egl_box=no
case "$MACHINEBUILD" in
  dagsmv200|pulse4k|pulse4kmini|sf8008) hisi_mali_egl_box=yes ;;
esac
case "$BOXTYPE" in
  gbmv200|h8se|h9combose|h9twinse|h11|multiboxpro|ustym4kpro) hisi_mali_egl_box=yes ;;
esac
AM_CONDITIONAL(HAVE_HISI_MALI_EGL, test "x$use_egl" = "xyes" -a "x$hisi_mali_egl_box" = "xyes")
if test "x$use_egl" = "xyes" -a "x$hisi_mali_egl_box" = "xyes"; then
	AC_DEFINE(HAVE_HISI_MALI_EGL, 1, [HiSilicon Hi3798MV200 Mali Utgard fbdev EGL window backend available])
fi

if test `echo "$BOXTYPE" | cut -b 1-2` == "gb"; then
	AC_DEFINE(KEY_PLAY_ACTUALLY_IS_KEY_PLAYPAUSE, 1,[define when rc sends a KEY_PLAY event for its KEY_PLAYPAUSE key])
	AC_DEFINE(FORCE_NO_BLENDING_ACCELERATION, 1,[define when the framebuffer acceleration does not have alphablending support, though the autodetection might indicate that it does])
fi

if test "$BOXTYPE" == "gbmv200" -o "$BOXTYPE" == "ustym4kpro" -o "$MACHINEBUILD" == "dagsmv200" -o "$MACHINEBUILD" == "sf8008"; then
	AC_DEFINE(HAVE_HISILICON, 1,[define add HISILICON chip])
	AC_DEFINE(CONFIG_HISILICON_FB, 1,[define add HISILICON framebuffer blit])
	AC_DEFINE(FORCE_ALPHABLENDING_ACCELERATION, 1,[define when the framebuffer acceleration has alphablending support, but detection slow down all])
fi

if test "$BOXTYPE" == "h8se" -o "$BOXTYPE" == "h11"; then
	AC_DEFINE(FORCE_NO_BLENDING_ACCELERATION, 1,[define when the framebuffer acceleration does not have alphablending support, though the autodetection might indicate that it does])
fi

if test "$MACHINEBUILD" == "pulse4k" -o "$MACHINEBUILD" == "pulse4kmini"; then
	AC_DEFINE(HAVE_HISILICON, 1,[define add HISILICON chip])
	AC_DEFINE(FORCE_NO_BLENDING_ACCELERATION, 1,[define when the framebuffer acceleration does not have alphablending support, though the autodetection might indicate that it does])
fi

if test "$BOXTYPE" == "u57" -o "$BOXTYPE" == "u571"; then
	AC_DEFINE(HAVE_HISILICON, 1,[define add HISILICON chip])
fi

AC_ARG_WITH(libsdl,
	AS_HELP_STRING([--with-libsdl],[use libsdl, yes or no]),
	[with_libsdl=$withval],[with_libsdl=no])
if test "$with_libsdl" = "yes"; then
	PKG_CHECK_MODULES(LIBSDL, sdl)
fi
AM_CONDITIONAL(HAVE_LIBSDL, test "$with_libsdl" = "yes")

AC_ARG_WITH(libxine,
	AS_HELP_STRING([--with-libxine],[use libxine, yes or no]),
	[with_libxine=$withval],[with_libxine=no])
if test "$with_libxine" = "yes"; then
	PKG_CHECK_MODULES(LIBXINE, libxine)
	AC_DEFINE([WITH_XINE],[1],[Define to 1 if you have libxine])
fi
AM_CONDITIONAL(HAVE_LIBXINE, test "$with_libxine" = "yes")

AC_ARG_WITH(debug,
	AS_HELP_STRING([--without-debug],[disable debugging code]),
	[with_debug="$withval"],[with_debug="yes"])
if test "$with_debug" = "yes"; then
	AC_DEFINE([DEBUG],[1],[Define to 1 to enable debugging code])
fi

AC_ARG_WITH(memcheck,
	AS_HELP_STRING([--with-memcheck],[enable memory leak checks]),
	[with_memcheck="$withval"],[with_memcheck="no"])
if test "$with_memcheck" = "yes"; then
	AC_DEFINE([MEMLEAK_CHECK],[1],[Define to 1 to enable memory leak checks])
fi

AC_ARG_WITH(fbdev,
	AS_HELP_STRING([--with-fbdev=devicename], [use devicename for framebuffer device, e.g. /dev/fb0 ]),
	[[with_fbdev=$withval]],
	[[with_fbdev=no]]
)
if test x"$with_fbdev" != xno ; then
	AC_DEFINE_UNQUOTED(FB_DEV, "$withval", [Defines which device to use for main framebuffer (e.g. /dev/fb0)])
fi

AC_ARG_WITH(lcddev,
	AS_HELP_STRING([--with-lcddev=devicename], [use devicename for lcd framebuffer device, e.g. /dev/fb1 ]),
	[[with_lcddev=$withval]],
	[[with_lcddev=no]]
)
if test x"$with_lcddev" != xno ; then
	AC_DEFINE_UNQUOTED(LCD_DEV, "$withval", [Defines which device to use for lcd (e.g. /dev/fb1)])
fi

AC_ARG_WITH(fcc,
	AS_HELP_STRING([--with-fcc], [add FCC system plugin]),
	[[with_fcc=$withval]],
	[[with_fcc=no]]
)

AM_CONDITIONAL(HAVE_FCC, test x"$with_fcc" = xyes)
if test x"$with_fcc" = xyes ; then
	AC_DEFINE(HAVE_FCC, 1,[add FCC system plugin])
fi

AC_CHECK_HEADERS([sys/klog.h])
AC_CHECK_FUNCS([klogctl])

ENIGMA2_CFLAGS="-fno-rtti -rdynamic -funwind-tables"
AC_SUBST(ENIGMA2_CFLAGS)

AX_CXX_COMPILE_STDCXX([20], [ext], [mandatory])
AX_CHECK_COMPILE_FLAG([-Wattribute-alias], [CXXFLAGS="$CXXFLAGS -Wattribute-alias"])
AX_CHECK_COMPILE_FLAG([-Wattribute-alias=1], [CXXFLAGS="$CXXFLAGS -Wattribute-alias=1"])

CPPFLAGS="$CPPFLAGS $PYTHON_CPPFLAGS"
CFLAGS="$CFLAGS -Wall"
CXXFLAGS="$CXXFLAGS -Wall -Wextra -Wno-psabi \
	-Wformat=2 -Wformat-overflow=2 -Wformat-nonliteral -Wformat-security \
	-Wimplicit-fallthrough=5 -Wduplicated-branches -Wtrampolines \
	-Wdangling-else -Wshift-overflow=2 -Wswitch \
	-Wunused-but-set-parameter -Wunused-const-variable=1 -Wuninitialized \
	-Wstringop-overflow=3 -Woverlength-strings \
	-Wunsafe-loop-optimizations -Wpointer-arith \
	-Wfloat-equal -Wlogical-op \
	-Wno-error=cast-align=strict -Wno-error=ignored-qualifiers \
	-Wno-error=cast-function-type -Wno-error=deprecated-declarations \
	-Wno-error=stringop-truncation -Wno-error=shadow -Wno-error=cast-qual \
	-Wno-error=aggregate-return -Wno-error=missing-field-initializers \
	-Wno-error=packed -Wno-error=vla -Wno-error=clobbered -Wno-error=unused-parameter \
	$BASE_CFLAGS $ENIGMA2_CFLAGS $PTHREAD_CFLAGS $OPENMP_CFLAGS $ALSA_CFLAGS $GLES_CFLAGS $EGL_CFLAGS $GLES2_CFLAGS"
AX_SWIG_PYTHON_OPT="$AX_SWIG_PYTHON_OPT -DSWIG_PYTHON_LEGACY_BOOL"

AC_CONFIG_FILES([
Makefile
data/Makefile
data/fonts/Makefile
data/keymaps/Makefile
data/displaytext/Makefile
data/7segment/Makefile
data/display96/Makefile
data/display128/Makefile
data/display220/Makefile
data/display400/Makefile
data/display480/Makefile
data/display480/OpenBh-LCDskin/Makefile
data/display480/skin_default_with_fullscreen_picon/Makefile
data/display720/Makefile
data/display720/Default_with_Analogue_Clock_Standby/Makefile
data/display720/Default_with_Picon_and_Analogue_Clock_Standby/Makefile
data/display720/Default_with_Picon_Fullscreen/Makefile
data/display720/Default_with_Picon_Fullscreen_and_Analogue_Clock_Standby/Makefile
data/display800/Makefile
data/display800/Default_with_Picon_Fullscreen/Makefile
data/vfd128/Makefile
data/vfd140/Makefile
data/vfd255/Makefile
etc/Makefile
etc/cron/Makefile
etc/cron/crontabs/Makefile
include/Makefile
lib/Makefile
lib/base/eenv.cpp
lib/python/Makefile
lib/python/Components/Makefile
lib/python/Components/Addons/Makefile
lib/python/Components/Converter/Makefile
lib/python/Components/Renderer/Makefile
lib/python/Components/Sources/Makefile
lib/python/Screens/Makefile
lib/python/Plugins/Makefile
lib/python/Plugins/Extensions/Makefile
lib/python/Plugins/Extensions/CutListEditor/Makefile
lib/python/Plugins/Extensions/CutListEditor/meta/Makefile
lib/python/Plugins/Extensions/DVDBurn/Makefile
lib/python/Plugins/Extensions/DVDBurn/meta/Makefile
lib/python/Plugins/Extensions/DVDPlayer/Makefile
lib/python/Plugins/Extensions/DVDPlayer/meta/Makefile
lib/python/Plugins/Extensions/MediaPlayer/Makefile
lib/python/Plugins/Extensions/MediaPlayer/meta/Makefile
lib/python/Plugins/Extensions/MediaScanner/Makefile
lib/python/Plugins/Extensions/MediaScanner/meta/Makefile
lib/python/Plugins/Extensions/OpenBhVIP/Makefile
lib/python/Plugins/Extensions/PicturePlayer/Makefile
lib/python/Plugins/Extensions/PicturePlayer/meta/Makefile
lib/python/Plugins/Extensions/SocketMMI/Makefile
lib/python/Plugins/Extensions/SocketMMI/meta/Makefile
lib/python/Plugins/Extensions/SocketMMI/src/Makefile
lib/python/Plugins/Extensions/TuxboxPlugins/Makefile
lib/python/Plugins/Extensions/TuxboxPlugins/meta/Makefile
lib/python/Plugins/SystemPlugins/Makefile
lib/python/Plugins/SystemPlugins/AnimationSetup/Makefile
lib/python/Plugins/SystemPlugins/CableScan/Makefile
lib/python/Plugins/SystemPlugins/CommonInterfaceAssignment/Makefile
lib/python/Plugins/SystemPlugins/CommonInterfaceAssignment/meta/Makefile
lib/python/Plugins/SystemPlugins/DefaultServicesScanner/Makefile
lib/python/Plugins/SystemPlugins/DefaultServicesScanner/meta/Makefile
lib/python/Plugins/SystemPlugins/DiseqcTester/Makefile
lib/python/Plugins/SystemPlugins/DiseqcTester/meta/Makefile
lib/python/Plugins/SystemPlugins/FastChannelChange/Makefile
lib/python/Plugins/SystemPlugins/FastChannelChange/meta/Makefile
lib/python/Plugins/SystemPlugins/FastScan/Makefile
lib/python/Plugins/SystemPlugins/Hotplug/Makefile
lib/python/Plugins/SystemPlugins/Hotplug/meta/Makefile
lib/python/Plugins/SystemPlugins/OpentvZapper/Makefile
lib/python/Plugins/SystemPlugins/PositionerSetup/Makefile
lib/python/Plugins/SystemPlugins/PositionerSetup/meta/Makefile
lib/python/Plugins/SystemPlugins/SABnzbdSetup/Makefile
lib/python/Plugins/SystemPlugins/SatelliteEquipmentControl/Makefile
lib/python/Plugins/SystemPlugins/SatelliteEquipmentControl/meta/Makefile
lib/python/Plugins/SystemPlugins/Satfinder/Makefile
lib/python/Plugins/SystemPlugins/Satfinder/meta/Makefile
lib/python/Plugins/SystemPlugins/SkinConfig/Makefile
lib/python/Plugins/SystemPlugins/VideoClippingSetup/Makefile
lib/python/Plugins/SystemPlugins/VideoEnhancement/Makefile
lib/python/Plugins/SystemPlugins/VideoEnhancement/meta/Makefile
lib/python/Plugins/SystemPlugins/VideoTune/Makefile
lib/python/Plugins/SystemPlugins/VideoTune/meta/Makefile
lib/python/Plugins/SystemPlugins/OBH/Makefile
lib/python/Plugins/SystemPlugins/OBH/images/Makefile
lib/python/Plugins/SystemPlugins/WirelessLan/Makefile
lib/python/Plugins/SystemPlugins/WirelessLan/meta/Makefile
lib/python/Tools/Makefile
po/Makefile
main/Makefile
tools/Makefile
tools/enigma2.sh
hotplug/Makefile
enigma2.pc
])
AC_OUTPUT