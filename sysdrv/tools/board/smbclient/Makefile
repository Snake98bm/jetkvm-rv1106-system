ifeq ($(SYSDRV_PARAM), )
    SYSDRV_PARAM:=../../../Makefile.param
    include $(SYSDRV_PARAM)
endif

export LC_ALL=C
SHELL:=/bin/bash

CURRENT_DIR := $(shell pwd)
PKG_BIN := out

# Samba smbclient 4.19.5 from Ubuntu 24.04 LTS (armhf), with its own glibc
# loader and libraries: about 62 MB in the root filesystem.
all:
	@test -f $(PKG_BIN)/usr/lib/smbclient/smbclient || (\
	mkdir -p $(CURRENT_DIR)/work $(CURRENT_DIR)/$(PKG_BIN); \
	python3 $(CURRENT_DIR)/bundle.py $(CURRENT_DIR)/work $(CURRENT_DIR)/$(PKG_BIN) $(SYSDRV_CROSS)-readelf || exit -1; )
	$(call MAROC_COPY_PKG_TO_SYSDRV_OUTPUT, $(SYSDRV_DIR_OUT_ROOTFS), $(PKG_BIN))

clean: distclean

distclean:
	-rm -rf work $(PKG_BIN)
