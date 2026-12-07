# R8 TOOL - Hari Jadhav

<p align="center">
  <img src="assets/banner.png" alt="R8 TOOL - Hari Jadhav" width="820">
</p>

<p align="center">
  <a href="https://instagram.com/_krishn._02"><img src="assets/instagram.svg" alt="Instagram @_krishn._02" height="46"></a>
  &nbsp;
  <a href="https://t.me/nullkrishn"><img src="assets/telegram.svg" alt="Telegram nullkrishn" height="46"></a>
</p>

<p align="center">
  <code>pkg install r8s2</code> &nbsp;|&nbsp; Termux &nbsp;|&nbsp; Android R8 shrinker &amp; obfuscator
</p>

**Owner:** Hari Jadhav  
**Telegram:** [nullkrishn](https://t.me/nullkrishn)  
**Instagram:** [_krishn._02](https://instagram.com/_krishn._02)

Android **R8** (shrinker + optimizer + obfuscator) ek hi Python package me - Termux aur Linux dono par.
Banner aur animation package ke andar hi hain, koi extra download nahi.

---

## Install (Termux)

```bash
curl -sL https://raw.githubusercontent.com/rexx-os/r892/main/install.sh | bash
```

Ya manually:

```bash
echo "deb [trusted=yes] https://rexx-os.github.io/r892/docs/ stable main" \
  > $PREFIX/etc/apt/sources.list.d/r8s2.list
pkg update && pkg install r8s2
```

Ek baar repo add hone ke baad:

```bash
pkg install r8s2      # install
pkg upgrade r8s2      # update
pkg uninstall r8s2    # remove
```

Website: **https://rexx-os.github.io/r892/docs/**

## Use

```bash
r8s2                       # banner + help
r8s2 info                  # java, jar, engine ka status
r8s2 setup                 # pehli baar setup (animation ke saath)

r8s2 jar app.jar -m 24     # jar -> shrunk jar
r8s2 dex app.jar           # jar -> classes.dex folder
r8s2 apk myapp.apk --dontwarn   # apk -> shrunk + aligned + signed

r8s2 --version
```

R8 ke saare flags seedhe bhi chalte hain:

```bash
r8s2 --release --min-api 24 --pg-conf rules.pro --output out.jar --classfile app.jar
```

### Options

| Flag | Kaam |
|---|---|
| `-o PATH` | output path |
| `-r FILE` | apni ProGuard rules |
| `-m N` | min-api (default 21) |
| `-l FILE` | android.jar / library jar |
| `--dontwarn` | missing-class warnings ignore |
| `--keep-all` | kuch bhi shrink/obfuscate na karo |

### Environment

| Variable | Kaam |
|---|---|
| `R8_JAVA_OPTS` | java flags, default `-Xmx512m` (bade apk par `-Xmx1024m`) |
| `R8S2_QUIET=1` | banner band |
| `NO_COLOR=1` | colours band |

## Package me kya hai

```
r8s2/
  assets/r8.jar    R8 engine + launcher + banner (ek hi jar)
  assets/rules.pro default ProGuard rules
  banner.py        colourful banner + spinner animation
  cli.py           commands
```

`java -jar r8s2/assets/r8.jar --version` bhi chalega - banner aur engine dono usi jar me hain.

## GPG

Public key: [`keys/publickey.asc`](keys/publickey.asc)

```
Fingerprint : 2444 FE63 A155 1806 365C 288D 6862 3D0C A163 DE08
UID         : ZeroPlayer1 <zero17965900373913e4fb@game.local>
```

Verify:

```bash
gpg --import keys/publickey.asc
gpg --verify r8s2-1.0.0.tar.gz.asc r8s2-1.0.0.tar.gz
```

## GitHub Pages (apt repo ke liye zaroori)

`docs/` folder hi apt repo hai. Ek baar repo par enable karna hai:

**Settings → Pages → Source: Deploy from a branch → Branch: `main`, folder: `/docs`**

Uske baad repo yahan live ho jayega:

```
https://rexx-os.github.io/r892/
  dists/stable/Release
  dists/stable/main/binary-all/Packages.gz
  pool/main/r/r8s2/r8s2_1.0.0_all.deb
```

Package update karna ho to:

```bash
python3 scripts/build-termux-repo.py   # deb + repo dobara bana deta hai
git add docs && git commit -m "r8s2 1.0.1" && git push
```

## Publish (maintainer ke liye)

Package update karna ho to:

```bash
python3 scripts/build-termux-repo.py     # deb + apt repo dobara banata hai
git add docs && git commit -m "r8s2 1.0.1" && git push
```

Version badalna ho to `scripts/build-termux-repo.py` ke top par `VER = "1.0.1"` kar do.
GitHub Pages `/docs` se serve karta hai, isliye push karte hi naya version live ho jaata hai.

## License

Package ka code MIT. Andar ka **R8 engine Google ka open-source (Apache-2.0)** code hai -
launcher, banner, CLI aur packaging is repo ka kaam hai.
