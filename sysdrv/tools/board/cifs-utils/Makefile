ifeq ($(SYSDRV_PARAM), )
    SYSDRV_PARAM:=../../../Makefile.param
    include $(SYSDRV_PARAM)
endif

export LC_ALL=C
SHELL:=/bin/bash

CURRENT_DIR := $(shell pwd)
PKG_TARBALL := cifs-utils-7.0.tar.bz2
PKG_NAME := cifs-utils-7.0
PKG_BIN := out

# Builds only mount.cifs (about 30 KB), the helper that busybox mount
# calls for "mount -t cifs". The kernel side is CONFIG_CIFS=m.
all:
	@test -f $(PKG_BIN)/usr/sbin/mount.cifs || (\
	rm -rf $(CURRENT_DIR)/$(PKG_NAME); \
	tar -xf $(PKG_TARBALL); \
	mkdir -p $(CURRENT_DIR)/$(PKG_BIN)/usr/sbin; \
	pushd $(CURRENT_DIR)/$(PKG_NAME)/; \
		ac_cv_func_malloc_0_nonnull=yes ac_cv_func_realloc_0_nonnull=yes \
		./configure --host=$(SYSDRV_CROSS) CFLAGS="$(SYSDRV_CROSS_CFLAGS) -Os" \
			LDFLAGS="$(SYSDRV_CROSS_CFLAGS)" --prefix=/usr \
			--disable-cifsupcall --disable-cifscreds --disable-cifsidmap \
			--disable-cifsacl --disable-smbinfo --disable-pythontools \
			--disable-pam --disable-systemd --disable-man --without-libcap || exit -1; \
		make mount.cifs > /dev/null || exit -1; \
		$(SYSDRV_CROSS)-strip -o $(CURRENT_DIR)/$(PKG_BIN)/usr/sbin/mount.cifs mount.cifs; \
	popd; )
	$(call MAROC_COPY_PKG_TO_SYSDRV_OUTPUT, $(SYSDRV_DIR_OUT_ROOTFS), $(PKG_BIN))

clean: distclean

distclean:
	-rm -rf $(PKG_NAME) $(PKG_BIN)
