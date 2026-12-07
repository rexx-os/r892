"""r8s2 command line interface - banner, animation aur R8 engine ek jagah."""

import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from . import __version__, OWNER, TELEGRAM, INSTAGRAM, TELEGRAM_URL, INSTAGRAM_URL
from .banner import show_banner, spinner, step

PKG = Path(__file__).resolve().parent
ASSETS = PKG / "assets"
JAR = ASSETS / "r8.jar"
DEFAULT_RULES = ASSETS / "rules.pro"

HELP = """r8s2 %s - Hari Jadhav R8 Tool

USAGE
  r8s2                          banner + ye help
  r8s2 info | doctor            java, jar aur rules ka status
  r8s2 setup                    pehli baar setup (java check + demo)
  r8s2 jar  <in.jar> [opts]     jar -> shrunk/obfuscated jar
  r8s2 dex  <in.jar> [opts]     jar -> classes.dex folder
  r8s2 apk  <in.apk> [opts]     apk -> shrunk + aligned + signed apk
  r8s2 <r8 args...>             seedha R8 ko args bhejo

OPTIONS (jar / dex / apk)
  -o PATH     output       -r FILE   proguard rules
  -m N        min-api      -l FILE   android.jar (library)
  --dontwarn  missing-class warnings ignore
  --keep-all  kuch bhi shrink/obfuscate mat karo

EXAMPLES
  r8s2 jar app.jar -m 24
  r8s2 apk myapp.apk -o myapp-min.apk --dontwarn
  r8s2 --version

ENV
  R8_JAVA_OPTS   java flags (default -Xmx512m)
  R8S2_QUIET=1   banner band
""" % __version__


def _java():
    return shutil.which("java")


def _opts():
    raw = os.environ.get("R8_JAVA_OPTS")
    return raw.split() if raw else ["-Xmx512m"]


def _run(args):
    jb = _java()
    if not jb:
        step("java nahi mila - Termux me: pkg install openjdk-21", ok=False)
        return 127
    return subprocess.call([jb] + _opts() + ["-jar", str(JAR)] + list(args))


def _parse(argv, default_ext):
    o = {"out": None, "rules": str(DEFAULT_RULES), "min_api": "21", "lib": None,
         "dontwarn": False, "keep_all": False, "input": None, "ext": default_ext}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-o", "-r", "-m", "-l"):
            if i + 1 >= len(argv):
                raise SystemExit("option %s ke baad value chahiye" % a)
            key = {"-o": "out", "-r": "rules", "-m": "min_api", "-l": "lib"}[a]
            o[key] = argv[i + 1]
            i += 2
            continue
        if a == "--dontwarn":
            o["dontwarn"] = True
        elif a == "--keep-all":
            o["keep_all"] = True
        elif a.startswith("-"):
            raise SystemExit("unknown option: %s" % a)
        else:
            o["input"] = a
        i += 1
    if not o["input"]:
        raise SystemExit("input file do. Example: r8s2 jar app.jar")
    if not Path(o["input"]).is_file():
        raise SystemExit("input nahi mila: %s" % o["input"])
    if o["out"] is None:
        src = Path(o["input"])
        o["out"] = str(src.with_name(src.stem + "-r8" + o["ext"]))
    return o


def _rules(o):
    rules = o["rules"]
    if o["dontwarn"]:
        extra = Path(tempfile.mkstemp(suffix=".pro")[1])
        extra.write_text(Path(rules).read_text() + "\n-dontwarn **\n")
        rules = str(extra)
    return rules


def _common(o, classfile):
    args = ["--release"]
    if not classfile:
        # R8 classfile mode me --min-api support nahi karta
        args += ["--min-api", o["min_api"]]
    args += ["--pg-conf", _rules(o)]
    if classfile:
        args.append("--classfile")
    if o["keep_all"]:
        args += ["--no-minification", "--no-optimization"]
    if o["lib"]:
        args += ["--lib", o["lib"]]
    return args


def cmd_jar(argv):
    o = _parse(argv, ".jar")
    args = _common(o, True) + ["--output", o["out"], o["input"]]
    step("R8 classfile mode -> %s" % o["out"])
    return _run(args)


def cmd_dex(argv):
    o = _parse(argv, "-dex")
    Path(o["out"]).mkdir(parents=True, exist_ok=True)
    args = _common(o, False) + ["--output", o["out"], o["input"]]
    step("R8 dex mode -> %s/" % o["out"])
    return _run(args)


