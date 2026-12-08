"""English patch installer for G-MODE Archives+ Bokujou Monogatari Mobile Life & Love.

Rebuilds the patched game files from YOUR copy of the game plus small diff files.
No game data is distributed with this tool. Run with no arguments to auto-detect
the Steam install, pass a game folder path, or use --restore to undo.
"""
import sys, os, json, hashlib, shutil, argparse, zlib

try:
    import unityfs
    import bspatch
except ImportError as e:  # most likely: the lz4 package is missing
    print('A required Python package is missing: %s' % e)
    print('Fix: open a Command Prompt and run   pip install lz4')
    print('(or just double-click Install.bat, which does this for you)')
    input('\nPress Enter to close.')
    raise SystemExit(1)

GAME_DIR_NAME = 'GmodeArchivesPlus_bokumono_LifeAndLove'
BACKUP_DIR = 'english_patch_backup'
sha = lambda b: hashlib.sha256(b).hexdigest()


def resource(rel):
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    p = os.path.join(base, rel)
    if not os.path.exists(p):  # running from the repo: manifest/patches live one level up
        p = os.path.join(base, '..', rel)
    return p


def steam_libraries():
    libs = []
    roots = []
    try:
        import winreg
        for hive, key in ((winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam'),
                          (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\WOW6432Node\Valve\Steam')):
            try:
                with winreg.OpenKey(hive, key) as k:
                    for v in ('SteamPath', 'InstallPath'):
                        try:
                            roots.append(winreg.QueryValueEx(k, v)[0])
                        except OSError:
                            pass
            except OSError:
                pass
    except ImportError:
        pass
    roots += [r'C:\Program Files (x86)\Steam', os.path.expanduser('~/.steam/steam'),
              os.path.expanduser('~/.local/share/Steam')]
    for r in roots:
        libs.append(r)
        vdf = os.path.join(r, 'steamapps', 'libraryfolders.vdf')
        if os.path.exists(vdf):
            for line in open(vdf, encoding='utf-8', errors='ignore'):
                line = line.strip()
                if line.startswith('"path"'):
                    libs.append(line.split('"')[3].replace('\\\\', '\\'))
    return libs


def find_game():
    for lib in steam_libraries():
        p = os.path.join(lib, 'steamapps', 'common', GAME_DIR_NAME)
        if os.path.isdir(os.path.join(p, 'bokumono_LifeAndLove_Data')):
            return p
    return None


def check_game_dir(p):
    return p and os.path.isdir(os.path.join(p, 'bokumono_LifeAndLove_Data', 'StreamingAssets', 'aa'))


def state_of(entry, path):
    """returns 'original', 'patched' or 'unknown'"""
    b = open(path, 'rb').read()
    if entry['type'] == 'bundle':
        if sha(b) == entry['orig_sha256']:
            return 'original'
        try:
            if sha(unityfs.parse(b)['data']) == entry['new_data_sha256']:
                return 'patched'
        except Exception:
            pass
        return 'unknown'
    if sha(b) == entry['orig_sha256']:
        return 'original'
    return 'patched' if sha(b) == entry['new_sha256'] else 'unknown'


def build_new(entry, orig_bytes):
    delta = open(resource(entry['patch']), 'rb').read()
    if entry['type'] == 'bundle':
        po = unityfs.parse(orig_bytes)
        data = bspatch.patch(po['data'], delta)
        if sha(data) != entry['new_data_sha256'] or zlib.crc32(data) != entry['new_data_crc32']:
            raise RuntimeError('patched data does not match expected result')
        nodes = [tuple(n) for n in entry['nodes']]
        out = unityfs.build(orig_bytes, data, nodes)
        if sha(unityfs.parse(out)['data']) != entry['new_data_sha256']:
            raise RuntimeError('rebuilt bundle failed verification')
        return out
    out = bspatch.patch(orig_bytes, delta)
    if sha(out) != entry['new_sha256']:
        raise RuntimeError('patched file does not match expected result')
    return out


def install(game):
    man = json.load(open(resource('manifest.json')))
    todo = []
    for e in man['files']:
        p = os.path.join(game, *e['path'].split('/'))
        if not os.path.exists(p):
            raise SystemExit('Missing file: %s\nIs this the right game folder?' % e['path'])
        s = state_of(e, p)
        if s == 'unknown':
            bak = os.path.join(game, BACKUP_DIR, *e['path'].split('/'))
            if os.path.exists(bak) and state_of(e, bak) == 'original':
                s = 'restorable'
            else:
                raise SystemExit(
                    'File does not match the expected game version:\n  %s\n\n'
                    'This patch was made for the Steam build it was tested on. If the game was\n'
                    'updated, or other mods changed this file, use Steam > Properties > Installed\n'
                    'Files > "Verify integrity of game files" and run this again.' % e['path'])
        todo.append((e, p, s))
    n = 0
    for e, p, s in todo:
        if s == 'patched':
            print('already patched : ' + e['path'].split('/')[-1]); continue
        bak = os.path.join(game, BACKUP_DIR, *e['path'].split('/'))
        src = p
        if s == 'restorable':
            src = bak
        elif not os.path.exists(bak):
            os.makedirs(os.path.dirname(bak), exist_ok=True)
            shutil.copy2(p, bak)
        new = build_new(e, open(src, 'rb').read())
        tmp = p + '.tmp'
        open(tmp, 'wb').write(new)
        os.replace(tmp, p)
        print('patched         : ' + e['path'].split('/')[-1]); n += 1
    print('\nDone. %d file(s) patched. Originals are saved in "%s".' % (n, BACKUP_DIR))
    print('catalog.json was not touched (it must stay original).')


def restore(game):
    root = os.path.join(game, BACKUP_DIR)
    if not os.path.isdir(root):
        raise SystemExit('No backup folder found; nothing to restore.\n'
                         'You can also use Steam > Verify integrity of game files.')
    n = 0
    for d, _, files in os.walk(root):
        for f in files:
            s = os.path.join(d, f)
            dst = os.path.join(game, os.path.relpath(s, root))
            shutil.copy2(s, dst); n += 1
            print('restored        : ' + f)
    print('\nRestored %d file(s). The game is back to its original (Japanese) state.' % n)


BANNER = r"""
  ==============================================================
     Bokujou Monogatari Mobile Life & Love  -  English Patch
  ==============================================================
   Unofficial fan translation (boy and girl routes).

   This tool rebuilds the translated game files from YOUR copy
   of the game. It does not contain or download any game data.

   What will happen:
     1. It finds your Steam copy of the game (or you pick it).
     2. It saves your original files to "english_patch_backup".
     3. It patches 11 files. Your save data is not touched.

   To undo later: run Restore.bat, or use Steam's
   "Verify integrity of game files".
  ==============================================================
"""


def disable_quickedit():
    """Windows consoles freeze the program when you click inside them
    (QuickEdit mode). Turn that off so a stray click can't stall the installer."""
    try:
        import ctypes
        k = ctypes.windll.kernel32
        h = k.GetStdHandle(-10)
        mode = ctypes.c_uint32()
        if k.GetConsoleMode(h, ctypes.byref(mode)):
            k.SetConsoleMode(h, (mode.value & ~0x0040) | 0x0080)
    except Exception:
        pass


def pick_folder():
    """Ask for the game folder with a normal folder-picker window."""
    try:
        import tkinter
        from tkinter import filedialog
        root = tkinter.Tk(); root.withdraw()
        root.attributes('-topmost', True)
        p = filedialog.askdirectory(
            title='Select the game folder (the one containing bokumono_LifeAndLove_Data)')
        root.destroy()
        return p.replace('/', os.sep) if p else None
    except Exception:
        return input('Paste the game folder path (the one containing '
                     'bokumono_LifeAndLove_Data): ').strip().strip('"')


def choose_game(interactive, given):
    game = given or find_game()
    while True:
        if check_game_dir(game):
            if not interactive or given:
                return game
            print('Found the game here:\n   ' + game + '\n')
            ans = input('Press Enter to use it, or type C to choose a different folder: ').strip().lower()
            if ans != 'c':
                return game
        else:
            print('Could not find the game automatically.')
            input('Press Enter to choose the game folder yourself...')
        game = pick_folder()
        if not game:
            raise SystemExit('No folder chosen. Nothing was changed.')
        if not check_game_dir(game):
            print('\nThat folder does not look like the game folder '
                  '(it should contain "bokumono_LifeAndLove_Data"). Try again.\n')
            game = None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('game_dir', nargs='?', help='game folder (auto-detected from Steam if omitted)')
    ap.add_argument('--restore', action='store_true', help='put the original files back')
    a = ap.parse_args()
    interactive = a.game_dir is None
    disable_quickedit()
    try:
        if interactive:
            print(BANNER if not a.restore else '\n  Bokumono English Patch - RESTORE the original (Japanese) files\n')
        game = choose_game(interactive, a.game_dir)
        print('\nGame folder: ' + game + '\n')
        if a.restore:
            restore(game)
        else:
            if interactive:
                input('Close the game first. Press Enter to install the English patch...')
            print('Working, this takes a few seconds...\n')
            install(game)
    except SystemExit as e:
        if e.code not in (None, 0):
            print('\n' + str(e.code))
        raise
    except Exception:
        import traceback
        traceback.print_exc()
        print('\nSomething went wrong (see above). Files are replaced one at a time and')
        print('your originals are in "%s".' % BACKUP_DIR)
    finally:
        if interactive:
            input('\nPress Enter to close.')


if __name__ == '__main__':
    main()
