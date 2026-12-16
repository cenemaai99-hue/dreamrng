"""ฝันเห็นงู 3D — การ์ดคำทำนายแบบไทย (ลายรดน้ำ) เป็นภาพ PNG พื้นใส 720×1280 · วาดด้วย HTML + Chrome headless ไม่เสียเงิน

กรอบ: Edit/cards/frame_<warn|luck|num>.png จาก thai_frames.py (เจนครั้งเดียว) · ข้อความไทยวางทับด้วย HTML
แบบเดิม (ม่วง-ทองสมัยใหม่) เก็บไว้ที่ cards_modern.py
edit.py เรียก render() เอง · รันเดี่ยวเพื่อดูการ์ด: python cards.py
ผล: Edit/cards/<ชื่อ>_<ชั้น>.png  (base = กรอบ+หัวข้อ, i1..i4 = ทีละข้อ, num/pairs = การ์ดเลข)
ทุกชั้นใช้ layout เดียวกัน ซ่อน/แสดงด้วย class → ซ้อนกันแล้วตรงกันพอดี
"""
import os, subprocess, sys, html

HERE = os.path.dirname(os.path.abspath(__file__))
ED = os.path.join(HERE, 'Edit')
FONTS = os.path.join(ED, 'fonts')
OUTD = os.path.join(ED, 'cards')
W, H = 720, 1280
CHROME = next((p for p in ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                           r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'] if os.path.exists(p)), None)
THAI_DIGITS = '๐๑๒๓๔๕๖๗๘๙'

# ตำแหน่งการ์ดบนจอ 720×1280: การ์ดระวัง/โชคอยู่ครึ่งล่างเหนือแถบซับ (หน้ามุกอยู่ด้านบน) · การ์ดเลขอยู่บน (มุกยืนต่ำ)
LIST_BOX = dict(left=40, top=590, w=640, h=480)
NUM_BOX = dict(left=130, top=100, w=460, h=470)


def furl(name):
    return 'file:///' + os.path.join(FONTS, name).replace('\\', '/')


def frame_url(kind):
    """กรอบที่ทำส่วนนอกขอบลายทองให้ใส (เหลือยอดซุ้มทอง) → frame_<kind>_cut.png"""
    src = os.path.join(OUTD, f'frame_{kind}.png')
    if not os.path.exists(src):
        sys.exit(f'ไม่มีกรอบ {src} — รัน thai_frames.py ก่อน')
    p = src[:-4] + '_cut.png'
    if not os.path.exists(p) or os.path.getmtime(p) < os.path.getmtime(src):
        import numpy as np
        from PIL import Image
        im = np.array(Image.open(src).convert('RGB')).astype(float)
        r, g, b = im[..., 0], im[..., 1], im[..., 2]
        gold = (r > 140) & (g > 95) & (g > 0.5 * r) & (b < 0.75 * g)
        rows, cols = gold.mean(1), gold.mean(0)
        t, l = int(np.argmax(rows > .45)), int(np.argmax(cols > .45))
        bt, rt = len(rows) - 1 - int(np.argmax(rows[::-1] > .45)), len(cols) - 1 - int(np.argmax(cols[::-1] > .45))
        inside = np.zeros_like(gold)
        inside[t:bt + 1, l:rt + 1] = True
        out = np.dstack([im.astype(np.uint8), np.full(gold.shape, 255, np.uint8)])
        out[..., 3][~inside & ~gold] = 0
        Image.fromarray(out).save(p)
    return 'file:///' + p.replace('\\', '/')


CSS = '''
@font-face{font-family:SB;src:url("@sb@")} @font-face{font-family:KB;src:url("@kb@")} @font-face{font-family:KX;src:url("@kx@")}
html,body{margin:0;width:720px;height:1280px;background:transparent;overflow:hidden}
.card{position:absolute;background-size:100% 100%;filter:drop-shadow(0 14px 26px rgba(0,0,0,.6))}
.gold{background:linear-gradient(180deg,#fff7d2 0%,#f6d27a 38%,#d49a34 70%,#9a6514 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.title{position:absolute;left:0;right:0;text-align:center;white-space:nowrap}
.title span{font:60px/1.1 SB;filter:drop-shadow(0 2px 0 #3a1404) drop-shadow(0 0 10px rgba(255,210,110,.45))}
.rows{position:absolute;left:96px;right:80px}
.row{display:flex;align-items:baseline;gap:14px;height:56px}
.n{font:50px/1.1 SB;min-width:34px;filter:drop-shadow(0 2px 0 #3a1404)}
.t{font:48px/1.1 SB;color:#fff3d6;text-shadow:0 2px 0 rgba(40,8,8,.9),0 0 8px rgba(0,0,0,.6)}
.five{position:absolute;left:0;right:0;text-align:center}
.five span{font:170px/1 KB;filter:drop-shadow(0 5px 0 #4a2006) drop-shadow(0 0 22px rgba(255,200,90,.8))}
.glow{position:absolute;left:50%;width:260px;height:260px;margin-left:-130px;border-radius:50%;background:radial-gradient(circle,rgba(255,206,110,.55),transparent 66%)}
.plabel{position:absolute;left:0;right:0;text-align:center;font:40px/1.1 SB;color:#f6d27a;filter:drop-shadow(0 2px 0 #3a1404)}
.chips{position:absolute;left:0;right:0;display:flex;justify-content:center;gap:16px}
.chip{width:100px;height:62px;border-radius:12px;display:flex;align-items:center;justify-content:center;
  border:2.5px solid #e2b04a;background:rgba(20,8,6,.7);box-shadow:inset 0 0 12px rgba(255,200,110,.25)}
.chip span{font:44px/1 KX}
.hide{visibility:hidden}
'''


def page(inner):
    css = CSS
    for k, f in {'sb': 'THSarabun-Bold.ttf', 'kb': 'Kanit-Black.ttf', 'kx': 'Kanit-ExtraBold.ttf'}.items():
        css = css.replace(f'@{k}@', furl(f))
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{inner}</body></html>'


def shot(htmltext, out):
    tmp = out[:-4] + '.html'
    open(tmp, 'w', encoding='utf-8').write(htmltext)
    r = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                        '--allow-file-access-from-files', f'--window-size={W},{H}', '--default-background-color=00000000',
                        '--virtual-time-budget=3000', f'--screenshot={out}', 'file:///' + tmp.replace('\\', '/')],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if not os.path.exists(out):
        sys.exit('วาดการ์ดไม่ได้: ' + out + '\n' + (r.stderr or '')[-800:])
    os.remove(tmp)


def box_style(b, kind, show):
    bg = f"background-image:url('{frame_url(kind)}');" if show else ''
    return f"left:{b['left']}px;top:{b['top']}px;width:{b['w']}px;height:{b['h']}px;{bg}"


def vis(flag):
    return '' if flag else ' hide'


def list_card(name, kind, title, items):
    """ชั้น base (กรอบ+หัวข้อ) และ i1..iN (เฉพาะข้อนั้น) → คืน path ตามลำดับ"""
    b, paths = LIST_BOX, []
    for layer in ['base'] + [f'i{k}' for k in range(1, len(items) + 1)]:
        base = layer == 'base'
        rows = ''.join(f'<div class="row{vis(layer == f"i{i+1}")}"><span class="n gold">{THAI_DIGITS[i+1]}.</span>'
                       f'<span class="t">{html.escape(t)}</span></div>' for i, t in enumerate(items))
        doc = (f'<div class="card" style="{box_style(b, kind, base)}">'
               f'<div class="title{vis(base)}" style="top:98px"><span class="gold">{html.escape(title)}</span></div>'
               f'<div class="rows" style="top:170px">{rows}</div></div>')
        p = os.path.join(OUTD, f'{name}_{layer}.png')
        shot(page(doc), p)
        paths.append(p)
    return paths


def num_card(main, pairs):
    b, out = NUM_BOX, {}
    chips = ''.join(f'<div class="chip"><span class="gold">{html.escape(x)}</span></div>' for x in pairs)
    for layer in ('base', 'num', 'pairs'):
        doc = (f'<div class="card" style="{box_style(b, "num", layer == "base")}">'
               f'<div class="title{vis(layer == "base")}" style="top:80px"><span class="gold">เลขเด่น</span></div>'
               f'<div class="glow{vis(layer == "num")}" style="top:110px"></div>'
               f'<div class="five{vis(layer == "num")}" style="top:140px"><span class="gold">{html.escape(main)}</span></div>'
               f'<div class="plabel{vis(layer == "pairs")}" style="top:296px">— เลขคู่ —</div>'
               f'<div class="chips{vis(layer == "pairs")}" style="top:340px">{chips}</div></div>')
        p = os.path.join(OUTD, f'num_{layer}.png')
        shot(page(doc), p)
        out[layer] = p
    return out


def render(warn, luck, main, pairs):
    if not CHROME:
        sys.exit('ไม่พบ Chrome/Edge สำหรับวาดการ์ด')
    os.makedirs(OUTD, exist_ok=True)
    return {'warn': list_card('warn', 'warn', 'ระวัง ๔ เรื่อง', warn),
            'luck': list_card('luck', 'luck', 'โชคเข้าข้าง ๔ เรื่อง', luck),
            'num': num_card(main, pairs)}


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.path.insert(0, HERE)
    import edit as E
    render(E.WARN, E.LUCK, E.NUM_MAIN, [x.strip() for x in E.NUM_PAIRS.split('·')])
    print('✓', OUTD)
