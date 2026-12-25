#!/usr/bin/env python3
"""Unlimited Stamina Out of Combat: installs or removes the mod in Soulbrandt (0.2.0 or later). INSTALL.bat and REMOVE.bat call this.

    install_mod.py install | remove  [--soulbrandt FOLDER] [--game FOLDER] [--lang en|pt]

It writes in one place only: Soulbrandt's mods folder (our own mod folder, and one line in load_order.txt).
The game's folder and the other mods are only read. Saves are never opened. No network.
Python's standard library only."""
import argparse, base64, contextlib, ctypes, hashlib, io, json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import build_mod as builder  # noqa: E402

VERSION = '1.0.0'
NAME = 'Unlimited Stamina Out of Combat'      # the mod's folder
MOD = 'unlimited-stamina-out-of-combat'
OLD_NAME, OLD_NOTE, OLD_MOD = 'Free Run', 'free-run.json', 'free-run'      # what this mod was called before 1.0.0
NOTE = 'unlimited-stamina.json'       # what we wrote and what load_order.txt was before; lives in the mod's folder
ORDER = 'load_order.txt'
# SHA-256 of the files the tested build has. They hold no game data; they tell whether this PC made the same files.
TESTED = {
    'PS3_GAME/USRDIR/param/gameparam/gameparamna.parambnd.dcx': '88d11dff276b4a68f8909ef99aa6dc9901f64e875d5ab35cbde158853e4ada00',
    'PS3_GAME/USRDIR/script/m01.luabnd.dcx.sdat': '3a77460fd1362badfdb0794da96ea1a6a15ffb5940207036d0c00738fb0a113f',
    'PS3_GAME/USRDIR/script/m02.luabnd.dcx.sdat': '215d3de40b2c61389520c32a1cca9a6cab3414d579b0c41b7071afa0b430cd93',
    'PS3_GAME/USRDIR/script/m03.luabnd.dcx.sdat': 'cfaa5b4d2e7222c77d8f98d42b77060aea180cb1ee40892522b44af13f89aae9',
    'PS3_GAME/USRDIR/script/m04.luabnd.dcx.sdat': '8ddae00e67a550607656f77ef61369dcd7d95b7071c66b0314bab3539da8a5fc',
    'PS3_GAME/USRDIR/script/m05.luabnd.dcx.sdat': '349a11f328d460dbf19c8f7a0d2a567ae913905a0bae744cf99f073de8938c9f',
    'PS3_GAME/USRDIR/script/m06.luabnd.dcx.sdat': 'ba80d7b050b9d15ef5321c6e7526a25c92ddc302e53cd33fbacb21699d781695',
    'PS3_GAME/USRDIR/script/m08.luabnd.dcx.sdat': '467d442a7b723257cc64a402dc8dbb0ab5f40cb00dd12e03b76ee9b0c51598ee',
}
TEXT = {
    'en': {
        'found': 'Soulbrandt found in:\n  %s',
        'use': 'Press Enter to use it, or drag another Soulbrandt folder into this window and press Enter: ',
        'ask': 'I did not find Soulbrandt. Drag the folder that holds Soulbrandt.exe into this window and press Enter\n(or just press Enter to give up): ',
        'not_program': 'There is no Soulbrandt.exe in this folder:\n  %s\nChoose the folder that holds Soulbrandt.exe.',
        'none': 'No Soulbrandt folder was given.',
        'old': 'This Soulbrandt (%s) has no mods. Version 0.2.0 or later is needed.',
        'running': 'Soulbrandt is open. Close it and try again.',
        'not_ready': 'Soulbrandt has not prepared the game on this PC yet. Open Soulbrandt.exe, let it finish, close it and try again.',
        'no_game': 'The game folder is not there:\n  %s\nIf you moved the game, open Soulbrandt once so that it finds it again. If it is on another drive, plug it in.',
        'version': 'This is not the US version of Demon\'s Souls (BLUS30443), the only one this mod knows:\n  %s',
        'build': 'The mod could not be made from your game files:\n  %s',
        'taken': 'There is already a folder with this name that this installer did not make:\n  %s\nRename it or take it away first.',
        'north': 'The mod "%s" already has unlimited stamina out of combat inside. You do not need this one, and both must not be on together.\nTurn that mod off if you want this one by itself.',
        'working': 'Making the mod from your own game files...',
        'same': 'The files are identical to the tested ones.',
        'differs': 'NOTE: your game files differ from the ones this mod was tested with. It may still work, but this was not tested.',
        'shared': 'NOTE: "%s" is on and changes the same files. It stays as it is and comes first, so running still costs stamina in: %s.',
        'profile': 'NOTE: you use a mod profile (soulbrandt.me3), so Soulbrandt does not read load_order.txt. Add "%s" to your profile yourself.',
        'renamed': 'The older folder "%s" of this mod was replaced.',
        'done': 'DONE. Unlimited Stamina Out of Combat is installed and on. Open Soulbrandt and play.\nOnline play stays off while it is on, because it changes how the game plays.',
        'absent': 'Unlimited Stamina Out of Combat is not installed here. Nothing was changed.',
        'left': 'NOTE: this folder holds files that are not ours, so it was left there:\n  %s',
        'removed': 'DONE. Unlimited Stamina Out of Combat was removed. Your saves and other mods were not touched.',
        'denied': 'Windows did not let me write here:\n  %s\nClose Soulbrandt and any window showing this folder, then try again.',
        'stopped': 'STOPPED. Nothing was changed.',
        'worlds': {'m01': 'the Nexus', 'm02': 'Boletarian Palace', 'm03': 'Shrine of Storms', 'm04': 'Tower of Latria', 'm05': 'Valley of Defilement', 'm06': 'Stonefang Tunnel', 'm08': 'the tutorial'},
    },
    'pt': {
        'found': 'Soulbrandt encontrado em:\n  %s',
        'use': 'Aperte Enter para usar esta pasta, ou arraste outra pasta do Soulbrandt para esta janela e aperte Enter: ',
        'ask': 'Não encontrei o Soulbrandt. Arraste a pasta onde está o Soulbrandt.exe para esta janela e aperte Enter\n(ou só aperte Enter para desistir): ',
        'not_program': 'Não há Soulbrandt.exe nesta pasta:\n  %s\nEscolha a pasta onde está o Soulbrandt.exe.',
        'none': 'Nenhuma pasta do Soulbrandt foi informada.',
        'old': 'Este Soulbrandt (%s) não tem mods. É preciso a versão 0.2.0 ou mais nova.',
        'running': 'O Soulbrandt está aberto. Feche e tente de novo.',
        'not_ready': 'O Soulbrandt ainda não preparou o jogo neste PC. Abra o Soulbrandt.exe, espere terminar, feche e tente de novo.',
        'no_game': 'A pasta do jogo não está mais aqui:\n  %s\nSe você mudou o jogo de lugar, abra o Soulbrandt uma vez para ele achar de novo. Se está em outro disco, conecte o disco.',
        'version': 'Esta não é a versão americana do Demon\'s Souls (BLUS30443), a única que este mod conhece:\n  %s',
        'build': 'Não consegui montar o mod com os arquivos do seu jogo:\n  %s',
        'taken': 'Já existe uma pasta com este nome que não foi feita por este instalador:\n  %s\nMude o nome dela ou tire ela daí primeiro.',
        'north': 'O mod "%s" já tem a stamina ilimitada fora de combate dentro dele. Você não precisa deste, e os dois não podem ficar ligados juntos.\nDesligue aquele mod se quiser só este.',
        'working': 'Montando o mod com os arquivos do seu próprio jogo...',
        'same': 'Os arquivos são idênticos aos testados.',
        'differs': 'AVISO: os arquivos do seu jogo são diferentes dos usados nos testes. Pode funcionar, mas isso não foi testado.',
        'shared': 'AVISO: "%s" está ligado e muda os mesmos arquivos. Ele fica como está e vem primeiro, então correr ainda gasta stamina em: %s.',
        'profile': 'AVISO: você usa um perfil de mods (soulbrandt.me3), então o Soulbrandt não lê o load_order.txt. Coloque "%s" no seu perfil.',
        'renamed': 'A pasta antiga deste mod, "%s", foi trocada pela nova.',
        'done': 'PRONTO. O mod Stamina Ilimitada Fora de Combate está instalado e ligado. Abra o Soulbrandt e jogue.\nO jogo online fica desligado enquanto ele estiver ligado, porque ele muda a jogabilidade.',
        'absent': 'O mod Stamina Ilimitada Fora de Combate não está instalado aqui. Nada foi mudado.',
        'left': 'AVISO: esta pasta tem arquivos que não são nossos, então ela ficou lá:\n  %s',
        'removed': 'PRONTO. O mod Stamina Ilimitada Fora de Combate foi removido. Seus saves e outros mods não foram tocados.',
        'denied': 'O Windows não me deixou gravar aqui:\n  %s\nFeche o Soulbrandt e qualquer janela aberta nesta pasta e tente de novo.',
        'stopped': 'PAREI. Nada foi mudado.',
        'worlds': {'m01': 'Nexus', 'm02': 'Palácio de Boletaria', 'm03': 'Santuário das Tempestades', 'm04': 'Torre de Latria', 'm05': 'Vale da Profanação', 'm06': 'Túnel de Stonefang', 'm08': 'tutorial'},
    },
}
T = TEXT['en']


