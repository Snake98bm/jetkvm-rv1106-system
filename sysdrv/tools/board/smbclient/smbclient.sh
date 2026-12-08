#!/bin/sh
# Runs the bundled Ubuntu armhf smbclient with its own glibc loader.
L=/usr/lib/smbclient
S=/userdata/samba/var
mkdir -p $S/lock $S/cache $S/state $S/private
exec $L/ld-linux-armhf.so.3 --library-path $L $L/smbclient --configfile=$L/smb.conf "$@"
