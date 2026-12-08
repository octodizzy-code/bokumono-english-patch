"""Developer tool: builds patches/ + manifest.json from original and translated files.
Usage: python make_patches.py ORIGINALS_DIR PATCHED_DIR
Both dirs hold files with the SAME file names (the .bundle files and Assembly-CSharp.dll).
"""
import sys, os, json, hashlib, zlib
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'patcher'))
import bsdiff4
import unityfs

BUNDLE_DIR = 'bokumono_LifeAndLove_Data/StreamingAssets/aa/StandaloneWindows64'
DLL_DIR = 'bokumono_LifeAndLove_Data/Managed'
sha = lambda b: hashlib.sha256(b).hexdigest()


def main(orig_dir, new_dir, out_dir):
    os.makedirs(os.path.join(out_dir, 'patches'), exist_ok=True)
    entries = []
    for name in sorted(os.listdir(new_dir)):
        if not (name.endswith('.bundle') or name == 'Assembly-CSharp.dll'):
            continue
        o = open(os.path.join(orig_dir, name), 'rb').read()
        n = open(os.path.join(new_dir, name), 'rb').read()
        if name.endswith('.bundle'):
            po, pn = unityfs.parse(o), unityfs.parse(n)
            delta = bsdiff4.diff(po['data'], pn['data'])
            e = dict(path=BUNDLE_DIR + '/' + name, type='bundle', orig_sha256=sha(o),
                     orig_data_sha256=sha(po['data']), new_data_sha256=sha(pn['data']),
                     new_data_crc32=zlib.crc32(pn['data']), nodes=[list(x) for x in pn['nodes']])
        else:
            delta = bsdiff4.diff(o, n)
            e = dict(path=DLL_DIR + '/' + name, type='raw', orig_sha256=sha(o), new_sha256=sha(n))
        pf = name + '.bsdiff'
        open(os.path.join(out_dir, 'patches', pf), 'wb').write(delta)
        e['patch'] = 'patches/' + pf
        entries.append(e)
        print('%-75s patch %7d bytes' % (name, len(delta)))
    json.dump(dict(version=1, files=entries), open(os.path.join(out_dir, 'manifest.json'), 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else '.')