class Stop(Exception):
    pass


def stop(key, *a):
    raise Stop(T[key] % a if a else T[key])


# --- finding things: fixed places only, never a search of the disk; the rules are Soulbrandt's own ------------------
def is_program(d): return bool(d) and os.path.isfile(os.path.join(d, 'Soulbrandt.exe'))


def children(d):
    try: return [c for c in (os.path.join(d, n) for n in sorted(os.listdir(d))[:400]) if is_program(c)]
    except OSError: return []


def first_line(path, key=''):
    try:
        for line in open(path, encoding='utf-8-sig', errors='replace'):
            line = line.strip()
            if line and not line.startswith('#') and line.startswith(key): return line[len(key):].strip()
    except OSError: pass
    return None


def env_folder(name, *home): return os.environ.get(name) or os.path.join(os.path.expanduser('~'), *home)


def find_program():
    up = [os.path.dirname(HERE)]
    for _ in range(3): up.append(os.path.dirname(up[-1]))
    drive = (os.environ.get('SystemDrive') or 'C:') + os.sep; home = os.path.expanduser('~'); local = env_folder('LOCALAPPDATA', 'AppData', 'Local')
    places = list(up)
    for d in up[1:]: places += children(d)          # beside this package first, then what our mod manager uses
    places.append(first_line(os.path.join(env_folder('APPDATA', 'AppData', 'Roaming'), 'DemonsSoulsModManager', 'settings.txt'), 'program_dir='))
    usual = [os.path.join(local, 'Programs'), local, drive, home, os.path.join(home, 'Desktop'), os.path.join(home, 'Downloads')] + [os.environ[k] for k in ('ProgramFiles',) if os.environ.get(k)]
    places += [os.path.join(d, 'Soulbrandt') for d in usual] + children(drive + 'Soulbrandt') + children(os.path.join(home, 'Desktop')) + children(os.path.join(home, 'Downloads'))
    return next((os.path.abspath(d) for d in places if is_program(d)), None)


