#!/usr/bin/env python3
"""Unlimited Stamina Out of Combat, Demon's Souls (BLUS30443). Builds the mod from YOUR OWN copy of the game; this package holds no game data.
  python build_mod.py <the game's USRDIR folder> <output folder> [--over <folder of another mod>] [--name <name>]
Without --over: unlimited_stamina, the scripts of worlds 1 to 6 and 8 and the param table.
With --over: only the script files that mod also changes, built on top of its version. Put the result above both mods.
Needs Python 3.8 or newer, nothing else. The game's folder and the other mod are only read."""
import argparse, os, re, shutil, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
EFFECT, EVENT, PATTERN = 7950, 4072, 6200          # our row, our event number, the row ours starts from
MARKS = '/dev_hdd1/cache/free_run.dat'             # the game's own cache folder, found by the game itself wherever it is installed
MAPS = ('m01', 'm02', 'm03', 'm04', 'm05', 'm06', 'm08')
PARAM = 'param/gameparam/gameparamna.parambnd'
SIGN = 'made by build_mod.py'
def u32(b, o): return struct.unpack_from('>I', b, o)[0]
def stop(why): sys.exit('STOPPED: ' + why)

# --- containers ---------------------------------------------------------------------------------------------------
def unpack_dcx(b):
    if b[:4] != b'DCX\0': return b
    s = b.index(b'DCS\0'); full = u32(b, s + 4); kind = b[b.index(b'DCP\0', s) + 4:][:4]
    d = b.index(b'DCA\0', s); start = d + u32(b, d + 4)
    if kind == b'DFLT': out = zlib.decompress(b[start:])
    elif kind == b'EDGE':
        t = b.index(b'EgdT', d); out = b''
        for k in range(u32(b, t + 0x1c)):
            _, off, size, packed = struct.unpack_from('>4I', b, t + 0x24 + 16 * k); part = b[start + off:start + off + size]
            out += zlib.decompress(part, -15) if packed else part
        out = out[:full]
    else: stop('unknown packing %r' % kind)
    if len(out) != full: stop('a file did not unpack to its full size')
    return out
def pack_dcx(d):
    parts = [d[i:i + 0x10000] for i in range(0, len(d), 0x10000)]; table = b''; body = bytearray()
    for x in parts:
        c = zlib.compressobj(9, zlib.DEFLATED, -15); z = c.compress(x) + c.flush(); f = 1
        if len(z) >= len(x): z, f = x, 0
        table += struct.pack('>4I', 0, len(body), len(z), f); body += z; body += b'\0' * (-len(body) % 16)
    e = 0x24 + 16 * len(parts); h = b'DCX\0' + struct.pack('>5I', 0x10000, 0x18, 0x24, 0x24, 0x24 + 8 + e) + b'DCS\0' + struct.pack('>2I', len(d), len(body))
    h += b'DCP\0EDGE' + struct.pack('>6I', 0x20, 0x09000000, 0x10000, 0, 0, 0x00100100) + b'DCA\0' + struct.pack('>I', 8 + e)
    h += b'EgdT' + struct.pack('>8I', 0x10100, 0x24, 0x10, 0x10000, len(parts[-1]), e, len(parts), 0x100000) + table
    out = h + bytes(body); assert unpack_dcx(out) == d; return out
def read_bnd(b):
    if b[:4] != b'BND3' or b[0xc] != 0x2e: stop('not the kind of archive expected')
    out = []
    for k in range(u32(b, 0x10)):
        flag, size, at, num, name, _ = struct.unpack_from('>6I', b, 0x20 + 24 * k); out.append((num, b[name:b.index(b'\0', name)], b[at:at + size]))
    return out
