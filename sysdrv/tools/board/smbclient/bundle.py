#!/usr/bin/env python3
"""Bundle Ubuntu 24.04 LTS armhf smbclient for JetKVM.

JetKVM's root filesystem uses uClibc, and Samba needs glibc, so smbclient is
shipped with its own glibc loader and every shared library it loads, all in
usr/lib/smbclient. Packages come from ports.ubuntu.com and are checked
against debs.sha256.

usage: bundle.py <work dir> <output dir> <readelf>
"""
import hashlib, os, shutil, subprocess, sys, urllib.request

MIRROR = os.environ.get("UBUNTU_PORTS_MIRROR", "http://ports.ubuntu.com/ubuntu-ports/")
here = os.path.dirname(os.path.abspath(__file__))
work, out, readelf = sys.argv[1], sys.argv[2], sys.argv[3]
root = os.path.join(work, "root")
os.makedirs(root, exist_ok=True)

def extract_deb(path):
    # A .deb is an ar archive holding data.tar.*; read it without dpkg.
    with open(path, "rb") as f:
        assert f.read(8) == b"!<arch>\n"
        while True:
            hdr = f.read(60)
            if len(hdr) < 60:
                break
            name = hdr[:16].decode().strip().rstrip("/")
            size = int(hdr[48:58])
            data = f.read(size)
            if size % 2:
                f.read(1)
            if name.startswith("data.tar"):
                tmp = path + "." + name
                open(tmp, "wb").write(data)
                # Ubuntu packs data.tar.zst; GNU tar (with zstd) handles every format.
                subprocess.run(["tar", "-xf", tmp, "-C", root], check=True)
                os.remove(tmp)

for line in open(os.path.join(here, "debs.sha256")):
    if not line.strip() or line.startswith("#"):
        continue
    sha, rel = line.split()
    deb = os.path.join(work, os.path.basename(rel))
    if not os.path.exists(deb):
        urllib.request.urlretrieve(MIRROR + rel, deb)
    if hashlib.sha256(open(deb, "rb").read()).hexdigest() != sha:
        sys.exit("checksum mismatch: " + rel)
    extract_deb(deb)

def dyn(path, tag):
    o = subprocess.run([readelf, "-d", path], capture_output=True, text=True).stdout
    return [l.split("[")[1].split("]")[0] for l in o.splitlines() if "(%s)" % tag in l]

index = {}
for dp, _, fn in os.walk(root):
    for f in fn:
        if ".so" in f:
            index.setdefault(f, os.path.join(dp, f))

dest = os.path.join(out, "usr", "lib", "smbclient")
os.makedirs(dest, exist_ok=True)
seen = set()
todo = [os.path.join(root, "usr/bin/smbclient"), index["ld-linux-armhf.so.3"]]
while todo:
    p = os.path.realpath(todo.pop())
    if p in seen:
        continue
    seen.add(p)
    so = dyn(p, "SONAME")
    shutil.copy(p, os.path.join(dest, so[0] if so else os.path.basename(p)))
    for n in dyn(p, "NEEDED"):
        if n not in index:
            sys.exit("library not found: " + n)
        todo.append(index[n])
for f in ("smb.conf",):
    shutil.copy(os.path.join(here, f), dest)
os.makedirs(os.path.join(out, "usr", "bin"), exist_ok=True)
shutil.copy(os.path.join(here, "smbclient.sh"), os.path.join(out, "usr", "bin", "smbclient"))
os.chmod(os.path.join(out, "usr", "bin", "smbclient"), 0o755)
print("smbclient bundle: %d files" % len(seen))
