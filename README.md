# Bokujou Monogatari Mobile Life & Love: English Patch

Unofficial fan translation of **G-MODE Archives+ Bokujou Monogatari Mobile Life & Love**
(Steam), covering both the boy and girl routes. It is a mobile-era game in the
Harvest Moon / Friends of Mineral Town style.

**You need your own copy of the game on Steam.** This repository contains no game
files, only small difference files (diffs) and a tool that rebuilds the patched files
from your own install.

## What is translated
Menus, item names and descriptions, all shopkeeper, villager, festival, date and
wedding dialogue for both routes, the title screens, HUD labels, calendar and system
text, and the four How to Play pages (redrawn in English).

## Known limitations
- A few very long pastor/wedding explanation pages are not re-wrapped and may look crowded.
- Tested on one Steam build (see "Compatibility"). Other builds are refused, not broken.

## Install (Windows)
1. Download `BokumonoEnglishPatch.exe` from the **Releases** page.
2. Close the game. Run the exe. It finds your Steam install automatically
   (or asks you for the folder).
3. Press Enter. It backs up the originals to `english_patch_backup` inside the game
   folder, then patches the files.

Antivirus note: the exe is built by GitHub Actions from the code in this repo
(`.github/workflows/build.yml`). You can read every line, or run the Python script
instead (below).

### No exe? Use the scripts
Install [Python 3](https://www.python.org/downloads/) (tick "Add Python to PATH"), then
unzip this repo and double-click **Install.bat**. To undo, double-click **Restore.bat**.

Or from a terminal:
```
pip install lz4
python patcher/apply_patch.py            # auto-detect Steam install
python patcher/apply_patch.py "D:\path\to\GmodeArchivesPlus_bokumono_LifeAndLove"
```

## Uninstall
Run the exe again with `--restore` (`BokumonoEnglishPatch.exe --restore`), or use
Steam > Properties > Installed Files > **Verify integrity of game files**.
Saves are never touched.

## Compatibility
The patcher checks a fingerprint (SHA-256) of every file it changes. If the game is
updated, or any of those files were modified by something else, it stops and tells you
instead of changing anything. After a Steam update, verify game files, then run the
patcher again; if the game changed, a new patch release is needed.

Do not edit or replace `catalog.json`. The game verifies each bundle's checksum.

## How it works (for contributors)
- `patcher/` : the installer. `unityfs.py` reads/writes Unity asset bundles; `apply_patch.py`
  applies `bsdiff` diffs (pure-Python `bspatch.py`, no extra packages) to the *decompressed* bundle data and rebuilds each bundle.
  The rebuilt data is byte-identical to the translated build, so the game's checksum passes.
- `patches/`, `manifest.json` : generated diffs and the expected hashes.
- `translation/` : the English text, one file per script block. Entry numbers match the
  game's script file; `@` is a line break, `:` a page break, `%` the player name, `$` the
  love interest's name.
- `tools/` : the scripts used to turn the text into the game's script format, shrink the
  girl script to fit its limits, and generate the patches (`make_patches.py`, which needs `requirements-dev.txt`).
  They were written for the author's own workflow and have hard-coded paths; `NOTES.txt`
  explains the format and the limits found by testing. Building the translation needs
  the original game files, which are not included.

## Credits and legal
Translation and tooling by TK, with AI assistance. This is a fan project and is not
affiliated with or endorsed by G-MODE or the original developers; the game and its
assets belong to their respective owners. Code is MIT licensed (see LICENSE).