def write_bnd(files, old):
    head = bytearray(old[:0x20]); flag = u32(old, 0x20); names = b''; where = []
    for num, name, d in files: where.append(0x20 + 24 * len(files) + len(names)); names += name + b'\0'
    end = 0x20 + 24 * len(files) + len(names); body = bytearray(-end % 16); table = b''
    for (num, name, d), w in zip(files, where):
        body += b'\0' * (-(end + len(body)) % 16); table += struct.pack('>6I', flag, len(d), end + len(body), num, w, len(d)); body += d
    struct.pack_into('>2I', head, 0x10, len(files), end); return bytes(head) + table + names + bytes(body)
def base(name): return name.split(b'\\')[-1].decode('ascii', 'replace').lower()

# --- the two changes ----------------------------------------------------------------------------------------------
def ours(name):
    t = open(os.path.join(HERE, name), encoding='ascii').read().replace('\r\n', '\n')
    for a, v in (('@PATH@', MARKS), ('@EVENT@', str(EVENT)), ('@EFFECT@', str(EFFECT))): t = t.replace(a, v)
    if '@' in t: stop('unknown mark in ' + name)
    return t.replace('\n', '\r\n').encode('ascii')
def patch_scripts(b, what='scripts'):
    out = []; seen = set(); bars = 0
    for num, name, d in read_bnd(b):
        k = base(name)
        if b'FreeRun' in d: stop('%s: %s already holds this mod' % (what, k))
        if re.search(rb'\b%d\b' % EVENT, d) and k.endswith('.lua') and re.search(rb'(?:OnKeyTime2|LuaCall\w*|OnRegistFunc|SetEventFlag|IsCompleteEvent)\s*\(\s*%d\b' % EVENT, d): stop('%s: event number %d is taken in %s' % (what, EVENT, k))
        if k == 'top_goal.lua':        # the root goal every character has: its update is off in the game; on, once a second
            d, n = re.subn(rb'REGISTER_GOAL_NO_UPDATE\( *GOAL_COMMON_TopGoal, *1 *\);', b'REGISTER_GOAL_UPDATE_TIME( GOAL_COMMON_TopGoal, 1, 1 );', d)
            if n != 1: stop('%s: the root goal looks different' % what)
            d += ours('stamina_ai.lua'); seen.add(k)
        elif k.endswith('.lua') and not k.startswith('top_goal'):
            # our notice stands in front of the game's own call, which stays as it is: seamless co-op edits these calls
            d, n = re.subn(rb'proxy:SetBossGauge\(', b'FreeRun_Boss(true); proxy:SetBossGauge(', d); bars += n
            d = re.sub(rb'proxy:ClearBossGauge\( *\)', b'FreeRun_Boss(false); proxy:ClearBossGauge()', d)
            if k == 'global_event.lua': d = d.rstrip(b'\0') + ours('stamina_event.lua'); seen.add(k)
        out.append((num, name, d))
    if len(seen) != 2: stop('%s: a script this mod needs is missing, found only %s' % (what, sorted(seen)))
    return write_bnd(out, b), bars
def add_row(t):
    """the effect table with one more row: a copy of row 6200 that costs one point of maximum stamina for one frame"""
    n = struct.unpack_from('>H', t, 10)[0]; first = struct.unpack_from('>H', t, 4)[0]; rows = [struct.unpack_from('>iII', t, 0x30 + 12 * k) for k in range(n)]
    size = rows[1][1] - rows[0][1]; names = first + size * n; gap = t[0x30 + 12 * n:first]; up = lambda v: (v + 15) // 16 * 16
    if size != 384 or len(gap) != 32 or any(gap) or u32(t, 0) != up(names) or any(r[1] != first + size * k for k, r in enumerate(rows)): stop('the effect table has another layout')
    if any(r[0] == EFFECT for r in rows): stop('effect row %d is taken' % EFFECT)
    R = [(i, t[o:o + size], no - names) for i, o, no in rows]; pool = t[names:]; new = bytearray(next(d for i, d, o in R if i == PATTERN))
    if struct.unpack_from('>f', new, 24)[0] != -1 or struct.unpack_from('>f', new, 40)[0] != 1: stop('row %d is not as expected' % PATTERN)
    struct.pack_into('>f', new, 24, 0.0); struct.pack_into('>f', new, 40, .9999); struct.pack_into('>i', new, 172, 0)     # how long, share of the maximum, recovery
    at = max(k for k, r in enumerate(R) if r[0] < EFFECT) + 1; R.insert(at, (EFFECT, bytes(new), len(pool))); pool += b'free run\0'
    m = len(R); ds = 0x30 + 12 * m + 32; end = ds + size * m; h = bytearray(t[:0x30]); struct.pack_into('>I', h, 0, up(end)); struct.pack_into('>H', h, 4, ds); struct.pack_into('>H', h, 10, m)
    return bytes(h) + b''.join(struct.pack('>iII', i, ds + size * k, end + o) for k, (i, d, o) in enumerate(R)) + gap + b''.join(d for i, d, o in R) + pool
