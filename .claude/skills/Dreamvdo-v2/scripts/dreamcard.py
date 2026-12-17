"""Dream card — คัมภีร์ S06 (ระวัง ๔ เรื่อง · โชคลาภ ๔ เรื่อง) และการ์ดเลข S07 ของซีรีส์ "ฝันนี้มีเลข"
ข้อความและเลขอ่านจากไฟล์บท สคริปต์_*.md ของตอน · วางตัวอักษรด้วย AppKit (typeset.js) ไม่ใช้ AI วาดตัวอักษร จึงไม่เพี้ยน
ตำแหน่งคงที่ทุกตอน · ไม่เสียเงิน

usage: python3 dreamcard.py <โฟลเดอร์ตอน> [check|banner|card|all|layers]
  layers — Edit/overlay/dc_*.png เต็มเฟรม 720×1280 แยกชั้นให้ edit.py ของ Dreamvdo (ข้อขึ้นทีละข้อตามเสียง)
  check  — แสดงข้อมูลที่อ่านได้จากบท (ไม่สร้างภาพ)
  banner — Image/S06_A_คัมภีร์.png S06_B_คัมภีร์.png (โปร่งใส) + ประกอบบนฉากหลัง BG ถ้ามี → S06_A/S06_B take ถัดไป
  card   — Image/S07_T<ถัดไป>.png (RGBA)
"""
import glob, json, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))      # โปรเจกต์ที่ติดตั้งสกิล (VDE หรือ Dream Content)
VDE = os.environ.get('VDE_ROOT') or next((p for p in [ROOT, os.path.expanduser('~/Desktop/ที่เก็บ/VisualDramaEngine_Codex')]
                                          if os.path.isdir(os.path.join(p, 'Ads', 'ฝันนี้มีเลข'))), ROOT)
SERIES = os.path.join(VDE, 'Ads', 'ฝันนี้มีเลข')                       # เครื่องมือวางตัวอักษร + กระดาษต้นแบบ (อ่านอย่างเดียว)
TK = os.path.join(SERIES, 'ตกหน้าผา')                     # typeset.js ink.py blank_assets cards_bg + การ์ดต้นแบบ
sys.path.insert(0, TK)
import blank_assets as ba   # noqa: E402
import cards_bg as cb       # noqa: E402

FONT = 'Thonburi-Bold'                                  # ผู้ใช้สั่ง 15 ธ.ค. ("ใช้ฟอนต์แบบนี้เลย")
TITLE_FONT = 'Taviraj-Medium'
INK, RED = '#24160B', '#A3242B'
GOLD_BROWN = '#7C4F08'   # หัว "โชคลาภ ๔ เรื่อง" สีน้ำตาลทองตามภาพตัวอย่างของผู้ใช้ (ผู้ใช้สั่ง 16 ธ.ค.)
BANNER = os.path.join(SERIES, 'ฟันหลุด', 'Assets', 'SCROLL_กว้าง_ไดคัท.png')
CARD_SRC = os.path.join(TK, 'Image', 'S07_T04.png')
BLANK = os.path.join(TK, 'Image', 'SCROLL_เปล่า.png')
THAI = str.maketrans('๐๑๒๓๔๕๖๗๘๙', '0123456789')


def sh(*a):
    return subprocess.run(list(a), check=True, capture_output=True, text=True).stdout


def width(font, size, texts):
    return [float(x) for x in sh('osascript', '-l', 'JavaScript', os.path.join(HERE, 'measure.js'), font, str(size), *texts).split()]


def fit(font, size, texts, maxw):
    """ขนาดใหญ่สุด ≤ size ที่ทุกบรรทัดกว้างไม่เกิน maxw (ทุกบรรทัดของชุดใช้ขนาดเดียวกัน)"""
    w = max(width(font, size, texts))
    if w > maxw:                                        # ความกว้างแปรตามขนาดเกือบตรง: กระโดดไปใกล้คำตอบก่อน แล้วไล่ลงทีละ 1
        size = max(20, int(size * maxw / w))
        while size > 20 and max(width(font, size, texts)) > maxw:
            size -= 1
    return size


