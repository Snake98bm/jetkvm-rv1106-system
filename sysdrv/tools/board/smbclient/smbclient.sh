#!/bin/sh
# Runs the bundled Ubuntu armhf smbclient with its own glibc loader.
# Samba state goes to /tmp (RAM), so listings cause no flash writes.
L=/usr/lib/smbclient
S=/tmp/samba
mkdir -p $S/lock $S/cache $S/state $S/private $S/ncalrpc
exec $L/ld-linux-armhf.so.3 --library-path $L $L/smbclient --configfile=$L/smb.conf "$@"
