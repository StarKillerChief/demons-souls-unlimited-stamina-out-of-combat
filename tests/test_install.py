#!/usr/bin/env python3
"""test_install.py <the game's USRDIR> [--zip <release zip>]
Installs, reinstalls and removes in a new temporary folder (spaces and accents in its name) that looks like a portable Soulbrandt, and compares every byte.
With --zip the real INSTALL.bat and REMOVE.bat of the release are run, with the Python inside it. The game's folder is only read.
Every run names its own Soulbrandt folder, and the user's folders (APPDATA and so on) point into the temporary folder: a real install cannot be reached."""
import hashlib, json, os, shutil, subprocess, sys, tempfile, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); GAME = os.path.abspath(sys.argv[1])
ZIP = sys.argv[sys.argv.index('--zip') + 1] if '--zip' in sys.argv else None
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(REPO, 'tools'))
import install_mod as F  # noqa: E402
ROOT = tempfile.mkdtemp(prefix='Stamina teste (ção) ')
HOME = os.path.join(ROOT, 'home')
N = [0, 0]


def check(what, ok, extra=''):
    N[0] += 1; N[1] += not ok
    print('ok  ' if ok else 'FAIL', what, '' if ok else extra)


def data(p):
    with open(p, 'rb') as f: return f.read()


def snap(d):
    out = {}
    for a, D, files in os.walk(d):
        for n in D: out[os.path.relpath(os.path.join(a, n), d) + '/'] = ''
        for n in files: out[os.path.relpath(os.path.join(a, n), d)] = hashlib.sha256(data(os.path.join(a, n))).hexdigest()
    return out


def put(p, b):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'wb') as f: f.write(b)


def soulbrandt(name, order=None, mods=(), version='0.2.2', game=None):
    d = os.path.join(ROOT, name)
    put(d + '/Soulbrandt.exe', b'not a program'); put(d + '/portable.txt', b''); put(d + '/data/gamedata/save.dat', b'a save')
    put(d + '/setup/release-info.txt', ('version=%s\n' % version).encode())
    put(d + '/data/setup-data/setup/ready.txt', ('# x\nformat=1\ngame=%s\n' % (game or os.path.dirname(os.path.dirname(GAME)))).encode())
    for m, files in mods:
        for rel, b in files.items(): put(os.path.join(d, 'data', 'mods', m, rel), b)
    if order is not None: put(d + '/data/mods/load_order.txt', order)
    return d


PACK = os.path.join(ROOT, 'Área de Trabalho', 'Unlimited Stamina')


def run(do, d, *more):
    assert os.path.abspath(d).startswith(ROOT + os.sep)
    e = {k: v for k, v in os.environ.items() if not k.upper().startswith('DES_')}
    e.update(STAMINA_NO_PAUSE='1', PYTHONDONTWRITEBYTECODE='1', APPDATA=HOME + '\\Roaming', LOCALAPPDATA=HOME + '\\Local', USERPROFILE=HOME)
    a = ['--lang', 'en', '--soulbrandt', d] + list(more)
    if ZIP:
        bat = os.path.join(PACK, {'install': 'INSTALL.bat', 'remove': 'REMOVE.bat'}[do])
        cmd = 'cmd /d /c ""%s" %s"' % (bat, ' '.join(x if x.startswith('--') else '"%s"' % x for x in a))
    else: cmd = [sys.executable, '-I', '-X', 'utf8', os.path.join(REPO, 'tools', 'install_mod.py'), do] + a
    r = subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL, env=e)
    return r.returncode, (r.stdout + r.stderr).decode('utf-8', 'replace')


def mods(d): return os.path.join(d, 'data', 'mods')


def order(d): return data(os.path.join(mods(d), 'load_order.txt'))


def ours(d): return {k: hashlib.sha256(data(os.path.join(mods(d), 'Unlimited Stamina Out of Combat', k))).hexdigest() for k in F.TESTED}