def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def find_script(ep):
    """บทอยู่ในโฟลเดอร์ตอน (VDE) หรือ <Dream Content>/Script/สคริปต์_<ชื่อฝัน>.md (โฟลเดอร์ตอน = <วดป>_<ชื่อฝัน>)"""
    f = glob.glob(os.path.join(ep, 'สคริปต์_*.md'))
    name = re.sub(r'^\d{6}_', '', os.path.basename(os.path.normpath(ep)))
    f += glob.glob(os.path.join(os.path.dirname(os.path.normpath(ep)), 'Script', f'สคริปต์_{name}.md'))
    return f


def read_script(ep):
    f = find_script(ep)
    if not f:
        sys.exit(f'! ไม่พบไฟล์บท สคริปต์_*.md ใน {ep} หรือ Script/ ข้างๆ')
    txt = open(f[0], encoding='utf-8').read()
    d = {'file': os.path.relpath(f[0], SERIES), 'sets': []}
    sec = re.search(r'### ข้อความบนคัมภีร์ S06\n(.*?)(?=\n#)', txt, re.S)
    if not sec:
        sys.exit('! บทไม่มีหัวข้อ "### ข้อความบนคัมภีร์ S06"')
    cur = None
    for ln in sec.group(1).splitlines():
        if not ln.startswith('|') or set(ln) <= set('|- '):
            continue
        c = cells(ln)
        if c[0] == 'หัวคัมภีร์':
            d['head'] = c[1]
        elif c[0] and c[0] != 'ชุด':
            cur = {'name': c[0], 'items': [c[1]]}; d['sets'].append(cur)
        elif not c[0] and cur:
            cur['items'].append(c[1])
    card = re.search(r'### การ์ดเลข S07\n(.*?)(?=\n#|\Z)', txt, re.S)
    if card:
        rows = [cells(l) for l in card.group(1).splitlines() if l.startswith('|') and not set(l) <= set('|- ')]
        rows = [r for r in rows if r[0] not in ('แถว', '')]
        if not rows or rows[0][0] != 'หัวการ์ด':
            sys.exit('! ตาราง "### การ์ดเลข S07" ต้องขึ้นต้นด้วยแถว หัวการ์ด')
        d['title'] = [t.strip() for t in rows[0][1].split('/')]
        rows = [(r[0], r[1]) for r in rows[1:]]
    else:   # บทแบบ Dream Content: แถว S07 ในตารางช็อต คอลัมน์ "ข้อความบนจอ" = ฝันเห็น / คนเสียชีวิต / สองตัว 58 · 43 · 76 / สามตัว 404 · 004 · 409
        s07 = [cells(l) for l in txt.splitlines() if re.match(r'\|\s*S07\s*\|', l)]
        parts = [p.strip() for p in s07[0][-1].split('/')] if s07 else []
        lab = [p for p in parts if re.match(r'^[^\d๐-๙]+\s+[\d๐-๙]', p)]
        if not s07 or len(parts) - len(lab) != 2:
            sys.exit('! บทไม่มีหัวข้อ "### การ์ดเลข S07" และแถว S07 ในตารางช็อตไม่อยู่ในรูป "ฝันว่า / <ฝัน> / สองตัว 12 · 34 · 56 / สามตัว ..."')
        d['title'] = [p for p in parts if p not in lab]
        # เก็บเฉพาะเลข: ช่องนี้อาจมีข้อความบนจออื่นต่อท้าย เช่น "· เพื่อความบันเทิง"
        rows = [(m.group(1), ' · '.join(re.findall(r'[\d๐-๙]+', m.group(2)))) for m in (re.match(r'^(\S+)\s+(.*)$', p) for p in lab)]
        d['card_from'] = 'แถว S07 ในตารางช็อต'
    d['rows'] = [(lab, [n.strip().translate(THAI) for n in re.split(r'[·,\s]+', nums) if n.strip()]) for lab, nums in rows]
    # ตรวจ
    err = []
    if len(d['sets']) != 2: err.append(f'คัมภีร์ต้องมี 2 ชุด (ระวัง/โชคลาภ) พบ {len(d["sets"])}')
    for s in d['sets']:
        if len(s['items']) != 4: err.append(f'{s["name"]} ต้องมี 4 ข้อ พบ {len(s["items"])}')
        for i, it in enumerate(s['items'][:4]):
            if not it.startswith('๑๒๓๔'[i] + '.'): err.append(f'{s["name"]} ข้อ {i + 1} ต้องขึ้นต้น "{"๑๒๓๔"[i]}." : {it}')
    if len(d['title']) != 2: err.append('หัวการ์ดต้องเป็น 2 บรรทัด คั่นด้วย / เช่น ฝันว่า / ฟันหลุด')
    if not 1 <= len(d['rows']) <= 2: err.append('การ์ดต้องมีเลข 1–2 แถว')
    for lab, nums in d['rows']:
        if not nums or not all(n.isdigit() for n in nums): err.append(f'แถว {lab} มีค่าที่ไม่ใช่ตัวเลข: {nums}')
    if err:
        sys.exit('! ข้อมูลในบทไม่ครบ:\n  - ' + '\n  - '.join(err))
    return d


