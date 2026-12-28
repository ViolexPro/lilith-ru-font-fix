from pathlib import Path
import io, re, struct, sys
from fontTools.ttLib import TTFont
ru = sorted(set(range(1040, 1104)) | {1025, 1105})

def fonts(b):
    for m in re.finditer(b'(?:\\x00\\x01\\x00\\x00|OTTO)\\x00[\\x05-\\x40][\\x00-\\x04].\\x00[\\x02-\\x06]..[A-Za-z0-9/ ]{4}', b, re.S):
        i = m.start()
        l = int.from_bytes(b[i - 4:i], 'little')
        if 5000 < l <= len(b) - i:
            t = TTFont(io.BytesIO(b[i:i + l]))
            yield (i, l, t)

def objects(b):
    base = struct.unpack_from('>Q', b, 32)[0]
    j = b.index(b'\x00', 48) + 5
    assert b[j] == 0
    j += 1

    def num():
        nonlocal j
        v = struct.unpack_from('<i', b, j)[0]
        j += 4
        return v
    types = []
    for _ in range(num()):
        k = num()
        types.append(k)
        j += 19 + 16 * (k == 114)
    objs = {}
    for _ in range(num()):
        j = j + 3 & ~3
        (id, o, l, k) = struct.unpack_from('<qQIi', b, j)
        objs[id] = (base + o, l, types[k], j)
        j += 24
    return objs

def draw(t, register):
    patterns = {'Б': '7e6060607c666666667c', 'Г': '7f636060606060606060', 'Д': '1e363636363636667f63', 'Ж': '63636b3e1c1c3e6b6363', 'З': '3e6363030e036363633e', 'И': '636367676f7b73736363', 'Й': '361c0063676f7b736363', 'Л': '1f333333333333337363', 'П': '7f636363636363636363', 'У': '636363633f030363663c', 'Ф': '1c3e6b6b6b6b3e1c1c1c', 'Ц': '66666666666666667f03', 'Ч': '63636363633f03030303', 'Ш': '63636b6b6b6b6b6b6b7f', 'Щ': '6a6a6a6a6a6a6a6a7f03', 'Ъ': '703030303c363636363c', 'Ы': '63636363736b6b6b6b73', 'Ь': '606060607c666666667c', 'Э': '3e6363031f036363633e', 'Ю': '6e5b5b5b7b5b5b5b5b6e', 'Я': '3f6363633f1b33636363', 'Ё': '66007f63607c6060637f', 'б': '0e3860607c666666663c', 'в': '7c66667c66667c', 'г': '7e666060606060', 'д': '1e363636667f63', 'ж': '636b3e1c3e6b63', 'з': '3e63031e03633e', 'и': '63676f7b736363', 'й': '361c0063676f7b736363', 'к': '666c7870786c66', 'л': '1f333333337363', 'м': '63777f6b636363', 'н': '6363637f636363', 'п': '7f636363636363', 'т': '7e5a1818181818', 'ф': '18183c7e5a5a5a7e3c1818', 'ц': '66666666667f03', 'ч': '6363633f030303', 'ш': '6b6b6b6b6b6b7f', 'щ': '6a6a6a6a6a7f03', 'ъ': '70303c3636363c', 'ы': '6363736b6b6b73', 'ь': '60607c6666667c', 'э': '3e63031f03633e', 'ю': '6e5b5b7b5b5b6e', 'я': '3f63633f1b3363', 'ё': '6600003e63637f60633e'}
    latin = dict(zip('АВЕКМНОРСТХаеорсух', 'ABEKMHOPCTXaeopcyx'))
    for x in ru:
        ch = chr(x)
        if ch in latin:
            k = t.getBestCmap()[ord(latin[ch])]
            for tab in t['cmap'].tables:
                if tab.isUnicode():
                    tab.cmap[x] = k
            continue
        p = TTGlyphPen(None)
        rows = bytes.fromhex(patterns[ch])
        for (j, row) in enumerate(rows):
            a = 0
            while a < 7:
                if not row & 64 >> a:
                    a += 1
                    continue
                start = a
                while a < 7 and row & 64 >> a:
                    a += 1
                y = (len(rows) - 1 - j - (2 if ch == 'ф' else int(ch in 'дцщДЦЩ'))) * 256
                p.moveTo((start * 256, y))
                p.lineTo((start * 256, y + 256))
                p.lineTo((a * 256, y + 256))
                p.lineTo((a * 256, y))
                p.closePath()
        register(t, x, p.glyph(), 2304)
    keep = {k for (u, k) in t.getBestCmap().items() if u < 128 or u in ru}
    for name in set(t.getGlyphOrder()) - keep:
        t['glyf'][name].removeHinting()
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
ORIGINAL = {'resources.assets': '0e74e77e00a8710e251a965474e23c89f3085c17bb01e00e5f739388081241d3', 'level0': '71624b49379659a002dd6126589c1702fe12e1df120625ee2b57e6ee6b390377', 'sharedassets0.assets': '3fa61561f8a8f9584b43c9b6b918ed498cb81406e3a2f0dffaf1a52a60f2c98f'}

