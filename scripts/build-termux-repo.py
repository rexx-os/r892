#!/usr/bin/env python3
"""r8s2 Termux apt repository builder.

Banata hai:
  docs/  -> GitHub Pages root (apt repo)
      dists/stable/Release
      dists/stable/main/binary-all/Packages(.gz)
      pool/main/r/r8s2/r8s2_<ver>_all.deb

Chalane ke liye:  python3 scripts/build-termux-repo.py
Termux ke bahar test karna ho to:  PREFIX=/tmp/fakeprefix python3 scripts/build-termux-repo.py
"""

import gzip
import hashlib
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = "r8s2"
VER = "1.0.0"
ARCH = "all"
PREFIX = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
MAINTAINER = "Hari Jadhav"
HOMEPAGE = "https://github.com/rexx-os/r892"
DEPENDS = "python, openjdk-21"
DESC = ("Hari Jadhav R8 Tool - Android R8 shrinker, optimizer aur obfuscator. "
        "Banner, animation aur R8 engine ek hi package me.")
DOCS = ROOT / "docs"
BUILD = ROOT / "build" / "deb"


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("command fail: %s\n%s%s" % (" ".join(map(str, cmd)), r.stdout, r.stderr))
    return r.stdout


def stage_package():
    if BUILD.exists():
        shutil.rmtree(BUILD)
    pkg_path = PREFIX.lstrip("/")
    stage = BUILD / "pkg"
    lib = stage / pkg_path / "lib" / PKG / PKG
    bindir = stage / pkg_path / "bin"
    (lib / "assets").mkdir(parents=True, exist_ok=True)
    bindir.mkdir(parents=True, exist_ok=True)
    (stage / "DEBIAN").mkdir(parents=True, exist_ok=True)

    for f in ("__init__.py", "banner.py", "cli.py", "__main__.py"):
        shutil.copy2(ROOT / "r8s2" / f, lib / f)
    for f in ("r8.jar", "rules.pro"):
        shutil.copy2(ROOT / "r8s2" / "assets" / f, lib / "assets" / f)

    launcher = bindir / "r8s2"
    launcher.write_text(
        "#!/data/data/com.termux/files/usr/bin/sh\n"
        "# Hari Jadhav R8 Tool | owner: Hari Jadhav | t.me/nullkrishn | @_krishn._02\n"
        'PREFIX_DIR="${PREFIX:-%s}"\n'
        'PYTHONPATH="$PREFIX_DIR/lib/%s${PYTHONPATH:+:$PYTHONPATH}"\n'
        "export PYTHONPATH\n"
        'exec python -m %s "$@"\n' % (PREFIX, PKG, PKG)
    )
    launcher.chmod(0o755)

    size_kb = int(subprocess.run(["du", "-sk", str(stage)], capture_output=True, text=True).stdout.split()[0])
    control = (
        "Package: %s\nVersion: %s\nArchitecture: %s\nMaintainer: %s\n"
        "Depends: %s\nInstalled-Size: %d\nSection: devel\nPriority: optional\n"
        "Homepage: %s\nDescription: %s\n"
        % (PKG, VER, ARCH, MAINTAINER, DEPENDS, size_kb, HOMEPAGE, DESC)
    )
    (stage / "DEBIAN" / "control").write_text(control)

    # md5sums
    lines = []
    for path in sorted(stage.rglob("*")):
        if path.is_file() and "DEBIAN" not in path.parts:
            rel = "./" + str(path.relative_to(stage))
            digest = hashlib.md5(path.read_bytes()).hexdigest()
            lines.append("%s  %s" % (digest, rel))
    (stage / "DEBIAN" / "md5sums").write_text("\n".join(lines) + "\n")

    os.chmod(stage / "DEBIAN", 0o755)
    for f in ("control", "md5sums"):
        os.chmod(stage / "DEBIAN" / f, 0o644)

    out = BUILD / ("%s_%s_%s.deb" % (PKG, VER, ARCH))
    subprocess.run(["dpkg-deb", "--build", "--root-owner-group", str(stage), str(out)],
                   check=True, capture_output=True)
    return out


def build_repo(deb):
    info = subprocess.run(["dpkg-deb", "-f", str(deb), "Installed-Size"],
                          capture_output=True, text=True).stdout.strip()
    installed_kb = int(info) if info.isdigit() else 0
    pool = DOCS / "pool" / "main" / "r" / PKG
    pool.mkdir(parents=True, exist_ok=True)
    shutil.copy2(deb, pool / deb.name)

    bdir = DOCS / "dists" / "stable" / "main" / "binary-all"
    bdir.mkdir(parents=True, exist_ok=True)

    deb_size = deb.stat().st_size
    packages = (
        "Package: %s\nVersion: %s\nArchitecture: %s\nMaintainer: %s\n"
        "Installed-Size: %d\nDepends: %s\nFilename: pool/main/r/%s/%s\n"
        "Size: %d\nMD5sum: %s\nSHA256: %s\nSection: devel\nPriority: optional\n"
        "Homepage: %s\nDescription: %s\n"
        % (PKG, VER, ARCH, MAINTAINER, installed_kb, DEPENDS, PKG, deb.name, deb_size,
           hashlib.md5(deb.read_bytes()).hexdigest(),
           hashlib.sha256(deb.read_bytes()).hexdigest(), HOMEPAGE, DESC)
    )
    (bdir / "Packages").write_text(packages)
    with open(bdir / "Packages", "rb") as src, gzip.open(bdir / "Packages.gz", "wb") as dst:
        dst.write(src.read())

    rel_lines = []
    for name in ("Packages", "Packages.gz"):
        data = (bdir / name).read_bytes()
        rel_lines.append(" %s %d main/binary-all/%s" % (hashlib.md5(data).hexdigest(), len(data), name))
    sha_lines = []
    for name in ("Packages", "Packages.gz"):
        data = (bdir / name).read_bytes()
        sha_lines.append(" %s %d main/binary-all/%s" % (hashlib.sha256(data).hexdigest(), len(data), name))

    release = (
        "Origin: %s\nLabel: %s\nSuite: stable\nCodename: stable\n"
        "Architectures: %s\nComponents: main\nDescription: Hari Jadhav R8 Tool apt repository\n"
        "Date: %s\nMD5Sum:\n%s\nSHA256:\n%s\n"
        % (PKG, PKG, ARCH, time.strftime("%a, %d %b %Y %H:%M:%S UTC", time.gmtime()),
           "\n".join(rel_lines), "\n".join(sha_lines))
    )
    (DOCS / "dists" / "stable" / "Release").write_text(release)
    return pool / deb.name


def main():
    if not shutil.which("dpkg-deb"):
        sys.exit("dpkg-deb nahi mila (pkg install dpkg)")
    deb = stage_package()
    target = build_repo(deb)
    print("deb   :", deb, "(%.1f MB)" % (deb.stat().st_size / 1048576))
    print("repo  :", DOCS)
    print("pool  :", target)
    print()
    print("install.sh se install, ya manually:")
    print("  echo 'deb [trusted=yes] https://rexx-os.github.io/r892/ stable main' \\")
    print("    > $PREFIX/etc/apt/sources.list.d/r8s2.list")
    print("  pkg update && pkg install r8s2")


if __name__ == "__main__":
    main()