def patch_params(b):
    F = read_bnd(b)
    if sum(base(n) == 'speffectparam.param' for _, n, _ in F) != 1: stop('no effect table in the param file')
    return write_bnd([(i, n, add_row(d) if base(n) == 'speffectparam.param' else d) for i, n, d in F], b)

# --- in and out ---------------------------------------------------------------------------------------------------
def find(folder, rel):
    locked = False
    for end in ('', '.dcx', '.dcx.sdat', '.dcx.sdat.unedat'):
        p = os.path.join(folder, *(rel + end).split('/'))
        if os.path.isfile(p):
            b = open(p, 'rb').read()
            if b[:4] in (b'DCX\0', b'BND3'): return unpack_dcx(b)
            locked = True
    if locked: stop(rel + ' is only there in the console\'s protected form (.sdat). Use a folder that holds the plain copy as well.')
    return None
def usrdir(p):
    for q in (p, os.path.join(p, 'USRDIR'), os.path.join(p, 'PS3_GAME', 'USRDIR')):
        if os.path.isdir(os.path.join(q, 'script')): return q
    stop('no "script" folder in ' + p)
def build(game, out, over=None, name=None):
    if over is None:
        src = usrdir(game); maps = MAPS; name = name or 'unlimited_stamina'
    else:
        src = usrdir(over); maps = [m for m in MAPS + ('m07',) if find(src, 'script/%s.luabnd' % m) is not None]; name = name or 'unlimited_stamina_over'
        if not maps: stop('that mod changes no script file: unlimited_stamina alone is enough')
    dst = os.path.join(out, name); note = os.path.join(dst, 'README.txt')
    for a in (game, over):
        if a and (os.path.realpath(dst) + os.sep).lower().startswith((os.path.realpath(a) + os.sep).lower()): stop('the output must not be inside the game or the other mod')
    if os.path.isdir(dst) and not (os.path.isfile(note) and SIGN in open(note).read()): stop(dst + ' exists and was not made by this builder')
    files = {}
    for m in maps:
        b = find(src, 'script/%s.luabnd' % m)
        if b is None: stop('script/%s.luabnd is missing' % m)
        x, bars = patch_scripts(b, m); files['script/%s.luabnd.dcx.sdat' % m] = pack_dcx(x); print(m, 'done,', bars, 'boss fights marked')
    if over is None:
        b = find(src, PARAM)
        if b is None: stop(PARAM + ' is missing')
        files[PARAM + '.dcx'] = pack_dcx(patch_params(b)); print('param table done')
    if os.path.isdir(dst): shutil.rmtree(dst)
    for rel, b in files.items():
        p = os.path.join(dst, 'PS3_GAME', 'USRDIR', *rel.split('/')); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'wb') as f: f.write(b)
    with open(note, 'w') as f: f.write('%s: built on this PC from the owner\'s own game files. It holds parts of the game: do not share this folder, share the builder.\nChanges how the game plays: running costs no stamina while nobody fights the player.\n(%s)\n' % (name, SIGN))
    print('READY', dst); return dst
if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('game'); a.add_argument('out'); a.add_argument('--over'); a.add_argument('--name'); a = a.parse_args()
    build(a.game, a.out, a.over, a.name)