def build(source, out):
    data = bytearray((source / 'resources.assets').read_bytes())
    i = 20394452
    n = 5060016
    assert int.from_bytes(data[i - 4:i], 'little') == n
    t = TTFont(io.BytesIO(data[i:i + n]))
    f = TTFont(str(Path(os.environ['WINDIR']) / 'Fonts' / 'segoepr.ttf'))
    gs = f.getGlyphSet()
    scale = 1000 / f['head'].unitsPerEm
    old = set(t.getBestCmap())
    ru = set(range(1040, 1104)) | {1025, 1105}
    for u in sorted(ru):
        name = 'uni%04X' % u
        src = f.getBestCmap()[u]
        rec = DecomposingRecordingPen(gs)
        gs[src].draw(rec)
        pen = TTGlyphPen(None)
        rec.replay(TransformPen(pen, (scale, 0, 0, scale, 0, 0)))
        g = pen.glyph()
        g.recalcBounds(t['glyf'])
        advance = round(f['hmtx'][src][0] * scale)
        t['glyf'][name] = g
        t['hmtx'][name] = (max(advance - 25, g.xMax + 10), g.xMin)
        for tab in t['cmap'].tables:
            if tab.isUnicode():
                tab.cmap[u] = name
    t['post'].formatType = 3.0
    t['hmtx'][t.getBestCmap()[32]] = (345, 0)
    buf = io.BytesIO()
    t.recalcTimestamp = False
    t.save(buf)
    assert buf.tell() <= n
    data[i:i + n] = buf.getvalue().ljust(n, b'\x00')
    z = TTFont(io.BytesIO(data[i:i + n]), checkChecksums=2)
    assert old | ru == set(z.getBestCmap())
    for x in ru:
        assert z['glyf'][z.getBestCmap()[x]].numberOfContours > 0
    note_font = buf.getvalue()

    def register(t, u, g, advance):
        name = 'ru%04X' % u
        g.recalcBounds(t['glyf'])
        t['glyf'][name] = g
        t['hmtx'][name] = (advance, g.xMin)
        for tab in t['cmap'].tables:
            if tab.isUnicode():
                tab.cmap[u] = name

    def handwriting(t):
        src = TTFont(io.BytesIO(note_font))
        gs = src.getGlyphSet()
        for x in ru:
            k = src.getBestCmap()[x]
            rec = DecomposingRecordingPen(gs)
            gs[k].draw(rec)
            pen = TTGlyphPen(None)
            rec.replay(pen)
            register(t, x, pen.glyph(), src['hmtx'][k][0])

    def title(t):
        for x in ru:
            k = t.getBestCmap()[x]
            g = t['glyf'][k]
            assert not g.isComposite()
            pad = 46 if x <= 1071 else 40
            g.coordinates.translate((pad - g.xMin, 0))
            g.recalcBounds(t['glyf'])
            t['hmtx'][k] = (g.xMax + pad, pad)

    def dos(t):
        draw(t, register)
    cache = {}
    for file in ['resources.assets', 'sharedassets0.assets']:
        b = data if file == 'resources.assets' else bytearray((source / file).read_bytes())
        for (i, n, t) in fonts(b):
            fn = {1707556: handwriting, 103305672: handwriting, 5793544: title, 20313112: dos}.get(i)
            if not fn:
                continue
            if fn not in cache:
                before = set(t.getBestCmap())
                fn(t)
                t['post'].formatType = 3
                buf = io.BytesIO()
                t.recalcTimestamp = False
                t.save(buf)
                raw = buf.getvalue()
                print(fn.__name__, len(raw), n)
                assert len(raw) <= n
                z = TTFont(io.BytesIO(raw), checkChecksums=2)
                assert set(z.getBestCmap()) == before | set(ru)
                for x in ru:
                    assert z['glyf'][z.getBestCmap()[x]].numberOfContours
                cache[fn] = raw.ljust(n, b'\x00')
            b[i:i + n] = cache[fn]
        (out / file).write_bytes(b)
    for (name, rid, tid) in [('level0', 1819, 2175), ('resources.assets', 6857, 8159)]:
        b = bytearray(((source if name == 'level0' else out) / name).read_bytes())
        objs = objects(b)
        r = objs[rid][0] + 68
        t = objs[tid][0]
        assert struct.unpack_from('<10f', b, r) == (0.5, 0.5, 0.5, 0.5, -167, 0, 110, 30, 0.5, 0.5)
        assert struct.unpack_from('<2f', b, t + 296) == (14, 14)
        assert struct.unpack_from('<ii', b, t + 324) == (2, 512)
        assert struct.unpack_from('<f', b, t + 344) == (-50,)
        struct.pack_into('<3f', b, r + 16, -89, 2.2, 250)
        struct.pack_into('<i', b, t + 324, 1)
        struct.pack_into('<f', b, t + 344, 0)
        (out / name).write_bytes(b)
        assert objects(b) == objs
