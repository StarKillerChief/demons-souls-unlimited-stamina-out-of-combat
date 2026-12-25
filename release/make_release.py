#!/usr/bin/env python3
"""make_release.py <python-3.13.9-embed-amd64.zip> <output folder>: the zip for the players. The same input gives the same bytes.
Python's official package is given as a file (python.org/ftp/python/3.13.9/) and checked; nothing is downloaded here."""
import hashlib, io, os, re, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); TOP = 'Unlimited Stamina/'      # short: Windows limits the length of a path
SHA = '91d828c2da3a029b41699e918674a0cb379c02cf20dab9c501306885f837402a'
OURS = {'INSTALL.bat': 'INSTALL.bat', 'REMOVE.bat': 'REMOVE.bat', 'README.txt': 'release/README.txt', 'LICENSE.txt': 'LICENSE', 'THIRD_PARTY.txt': 'THIRD_PARTY.md',
        **{'tools/' + f: 'tools/' + f for f in ('install_mod.py', 'build_mod.py', 'stamina_ai.lua', 'stamina_event.lua')}}


def main():
    py = open(sys.argv[1], 'rb').read()
    if hashlib.sha256(py).hexdigest() != SHA: sys.exit('this is not the expected Python package')
    files = {}
    for to, src in OURS.items():
        b = open(os.path.join(REPO, *src.split('/')), 'rb').read()
        if to.endswith(('.bat', '.txt')): b = b.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
        if to == 'README.txt': b = b'\xef\xbb\xbf' + b          # so that every Notepad shows the accents
        files[to] = b
    with zipfile.ZipFile(io.BytesIO(py)) as z: files.update({'python/' + n: z.read(n) for n in z.namelist() if not n.endswith('/')})
    version = re.search(r"VERSION = '([^']+)'", files['tools/install_mod.py'].decode()).group(1); out = os.path.join(sys.argv[2], 'Unlimited-Stamina-Out-of-Combat-%s.zip' % version); os.makedirs(sys.argv[2], exist_ok=True)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n in sorted(files):
            i = zipfile.ZipInfo(TOP + n, (2026, 12, 25, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16; i.create_system = 0; z.writestr(i, files[n])
    h = hashlib.sha256(open(out, 'rb').read()).hexdigest()
    with open(out + '.sha256', 'w', newline='\n') as f: f.write('%s *%s\n' % (h, os.path.basename(out)))
    print(out, os.path.getsize(out), h)


main()