def tests():
    other = ('Outro mod é', {'PS3_GAME/USRDIR/menu/x.tpf.dcx': b'1234', 'leia.txt': b'a'})
    first = '\ufeff# my note\r\non Outro mod é\r\nOFF  gone\r\nfree words'
    d = soulbrandt('Soulbrandt ação 1', first.encode(), [other]); a = snap(d); c, o = run('install', d); b = snap(d)
    check('install works', c == 0 and 'DONE' in o, o)
    check('the files are the tested ones', ours(d) == F.TESTED and 'identical' in o, o)
    check('nothing else changed', {k: v for k, v in b.items() if 'Unlimited Stamina Out of Combat' not in k and 'load_order' not in k} == {k: v for k, v in a.items() if 'load_order' not in k})
    check('our line is the first mod, the rest is as it was', order(d) == first.replace('on Outro', 'on Unlimited Stamina Out of Combat\r\non Outro').encode(), order(d))
    c, o = run('install', d); check('installing again changes nothing', c == 0 and snap(d) == b, o)
    c, o = run('remove', d); check('remove gives back every byte', c == 0 and snap(d) == a, o)
    c, o = run('remove', d); check('remove twice is harmless', c == 0 and 'not installed' in o and snap(d) == a, o)
    c, o = run('install', d); check('reinstall gives the same bytes', snap(d) == b, o)
    put(mods(d) + '/load_order.txt', '# written by the game\noff Unlimited Stamina Out of Combat\non Outro mod é\non later\n'.encode()); put(mods(d) + '/Unlimited Stamina Out of Combat/my notes.txt', b'mine')
    c, o = run('install', d); check("the player's file in our folder survives a reinstall", os.path.isfile(mods(d) + '/Unlimited Stamina Out of Combat/my notes.txt') and ours(d) == F.TESTED, o)
    c, o = run('remove', d); check('order changed by the game: only our line goes', order(d) == '# written by the game\non Outro mod é\non later\n'.encode(), order(d))
    check("the player's file is left", os.listdir(mods(d) + '/Unlimited Stamina Out of Combat') == ['my notes.txt'] and 'not ours' in o, o)
    a = snap(d); c, o = run('install', d); check('a folder of that name that is not ours stops it', c == 1 and 'already a folder' in o and snap(d) == a, o)

    d = soulbrandt('2'); a = snap(d); c, o = run('install', d); check('no mods folder yet: made', c == 0 and ours(d) == F.TESTED, o)
    c, o = run('remove', d); check('and taken away again', snap(d) == a, o)

    script = {'PS3_GAME/USRDIR/script/m02.luabnd.dcx.sdat': b"someone else's script"}
    d = soulbrandt('3', b'on A\non Scripts\non B', [('A', {'x.txt': b''}), ('Scripts', script), ('B', {'x.txt': b''})]); a = snap(d); c, o = run('install', d)
    check('a mod with the same script stays above and is named', c == 0 and order(d) == b'on A\non Scripts\non Unlimited Stamina Out of Combat\non B' and '"Scripts"' in o and 'Boletarian Palace' in o, o)
    run('remove', d); check('and all is as before', snap(d) == a)

    B = F.builder; has = B.pack_dcx(B.patch_scripts(data(GAME + '/script/m01.luabnd'))[0])
    d = soulbrandt('4', b'on North\n', [('North', {'script/m01.luabnd.dcx.sdat': has})]); a = snap(d); c, o = run('install', d)
    check('a mod that has it inside stops it', c == 1 and 'already has unlimited stamina' in o and snap(d) == a, o)

    for what, d, word in (('missing game folder', soulbrandt('5', game='C:\\not here\\jogo'), 'game folder is not there'),
                          ('Soulbrandt without mods', soulbrandt('6', version='0.1.7'), '0.2.0'),
                          ('not a Soulbrandt folder', os.path.join(ROOT, 'nowhere'), 'no Soulbrandt.exe')):
        a = snap(d); c, o = run('install', d); check(what + ': plain message, nothing changed', c == 1 and word in o and 'Traceback' not in o and snap(d) == a, o)

    g = soulbrandt('7'); jogo = ROOT + '/jogo'; put(jogo + '/PS3_GAME/USRDIR/script/m01.luabnd', data(GAME + '/script/m01.luabnd')); put(jogo + '/PS3_GAME/PARAM.SFO', b'BLES00932')
    a = snap(g); c, o = run('install', g, '--game', jogo); check('another version of the game: plain message', c == 1 and 'BLUS30443' in o and snap(g) == a, o)
    put(jogo + '/PS3_GAME/PARAM.SFO', b'BLUS30443'); c, o = run('install', g, '--game', jogo)
    check('a game with files missing: plain message, nothing left behind', c == 1 and 'could not be made' in o and snap(g) == a, o)

    # the older name of this mod: made as the first package made it
    old = 'on A\non Free Run\non B\n'.encode(); d = soulbrandt('8', b'on A\non B\n', [('A', {'x.txt': b''}), ('B', {'x.txt': b''})]); a = snap(d); run('install', d); m = mods(d); os.rename(m + '/' + F.NAME, m + '/Free Run')
    note = json.loads(data(m + '/Free Run/' + F.NOTE)); os.remove(m + '/Free Run/' + F.NOTE); note.update(mod='free-run', order_after=hashlib.sha256(old).hexdigest()); put(m + '/Free Run/free-run.json', json.dumps(note).encode()); put(m + '/load_order.txt', old)
    c, o = run('install', d); check('an older "Free Run" folder is replaced', c == 0 and ours(d) == F.TESTED and sorted(os.listdir(m)) == ['A', 'B', F.NAME, 'load_order.txt'] and b'Free Run' not in order(d) and order(d).count(F.NAME.encode()) == 1 and 'was replaced' in o, (o, order(d), os.listdir(m)))
    c, o = run('remove', d); check('and remove gives back what was there before it', c == 0 and snap(d) == a, o)
    put(m + '/Free Run/free-run.json', json.dumps(note).encode()); put(m + '/Free Run/README.txt', b'x'); put(m + '/load_order.txt', old); c, o = run('remove', d); check('REMOVE.bat alone also takes the older folder away', c == 0 and snap(d) == a, o)

    # the search only looks: nothing is installed here
    os.environ.update(APPDATA=HOME + '\\Roaming', LOCALAPPDATA=HOME + '\\Local', USERPROFILE=HOME)
    F.HERE = os.path.join(ROOT, 'Unlimited Stamina', 'tools'); check('a Soulbrandt beside the package is found', os.path.dirname(F.find_program() or '') == ROOT, F.find_program())


if __name__ == '__main__':
    try:
        if ZIP:
            with zipfile.ZipFile(ZIP) as z: z.extractall(os.path.dirname(PACK))
        tests()
    finally: shutil.rmtree(ROOT, ignore_errors=True)
    print('%d checks, %d failed' % tuple(N)); print('temporary folder gone:', not os.path.exists(ROOT)); sys.exit(bool(N[1]))