def cmd_apk(argv):
    o = _parse(argv, ".apk")
    src, dst = Path(o["input"]), Path(o["out"])
    with tempfile.TemporaryDirectory() as td:
        dexdir = Path(td) / "dex"
        args = _common(o, False) + ["--output", str(dexdir), o["input"]]
        step("1/4 R8 se apk shrink/obfuscate")
        rc = _run(args)
        if rc != 0:
            step("r8 fail hua (exit %d)" % rc, ok=False)
            return rc
        dexes = sorted(dexdir.glob("classes*.dex"))
        if not dexes:
            step("r8 ne koi dex nahi banaya", ok=False)
            return 1

        step("2/4 naye dex apk me daal rahe hain")
        with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                name = item.filename
                if name.startswith("classes") and name.endswith(".dex"):
                    continue
                upper = name.upper()
                if upper.startswith("META-INF/") and upper.endswith((".SF", ".RSA", ".DSA", ".MF")):
                    continue
                zout.writestr(item, zin.read(name))
            for dex in dexes:
                zout.write(dex, dex.name)

        step("3/4 align")
        if shutil.which("zipalign"):
            aligned = str(dst) + ".aligned"
            if subprocess.call(["zipalign", "-f", "4", str(dst), aligned]) == 0:
                os.replace(aligned, dst)
            else:
                step("zipalign fail - skip", ok=False)
        else:
            step("zipalign nahi mila - skip (pkg install zipalign)", ok=False)

        step("4/4 sign")
        if shutil.which("apksigner") and shutil.which("keytool"):
            ks = Path.home() / ".r8s2" / "debug.keystore"
            ks.parent.mkdir(parents=True, exist_ok=True)
            if not ks.exists():
                subprocess.call(["keytool", "-genkeypair", "-keystore", str(ks), "-storepass", "android",
                                 "-keypass", "android", "-alias", "androiddebugkey", "-keyalg", "RSA",
                                 "-keysize", "2048", "-validity", "10000",
                                 "-dname", "CN=Android Debug,O=Android,C=US"])
            if subprocess.call(["apksigner", "sign", "--ks", str(ks), "--ks-pass", "pass:android",
                                "--key-pass", "pass:android", str(dst)]) != 0:
                step("sign fail - apk unsigned hai", ok=False)
        else:
            step("apksigner nahi mila - apk unsigned (pkg install apksigner)", ok=False)

    step("done: %s" % dst)
    return 0


def cmd_info():
    jb = _java()
    with spinner("system check chal raha hai..."):
        java_ver = ""
        if jb:
            try:
                lines = [l for l in subprocess.run([jb, "-version"], capture_output=True, text=True).stderr.splitlines()
                         if l.strip() and not l.startswith("Picked up")]
                java_ver = lines[0] if lines else "?"
            except Exception:
                java_ver = "?"
        jar_size = JAR.stat().st_size / (1024 * 1024) if JAR.exists() else 0
    step("owner: %s" % OWNER)
    step("telegram: %s   instagram: %s" % (TELEGRAM, INSTAGRAM))
    step("r8s2: v%s   python: %s" % (__version__, sys.version.split()[0]))
    step("java: %s" % (java_ver or "NAHI MILA - pkg install openjdk-21"), ok=bool(jb))
    step("jar: %s (%.1f MB)" % (JAR, jar_size), ok=JAR.exists())
    step("rules: %s" % DEFAULT_RULES, ok=DEFAULT_RULES.exists())
    if jb and JAR.exists():
        rc = subprocess.call([jb] + _opts() + ["-jar", str(JAR), "--version"],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        step("r8 engine: %s" % ("chal raha hai" if rc == 0 else "exit %d" % rc), ok=rc == 0)
    return 0


def cmd_setup():
    with spinner("java check..."):
        jb = _java()
    step("java mila" if jb else "java nahi mila - pkg install openjdk-21", ok=bool(jb))
    with spinner("jar verify..."):
        okjar = JAR.exists() and JAR.stat().st_size > 1000000
    step("r8.jar %s" % ("theek hai (%.1f MB)" % (JAR.stat().st_size / 1048576) if okjar else "missing"), ok=okjar)
    if jb and okjar:
        with spinner("engine start kar rahe hain..."):
            rc = subprocess.call([jb] + _opts() + ["-jar", str(JAR), "--version"],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        step("engine ready" if rc == 0 else "engine exit %d" % rc, ok=rc == 0)
    print()
    print("ab try karo:  r8s2 jar app.jar -m 24")
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in ("--version", "-V", "version"):
        print("r8s2 %s" % __version__)
        return 0
    show_banner()
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(HELP)
        return 0
    cmd, rest = argv[0], argv[1:]
    try:
        if cmd in ("info", "doctor"):
            return cmd_info()
        if cmd == "setup":
            return cmd_setup()
        if cmd == "jar":
            return cmd_jar(rest)
        if cmd == "dex":
            return cmd_dex(rest)
        if cmd == "apk":
            return cmd_apk(rest)
        return _run(argv)
    except SystemExit as exc:
        step(str(exc), ok=False)
        return 2
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
