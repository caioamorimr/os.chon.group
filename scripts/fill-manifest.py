#!/usr/bin/env python3
"""Fill size_bytes, md5 and sha256 in src/data/manifest.json.

Two ways to feed it (run it at the end of the image build/publish step):

  # 1) from the real image files
  python3 scripts/fill-manifest.py <dir-with-.img.xz-files> [manifest.json]

  # 2) from a SHA256SUMS file (`sha256sum *.img.xz > SHA256SUMS`), when the images are not on this machine.
  #    Only sha256 is filled; size_bytes and md5 are left as they are.
  python3 scripts/fill-manifest.py --sums SHA256SUMS [manifest.json]

Images whose file is not found are left untouched. Afterwards check the result with:
  node scripts/validate-manifest.mjs --strict-checksums
"""
import argparse, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_MANIFEST = os.path.join(HERE, '..', 'src', 'data', 'manifest.json')


def parse_sums(path):
    """Read `sha256sum` output: '<64 hex>  <file>' or '<64 hex> *<file>'."""
    out = {}
    with open(path) as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            m = re.fullmatch(r'([0-9a-fA-F]{64})\s+\*?(.+)', line)
            if not m:
                sys.exit(f'{path}:{n}: not a sha256sum line: {line!r}')
            out[os.path.basename(m.group(2))] = m.group(1).lower()
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('img_dir', nargs='?', help='directory with the .img.xz files')
    ap.add_argument('manifest', nargs='?', default=DEFAULT_MANIFEST, help='path to manifest.json')
    ap.add_argument('--sums', help='SHA256SUMS file to read instead of hashing files')
    a = ap.parse_args()
    if a.sums and a.img_dir:
        # with --sums there is no directory: the single positional argument is the manifest path
        if a.manifest != DEFAULT_MANIFEST:
            ap.error('with --sums, pass at most one positional argument (the manifest path)')
        a.manifest, a.img_dir = a.img_dir, None
    if not a.sums and not a.img_dir:
        ap.error('give either <img_dir> or --sums')

    with open(a.manifest) as f:
        manifest = json.load(f)

    sums = parse_sums(a.sums) if a.sums else None
    for key, img in manifest['images'].items():
        if sums is not None:
            digest = sums.get(img['file'])
            if not digest:
                print(f'skip   {key}: {img["file"]} not in {a.sums}')
                continue
            img['sha256'] = digest
            print(f'filled {key}: sha256 {digest[:12]}…')
            continue
        p = os.path.join(a.img_dir, img['file'])
        if not os.path.isfile(p):
            print(f'skip   {key}: {img["file"]} not found')
            continue
        sha, md5 = hashlib.sha256(), hashlib.md5()
        with open(p, 'rb') as f:
            for chunk in iter(lambda: f.read(1 << 20), b''):
                sha.update(chunk)
                md5.update(chunk)
        img['size_bytes'] = os.path.getsize(p)
        img['sha256'] = sha.hexdigest()
        img['md5'] = md5.hexdigest()
        print(f'filled {key}: {img["size_bytes"]} bytes')

    with open(a.manifest, 'w') as f:
        json.dump(manifest, f, indent=2)
        f.write('\n')


if __name__ == '__main__':
    main()