def ask(question):
    try: return input(question).strip().strip('"').strip()
    except EOFError: return ''


def choose_program(given):
    if given:
        if not is_program(given): stop('not_program', given)
        return os.path.abspath(given)
    d = find_program()
    if d:
        print(T['found'] % d); other = ask(T['use'])
        if not other: return d
    else:
        other = ask(T['ask'])
        if not other: stop('none')
    if not is_program(other): stop('not_program', other)
    return os.path.abspath(other)


def portable(program): return os.path.isfile(os.path.join(program, 'portable.txt'))


def mods_folder(program):
    if os.environ.get('DES_MODS_DIR'): return os.environ['DES_MODS_DIR']
    data = os.environ.get('DES_DATA_DIR')
    if not data and portable(program): data = os.path.join(program, 'data')
    if not data:
        old = os.path.join(env_folder('APPDATA', 'AppData', 'Roaming'), 'DemonsSoulsRecomp', 'DemonsSouls')
        data = old if os.path.isdir(old) and os.listdir(old) else os.path.join(env_folder('LOCALAPPDATA', 'AppData', 'Local'), 'Soulbrandt')
    return os.path.join(data, 'mods')


def setup_folder(program):
    if os.environ.get('DES_SETUP_DATA'): return os.environ['DES_SETUP_DATA']
    ready = lambda d: os.path.isfile(os.path.join(d, 'setup', 'ready.txt'))
    holds = lambda d: ready(d) or os.path.isfile(os.path.join(d, 'setup', 'journal.json'))
    local = env_folder('LOCALAPPDATA', 'AppData', 'Local'); shared = os.path.join(local, 'DemonsSoulsRecomp')
    if not holds(shared) and not os.path.isfile(os.path.join(shared, 'setup-folder.txt')): shared = os.path.join(local, 'Soulbrandt', 'setup-data')
    usual = shared
    if portable(program):
        usual = os.path.join(program, 'data', 'setup-data')
        if not first_line(os.path.join(usual, 'setup-folder.txt')) and not holds(usual) and holds(shared): usual = shared
    named = first_line(os.path.join(usual, 'setup-folder.txt'))
    if named:
        named = os.path.normpath(os.path.join(usual, named))
        if ready(named) or not ready(usual): return named
    return usual