import os, argparse, hashlib, shutil, tempfile, json, subprocess

def hashes(folder):
    return {name: hashlib.sha256((folder / name).read_bytes()).hexdigest() for name in ORIGINAL}

def main():
    parser = argparse.ArgumentParser(description='Lilith RU font fix')
    parser.add_argument('game', type=Path)
    parser.add_argument('--restore', action='store_true')
    args = parser.parse_args()
    apply(args.game, args.restore)


def check_closed():
    exe = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    result = subprocess.run([str(exe), "-NoProfile", "-NonInteractive", "-Command",
        "if (Get-Process Lilith -ErrorAction SilentlyContinue) { exit 1 } else { exit 0 }"],
        creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode:
        sys.exit("Закройте Lilith и повторите попытку.")


def apply(game, restore=False):
    root = game.resolve()
    data = root / 'Lilith_Data'
    backup = root / 'Lilith-RU-backup'
    manifest = backup / 'installed.json'
    if not __debug__:
        sys.exit('Run without -O')
    check_closed()
    if not restore and not (Path(os.environ["WINDIR"]) / "Fonts/segoepr.ttf").is_file():
        sys.exit("В Windows нет шрифта Segoe Print. Восстановите стандартные шрифты Windows.")
    if restore and not manifest.is_file():
        sys.exit("В этой папке нет резервной копии установщика.")
    current = hashes(data)
    if restore:
        if hashes(backup) != ORIGINAL or current != json.loads(manifest.read_text()):
            sys.exit('Файлы изменились. Откат отменён.')
    elif current != ORIGINAL:
        sys.exit('Другая версия игры или уже установлен патч. Изменений нет.')
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        work = Path(tmp)
        stage = work / 'stage'
        stage.mkdir()
        if restore:
            for n in ORIGINAL:
                shutil.copy2(backup / n, stage / n)
        else:
            build(data, stage)
            if not backup.exists():
                saved = work / 'original'
                saved.mkdir()
                for n in ORIGINAL:
                    shutil.copy2(data / n, saved / n)
                if hashes(saved) != ORIGINAL:
                    sys.exit('Ошибка резервного копирования')
                saved.rename(backup)
            if hashes(backup) != ORIGINAL:
                sys.exit('Проверьте резервную копию')
            manifest.write_text(json.dumps(hashes(stage), indent=2))
        expected = hashes(stage)
        if hashes(data) != current:
            sys.exit('Файлы изменились во время сборки')
        check_closed()
        changed = []
        try:
            for n in ORIGINAL:
                shutil.copy2(data / n, work / n)
                os.replace(stage / n, data / n)
                changed.append(n)
            if hashes(data) != expected:
                raise RuntimeError('Ошибка проверки')
        except BaseException:
            for n in changed:
                os.replace(work / n, data / n)
            raise
    print('Оригиналы восстановлены' if restore else 'Патч установлен')
if __name__ == '__main__':
    main()