def next_take(img, sid):
    n = [int(m.group(1)) for f in glob.glob(os.path.join(img, f'{sid}_T*.png')) if (m := re.search(r'_T(\d+)\.png$', f))]
    return os.path.join(img, f'{sid}_T{(max(n) if n else 0) + 1:02d}.png')


def typeset(spec, tmp, name):
    p = os.path.join(tmp, name + '.json'); json.dump(spec, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    out = os.path.join(tmp, name + '.png')
    sh('osascript', '-l', 'JavaScript', os.path.join(TK, 'typeset.js'), p, out)
    return out


# ---------- S06 คัมภีร์กว้าง ----------
# ตำแหน่งบนกระดาษ 1462×775: กึ่งกลาง x 731 · กลางบล็อก y 395 · หัวข้อกลาง · ข้อ ๑–๔ ชิดซ้ายแนวเดียวกัน (บล็อกอยู่กลางคัมภีร์)
B_CX, B_CY, B_MAXW, B_HEAD, B_ITEM = 731, 395, 1040, 78, 58

def banner(ep, d):
    img = os.path.join(ep, 'Image'); os.makedirs(img, exist_ok=True); tmp = tempfile.mkdtemp()
    ban = Image.open(BANNER)
    paper = Image.new('RGBA', ban.size, (245, 238, 221, 255)); paper.alpha_composite(ban)
    pp = os.path.join(tmp, 'paper.png'); paper.convert('RGB').save(pp)
    items_all = [it for s in d['sets'] for it in s['items']]
    isz = fit(FONT, B_ITEM, items_all, B_MAXW)             # ทั้งสองคัมภีร์ใช้ขนาดข้อเดียวกัน
    heads = [s['name'] for s in d['sets']]   # ผู้ใช้สั่ง 16 ธ.ค.: "ระวัง ๔ เรื่อง" เฉยๆ ไม่ใส่ชื่อฝันนำหน้า
    hsz = fit(FONT, B_HEAD, heads, B_MAXW)
    bgs = sorted({re.sub(r'_T\d+\.png$', '', os.path.basename(f)) for f in glob.glob(os.path.join(img, 'BG_*_T*.png'))},
                 key=lambda n: (n != 'BG_ระวัง', n))
    for k, (s, head) in enumerate(zip(d['sets'], heads)):
        w = max(width(FONT, isz, s['items']))
        left = round(B_CX - w / 2)
        lines = [{'text': head, 'size': hsz, 'color': (RED, GOLD_BROWN)[k], 'gap': 18}] + \
                [{'text': it, 'size': isz, 'color': INK, 'gap': 10, 'group': 'i', 'left': left} for it in s['items']]
        lay = typeset({'bg': pp, 'cx': B_CX, 'cy': B_CY, 'maxw': B_MAXW, 'font': FONT, 'layer': True, 'lines': lines}, tmp, f'b{k}')
        ink = os.path.join(tmp, f'ink{k}.png'); sh(sys.executable, os.path.join(TK, 'ink.py'), lay, pp, ink)
        sc = Image.open(ink).convert('RGBA'); sc.putalpha(ban.getchannel('A'))
        sid = 'S06_' + 'AB'[k]
        sc.save(os.path.join(img, f'{sid}_คัมภีร์.png')); print(f'{sid}_คัมภีร์.png  หัว {hsz} · ข้อ {isz} · ชิดซ้าย x {left}')
        if k < len(bgs):
            src = sorted(glob.glob(os.path.join(img, f'{bgs[k]}_T*.png')))[-1]
            f = Image.open(src).convert('RGBA').resize((1080, 1920))
            f.alpha_composite(sc.resize((1040, round(1040 * sc.height / sc.width))), (20, 110))
            out = next_take(img, sid); f.convert('RGB').save(out)
            print(f'  → {os.path.basename(out)} บน {os.path.basename(src)}')
        else:
            print(f'  (ยังไม่มีฉากหลัง BG ชุดที่ {k + 1} ใน Image/ — ได้เฉพาะคัมภีร์โปร่งใส)')


# ---------- S07 การ์ดเลข ----------
# ตำแหน่งบนการ์ดต้นแบบ (ตกหน้าผา S07_T04): หัว 2 บรรทัด กลาง y 600 · ป้าย y 880 / 1284 · เลข y 1068 / 1448 · กึ่งกลาง x 536
C_CX, C_TITLE_Y, C_LABEL_Y, C_NUM_Y, C_NUM_W = 536, 600, (880, 1284), (1068, 1448), 620   # เลขกว้างได้ 620 (ขอบกระดาษใน x ~215–858)

def _card_paper(d, tmp):
    """กระดาษการ์ดต้นแบบที่ลบหัว ป้าย เลขเดิมแล้ว + spec ตัวอักษร (หัว ป้าย เลข)"""
    img = np.asarray(Image.open(CARD_SRC).convert('RGB'), dtype=np.float32)
    lum = img.mean(2); R, G, B = img[..., 0], img[..., 1], img[..., 2]
    zone = np.zeros(lum.shape, bool); zone[455:1515, 215:858] = True
    title = (lum < 50) & zone; title[748:] = False
    lab = np.zeros(lum.shape, bool); lab[840:920, 362:668] = True; lab[1256:1322, 362:668] = True
    title |= (lum < 60) & lab
    rows = np.zeros(lum.shape, bool); rows[985:1145] = True; rows[1375:1515] = True
    red = (((R - G) > 85) | (((R - G) > 28) & ((G - B) < 45))) & zone & rows
    m = np.asarray(Image.fromarray(((title | red) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)), np.float32) / 255 > .5
    tight = np.asarray(Image.fromarray((red * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)), np.float32) / 255 > .5
    m[1440:1515, 470:600] = tight[1440:1515, 470:600]
    if len(d['rows']) == 1:                          # แถวเดียว: ลบป้ายและเส้นคั่นชุดล่างออกด้วย
        m[1180:1515, 300:780] = True
    m = m.astype(np.float32)
    low = ba.pushpull(img, (1 - m) * (lum > 150))
    low = np.stack([ba.blur(low[..., k], 5) for k in range(3)], 2)
    blank = np.asarray(Image.open(BLANK).convert('RGB'), dtype=np.float32)
    grain = blank - np.stack([ba.blur(blank[..., k], 6) for k in range(3)], 2)
    t = grain[700:1100, 336:736]; t = np.concatenate([t, t[::-1]], 0); t = np.concatenate([t, t[:, ::-1]], 1)
    tile = np.tile(t, (img.shape[0] // 800 + 1, img.shape[1] // 800 + 1, 1))[:img.shape[0], :img.shape[1]]
    soft = np.clip(ba.blur(m, 1.5), 0, 1)[..., None]
    pp = os.path.join(tmp, 'paper.png')
    Image.fromarray(np.clip(img * (1 - soft) + (low + tile) * soft, 0, 255).astype(np.uint8)).save(pp)

    nums = [' '.join(n) for _, n in d['rows']]      # แบบ C (ผู้ใช้เลือก 17 ธ.ค.): ไม่มีจุดคั่น เว้นวรรคเดียว เลขใหญ่ขึ้นราว 45% อ่านง่าย ไม่เลยขอบคัมภีร์
    nsz = fit(FONT, 170, nums, C_NUM_W)              # ทุกแถวขนาดเท่ากัน (ผู้ใช้สั่ง 15 ธ.ค.)
    lsz = fit(FONT, 74, [l for l, _ in d['rows']], 300)
    specs = [{'cy': C_TITLE_Y, 'maxw': 560, 'font': TITLE_FONT,
              'lines': [{'text': d['title'][0], 'size': 138, 'color': INK, 'gap': -88, 'group': 't'},
                        {'text': d['title'][1], 'size': 138, 'color': INK, 'gap': 4, 'group': 't'}]}]
    for i, (lab_t, _) in enumerate(d['rows']):
        specs.append({'cy': C_LABEL_Y[i], 'maxw': 300, 'font': FONT, 'lines': [{'text': lab_t, 'size': lsz, 'color': INK}]})
        specs.append({'kind': 'num', 'cy': C_NUM_Y[i], 'maxw': C_NUM_W, 'font': FONT, 'lines': [{'text': nums[i], 'size': nsz, 'color': RED}]})
    return pp, specs


def card(ep, d):
    img_dir = os.path.join(ep, 'Image'); os.makedirs(img_dir, exist_ok=True); tmp = tempfile.mkdtemp()
    pp, specs = _card_paper(d, tmp)
    nums = [' · '.join(n) for _, n in d['rows']]; nsz = specs[-1]['lines'][0]['size']
    layers = []
    for i, sp in enumerate(specs):
        sp.update({'bg': pp, 'cx': C_CX, 'layer': True})
        layers.append(np.asarray(Image.open(typeset(sp, tmp, f'c{i}')).convert('RGB'), dtype=np.float32))
    lay = os.path.join(tmp, 'layer.png'); Image.fromarray(np.min(layers, 0).astype(np.uint8)).save(lay)
    ink = os.path.join(tmp, 'ink.png'); sh(sys.executable, os.path.join(TK, 'ink.py'), lay, pp, ink)
    outp = np.asarray(Image.open(ink).convert('RGB'), dtype=np.float32)
    a = cb.scroll_alpha(outp, rod_top=245)
    im = Image.fromarray(np.dstack([outp, a * 255]).astype(np.uint8)); im = im.crop(im.getbbox())
    out = next_take(img_dir, 'S07'); im.save(out)
    print(f'{os.path.basename(out)}  หัว "{" / ".join(d["title"])}" · เลข {nsz} · ' + ' | '.join(f'{l} {n}' for (l, _), n in zip(d['rows'], nums)))


# ---------- ภาพแยกชั้นสำหรับวิดีโอ (Dreamvdo) ----------
# เต็มเฟรม 720×1280 พื้นใส · ข้อขึ้นทีละข้อ: วาดทั้งใบครั้งเดียว แล้วตัดเป็นชั้นตามตัวอักษรของแต่ละบรรทัด (บรรทัดอื่นวาดสีขาว = ไม่มีหมึก ตำแหน่งไม่ขยับ)
VW, VH = 720, 1280
V_SCROLL = (32, 38, 655)        # คัมภีร์กว้าง left top กว้าง (ตาม Dreamvdo-v2 · ขอบล่างราว y 385 ตัวละครอยู่ใต้การ์ด)
V_CARD = (62, 168, 582)         # การ์ดเลข left top กว้าง


def _mask(layer_png):
    """ตำแหน่งหมึกของบรรทัดนี้ (จากภาพตัวอักษรบนพื้นขาว) ขยายขอบเล็กน้อยให้รวมรอยหมึก"""
    t = np.asarray(Image.open(layer_png).convert('L'), dtype=np.uint8)
    m = Image.fromarray(((255 - t) > 6).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.2))
    return np.asarray(m, dtype=np.float32) / 255


def _ink(lines_layer, pp, tmp, name):
    out = os.path.join(tmp, name + '_ink.png'); sh(sys.executable, os.path.join(TK, 'ink.py'), lines_layer, pp, out)
    return np.asarray(Image.open(out).convert('RGB'), dtype=np.float32)


def _frame(rgb, alpha, box, xywh, path):
    """ครอป box แล้ววางลงเฟรม 720×1280 ตำแหน่ง xywh (left, top, กว้าง)"""
    im = Image.fromarray(np.dstack([rgb, np.clip(alpha, 0, 1) * 255]).astype(np.uint8))
    if box: im = im.crop(box)
    x, y, w = xywh
    im = im.resize((w, round(w * im.height / im.width)), Image.LANCZOS)
    f = Image.new('RGBA', (VW, VH), (0, 0, 0, 0)); f.alpha_composite(im, (x, y)); f.save(path)
    return path


def _min_layers(paths):
    return np.min([np.asarray(Image.open(p).convert('RGB'), dtype=np.float32) for p in paths], 0)


def video_layers(ep, d=None, outdir=None):
    """→ {'warn': [base, ข้อ1..4], 'luck': [...], 'warn_items'/'luck_items': ข้อความไม่มีเลขข้อ, 'num': {'base','pairs','singles'}}"""
    d = d or read_script(ep)
    outdir = outdir or os.path.join(ep, 'Edit', 'overlay'); os.makedirs(outdir, exist_ok=True); tmp = tempfile.mkdtemp()
    res = {}
    # --- S06 คัมภีร์ ๔ ข้อ (ตำแหน่ง ขนาด สี เดียวกับ banner())
    ban = Image.open(BANNER); ba_a = np.asarray(ban.getchannel('A'), dtype=np.float32) / 255
    paper = Image.new('RGBA', ban.size, (245, 238, 221, 255)); paper.alpha_composite(ban)
    pp = os.path.join(tmp, 'paper.png'); paper.convert('RGB').save(pp)
    isz = fit(FONT, B_ITEM, [it for s in d['sets'] for it in s['items']], B_MAXW)
    heads = [s['name'] for s in d['sets']]; hsz = fit(FONT, B_HEAD, heads, B_MAXW)
    for k, (s, head) in enumerate(zip(d['sets'], heads)):
        key = ('warn', 'luck')[k]
        left = round(B_CX - max(width(FONT, isz, s['items'])) / 2)
        def spec(show):
            lines = [{'text': head, 'size': hsz, 'color': (RED, GOLD_BROWN)[k] if 0 in show else '#FFFFFF', 'gap': 18}] + \
                    [{'text': it, 'size': isz, 'color': INK if i + 1 in show else '#FFFFFF', 'gap': 10, 'group': 'i', 'left': left}
                     for i, it in enumerate(s['items'])]
            return {'bg': pp, 'cx': B_CX, 'cy': B_CY, 'maxw': B_MAXW, 'font': FONT, 'layer': True, 'lines': lines}
        n = len(s['items'])
        full = _ink(typeset(spec(set(range(n + 1))), tmp, f'{key}_all'), pp, tmp, f'{key}_all')
        base = _ink(typeset(spec({0}), tmp, f'{key}_0'), pp, tmp, f'{key}_0')
        out = [_frame(base, ba_a, None, V_SCROLL, os.path.join(outdir, f'dc_{key}_0.png'))]
        for i in range(1, n + 1):
            m = _mask(typeset(spec({i}), tmp, f'{key}_{i}'))
            out.append(_frame(full, m * ba_a, None, V_SCROLL, os.path.join(outdir, f'dc_{key}_{i}.png')))
        res[key] = out
        res[key + '_items'] = [re.sub(r'^[๑-๙\d]+\.\s*', '', it) for it in s['items']]
        print(f'{key}: หัว {hsz} · ข้อ {isz} · {n + 1} ชั้น')
    # --- S07 การ์ดเลข: พื้น (กระดาษ + ชื่อฝัน + ป้าย) / แถวบน / แถวล่าง
    pp, specs = _card_paper(d, tmp)
    paths = []
    for i, sp in enumerate(specs):
        sp.update({'bg': pp, 'cx': C_CX, 'layer': True}); paths.append(typeset(sp, tmp, f'c{i}'))
    lay_all = os.path.join(tmp, 'c_all.png'); Image.fromarray(_min_layers(paths).astype(np.uint8)).save(lay_all)
    full = _ink(lay_all, pp, tmp, 'c_all')
    a = cb.scroll_alpha(full, rod_top=245)
    box = Image.fromarray((a * 255).astype(np.uint8)).getbbox()
    nums = [i for i, sp in enumerate(specs) if sp.get('kind') == 'num']
    lay_b = os.path.join(tmp, 'c_base.png'); Image.fromarray(_min_layers([p for i, p in enumerate(paths) if i not in nums]).astype(np.uint8)).save(lay_b)
    base = _ink(lay_b, pp, tmp, 'c_base')
    res['num'] = {'base': _frame(base, a, box, V_CARD, os.path.join(outdir, 'dc_num_base.png'))}
    for name, i in zip(('pairs', 'singles'), nums):
        res['num'][name] = _frame(full, _mask(paths[i]) * a, box, V_CARD, os.path.join(outdir, f'dc_num_{name}.png'))
    print('num:', ' | '.join(f'{l} {" · ".join(n)}' for l, n in d['rows']))
    return res


if __name__ == '__main__':
    ep = os.path.abspath(sys.argv[1]); what = sys.argv[2] if len(sys.argv) > 2 else 'all'
    d = read_script(ep)
    if what == 'check':
        print(json.dumps(d, ensure_ascii=False, indent=1)); sys.exit()
    if what in ('banner', 'all'): banner(ep, d)
    if what in ('card', 'all'): card(ep, d)
    if what == 'layers': video_layers(ep, d)