def find_game(program, given):
    if given: game = given
    else:
        data = setup_folder(program); game = first_line(os.path.join(data, 'setup', 'ready.txt'), 'game=')
        if not game: stop('not_ready')
        game = os.path.normpath(os.path.join(data, game))
    usr = next((u for u in (os.path.join(game, 'PS3_GAME', 'USRDIR'), os.path.join(game, 'USRDIR'), game) if os.path.isdir(os.path.join(u, 'script'))), None)
    if usr is None: stop('no_game', game)
    try: sfo = open(os.path.join(os.path.dirname(usr), 'PARAM.SFO'), 'rb').read()
    except OSError: stop('no_game', game)
    if b'BLUS30443' not in sfo: stop('version', game)
    return usr


def check_version(program):
    v = first_line(os.path.join(program, 'setup', 'release-info.txt'), 'version=') or '?'
    m = re.match(r'(\d+)\.(\d+)', v)
    if not m or (int(m[1]), int(m[2])) < (0, 2): stop('old', v)


def running(program):
    """is this Soulbrandt open? Another one with a data folder of its own does not matter"""
    k = ctypes.WinDLL('kernel32'); ps = ctypes.WinDLL('psapi'); k.OpenProcess.restype = ctypes.c_void_p; ids = (ctypes.c_uint32 * 8192)(); used = ctypes.c_uint32()
    if not ps.EnumProcesses(ids, ctypes.sizeof(ids), ctypes.byref(used)): return False
    for pid in ids[:used.value // 4]:
        h = k.OpenProcess(0x1000, False, pid)
        if not h: continue
        buf = ctypes.create_unicode_buffer(32768); n = ctypes.c_uint32(len(buf)); ok = k.QueryFullProcessImageNameW(ctypes.c_void_p(h), 0, buf, ctypes.byref(n)); k.CloseHandle(ctypes.c_void_p(h))
        if ok and os.path.basename(buf.value).lower() == 'soulbrandt.exe':
            d = os.path.dirname(buf.value)
            if os.path.normcase(os.path.realpath(d)) == os.path.normcase(os.path.realpath(program)) or not portable(d) and not portable(program): return True
    return False


# --- the other mods, only read ------------------------------------------------------------------------------------
def scripts_of(folder):
    """{world: path} of the script files a mod replaces, at most five folders deep"""
    out = {}
    for d, subs, files in os.walk(folder):
        if d[len(folder):].count(os.sep) >= 5: subs[:] = []
        if os.path.basename(d).lower() != 'script': continue
        for f in files:
            m = re.fullmatch(r'(m\d\d)\.luabnd(\.dcx)?(\.sdat)?', f.lower())
            if m: out[m[1]] = os.path.join(d, f)
    return out


def has_free_run(paths):
    for p in paths:
        try:
            if any(b'FreeRun_Start' in d for _, _, d in builder.read_bnd(builder.unpack_dcx(open(p, 'rb').read()))): return True
        except (SystemExit, Exception): pass          # not a file we can read: then it is not ours
    return False


# --- load_order.txt: one line of ours, every other byte stays -------------------------------------------------------
def order_line(line):
    m = re.match(r'\s*(on|off)[ \t]+(.*?)\s*$', line, re.I); return (m[2], m[1].lower() == 'on') if m else None


def read(path):
    try: return open(path, 'rb').read()
    except FileNotFoundError: return None


def write(path, b):
    if b is None:
        if os.path.exists(path): os.remove(path)
        return
    with open(path + '.new', 'wb') as f: f.write(b)
    os.replace(path + '.new', path)


def lines_of(b): return (b or b'').decode('utf-8', 'surrogateescape').splitlines(keepends=True)


def without_us(b, name, note):
    """load_order.txt as it was before us; if somebody changed it since, only our line goes"""
    if b is None: return None
    if note and hashlib.sha256(b).hexdigest() == note.get('order_after'):
        old = note.get('order_before'); return None if old is None else base64.b64decode(old)
    left = [l for l in lines_of(b) if (order_line(l.lstrip('\ufeff')) or ('',))[0] != name]
    if note and note.get('order_before') is None and not ''.join(left).strip(): return None
    return ''.join(left).encode('utf-8', 'surrogateescape')


def with_us(b, name, after):
    """our line above all others, but below every mod in `after`"""
    L = lines_of(b); bom = bool(L) and L[0].startswith('\ufeff')
    if bom: L[0] = L[0][1:]
    nl = '\r\n' if any(l.endswith('\r\n') for l in L) else '\n'
    named = [i for i, l in enumerate(L) if order_line(l)]; low = [i for i in named if order_line(L[i])[0] in after]
    at = low[-1] + 1 if low else named[0] if named else len(L)
    if at and not L[at - 1].endswith('\n'): L[at - 1] += nl
    L.insert(at, 'on ' + name + nl); return (('\ufeff' if bom else '') + ''.join(L)).encode('utf-8', 'surrogateescape')


# --- install and remove --------------------------------------------------------------------------------------------
def installed(mods):
    """(folder's name, its note): found by our note, so a renamed folder and the older name are found too"""
    try: names = sorted(os.listdir(mods), key=lambda n: (n != NAME, n))
    except OSError: return None, None
    for n in names:
        for f in (NOTE, OLD_NOTE):
            try: note = json.loads(read(os.path.join(mods, n, f)) or b'null')
            except (ValueError, OSError): continue
            if isinstance(note, dict) and note.get('mod') in (MOD, OLD_MOD): return n, note
    return None, None


def take_away(folder, note):
    """deletes only the files we wrote; True if the folder is gone"""
    for rel in note.get('files', []) + [NOTE, OLD_NOTE]:
        p = os.path.normpath(os.path.join(folder, rel))
        if p.startswith(os.path.normpath(folder) + os.sep) and os.path.isfile(p): os.remove(p)
    for d, _, _ in os.walk(folder, topdown=False):
        if not os.listdir(d): os.rmdir(d)
    return not os.path.isdir(folder)


def install(program, game):
    check_version(program); mods = mods_folder(program); usr = find_game(program, game)
    if running(program): stop('running')
    old, note = installed(mods); name = NAME if old in (None, OLD_NAME) else old; folder = os.path.join(mods, name); order = os.path.join(mods, ORDER)
    if old != name and os.path.exists(folder): stop('taken', folder)
    now = without_us(read(order), old or name, note); on = {n for n, o in filter(None, map(order_line, (l.lstrip('\ufeff') for l in lines_of(now)))) if o}; share = {}
    for n in sorted(os.listdir(mods)) if os.path.isdir(mods) else []:
        if n in (name, old) or not os.path.isdir(os.path.join(mods, n)): continue
        s = scripts_of(os.path.join(mods, n))
        if n in on and has_free_run(s.values()): stop('north', n)
        if set(s) & set(builder.MAPS): share[n] = sorted(set(s) & set(builder.MAPS))
    print(T['working']); made = not os.path.isdir(mods); work = os.path.join(os.path.dirname(os.path.abspath(mods)), 'stamina-mod.tmp'); log = io.StringIO()
    shutil.rmtree(work, ignore_errors=True)
    try:
        try:
            with contextlib.redirect_stdout(log): built = builder.build(usr, work, name=NAME)
        except SystemExit as e: stop('build', str(e).replace('STOPPED: ', ''))
        files = sorted(os.path.relpath(os.path.join(d, f), built).replace(os.sep, '/') for d, _, F in os.walk(built) for f in F)
        same = all(hashlib.sha256(read(os.path.join(built, *k.split('/'))) or b'').hexdigest() == v for k, v in TESTED.items()); after = with_us(now, name, set(share))
        data = dict(mod=MOD, version=VERSION, files=files, order_before=None if now is None else base64.b64encode(now).decode(), order_after=hashlib.sha256(after).hexdigest(), made_mods=made or bool(note and note.get('made_mods')))
        with open(os.path.join(built, NOTE), 'w', encoding='utf-8') as f: json.dump(data, f, indent=1)
        os.makedirs(mods, exist_ok=True)
        if old:
            aside = os.path.join(work, 'old'); os.rename(os.path.join(mods, old), aside)
            try: os.rename(built, folder)
            except OSError: os.rename(aside, os.path.join(mods, old)); raise
            for d, _, F in os.walk(aside):           # what the player put in our folder stays there
                for f in F:
                    rel = os.path.relpath(os.path.join(d, f), aside)
                    if rel.replace(os.sep, '/') not in note.get('files', []) + [NOTE, OLD_NOTE]: q = os.path.join(folder, rel); os.makedirs(os.path.dirname(q), exist_ok=True); os.replace(os.path.join(d, f), q)
        else: os.rename(built, folder)
        write(order, after)
    finally: shutil.rmtree(work, ignore_errors=True)
    print(T['same' if same else 'differs'])
    for n, s in share.items():
        if n in on: print(T['shared'] % (n, ', '.join(T['worlds'][m] for m in s)))
    if os.path.isfile(os.path.join(mods, 'soulbrandt.me3')): print(T['profile'] % name)
    if old and old != name: print(T['renamed'] % old)
    print('\n' + T['done'] + '\n  ' + folder)


def remove(program):
    mods = mods_folder(program); name, note = installed(mods)
    if not name: print(T['absent']); return
    if running(program): stop('running')
    folder = os.path.join(mods, name); order = os.path.join(mods, ORDER); write(order, without_us(read(order), name, note))
    if not take_away(folder, note): print(T['left'] % folder)
    if note.get('made_mods') and not os.listdir(mods): os.rmdir(mods)
    print('\n' + T['removed'])


def main():
    global T
    a = argparse.ArgumentParser(); a.add_argument('do', choices=('install', 'remove')); a.add_argument('--soulbrandt'); a.add_argument('--game'); a.add_argument('--lang', choices=('en', 'pt')); a = a.parse_args()
    lang = a.lang or ('pt' if ctypes.WinDLL('kernel32').GetUserDefaultUILanguage() & 0x3FF == 0x16 else 'en'); T = TEXT[lang]
    print(('Stamina Ilimitada Fora de Combate ' if lang == 'pt' else NAME + ' ') + VERSION + '\n')
    try:
        program = choose_program(a.soulbrandt); install(program, a.game) if a.do == 'install' else remove(program); return 0
    except Stop as e: print('\n%s\n\n%s' % (e, T['stopped'])); return 1
    except OSError as e: print('\n' + T['denied'] % (e.filename or e)); return 1


if __name__ == '__main__': sys.exit(main())
