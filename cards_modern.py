"""ฝันเห็นงู 3D — การ์ดคำทำนายเป็นภาพ PNG พื้นใส 720×1280 (วาดด้วย HTML + Chrome headless ไม่เสียเงิน)

edit.py เรียก render() เอง · รันเดี่ยวเพื่อดูการ์ด: python cards.py
ผล: Edit/cards/<ชื่อ>_<ชั้น>.png  (ชั้น base = กรอบ+หัวข้อ, i1..i4 = ทีละข้อ, num/pairs = การ์ดเลข)
ทุกชั้นใช้ layout เดียวกัน ซ่อน/แสดงด้วย class → ตำแหน่งตรงกันพอดีเมื่อซ้อนกัน
"""
import os, subprocess, sys, html

HERE = os.path.dirname(os.path.abspath(__file__))
ED = os.path.join(HERE, 'Edit')
FONTS = os.path.join(ED, 'fonts')
OUTD = os.path.join(ED, 'cards')
W, H = 720, 1280
CHROME = next((p for p in ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                           r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'] if os.path.exists(p)), None)


def furl(name):
    return 'file:///' + os.path.join(FONTS, name).replace('\\', '/')


# ลายมุมกรอบ: กนกเปลวแบบย่อ (ทองไล่สี)
CORNER = '''<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#fff3c4"/><stop offset=".5" stop-color="#e2b04a"/><stop offset="1" stop-color="#9a6a1c"/></linearGradient></defs>
<path d="M6 6 L6 40 Q6 20 18 14 Q12 26 22 30 Q20 18 30 14 Q26 24 36 24 Q30 12 40 6 Z" fill="url(#g)"/>
<path d="M6 6 L40 6 Q20 6 14 18 Q26 12 30 22 Q18 20 14 30 Q24 26 24 36 Q12 30 6 40 Z" fill="url(#g)" opacity=".85"/>
<circle cx="13" cy="13" r="4.5" fill="#fff3c4"/></svg>'''

CSS = '''
@font-face{font-family:KX;src:url("@kx@")} @font-face{font-family:KB;src:url("@kb@")}
@font-face{font-family:KS;src:url("@ks@")} @font-face{font-family:PM;src:url("@pm@")}
html,body{margin:0;width:720px;height:1280px;background:transparent;overflow:hidden}
.card{position:absolute;left:50px;top:var(--top);width:620px;box-sizing:border-box;padding:66px 36px 22px;border-radius:30px;
  border:3px solid #e2b04a;
  box-shadow:0 0 0 7px rgba(18,6,26,.55),0 0 0 9px #9a6a1c,0 24px 60px rgba(0,0,0,.6),inset 0 0 50px rgba(255,200,110,.18)}
.warn{background:radial-gradient(ellipse 120% 80% at 50% 0%,rgba(132,30,58,.95),rgba(52,10,30,.95) 60%,rgba(28,6,18,.96))}
.luck{background:radial-gradient(ellipse 120% 80% at 50% 0%,rgba(106,52,150,.95),rgba(48,18,84,.95) 60%,rgba(22,8,44,.96))}
.num {background:radial-gradient(ellipse 110% 85% at 50% 38%,rgba(110,58,150,.95),rgba(44,16,78,.96) 62%,rgba(20,7,40,.97))}
.inner{position:absolute;inset:10px;border:1.5px solid rgba(226,176,74,.55);border-radius:22px;pointer-events:none}
.c{position:absolute;width:64px;height:64px}.c svg{width:100%;height:100%}
.tl{left:-8px;top:-8px}.tr{right:-8px;top:-8px;transform:scaleX(-1)}.bl{left:-8px;bottom:-8px;transform:scaleY(-1)}.br{right:-8px;bottom:-8px;transform:scale(-1,-1)}
.ribbon{position:absolute;left:50%;top:-34px;transform:translateX(-50%);white-space:nowrap;padding:8px 46px 12px;border-radius:40px;
  background:linear-gradient(180deg,#fff4c8 0%,#f0c55a 45%,#b07a22 100%);
  box-shadow:0 6px 18px rgba(0,0,0,.45),inset 0 2px 0 rgba(255,255,255,.7),inset 0 -3px 0 rgba(110,60,10,.5);
  font:46px/1.25 KX;color:#3a0c22;letter-spacing:.5px}
.luck .ribbon,.num .ribbon{color:#2a0c4a}
.ribbon:before,.ribbon:after{content:"";position:absolute;top:50%;width:14px;height:14px;background:#fff4c8;transform:translateY(-50%) rotate(45deg);
  box-shadow:0 0 0 3px #b07a22}
.ribbon:before{left:16px}.ribbon:after{right:16px}
.sub{text-align:center;font:24px/1.3 PM;color:#f3d58a;margin:-22px 0 8px;letter-spacing:1px}
.row{display:flex;align-items:center;gap:18px;padding:10px 4px}
.row+.row{border-top:1px solid rgba(226,176,74,.35)}
.med{flex:0 0 50px;height:50px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:30px/1 KX;color:#3a0c22;
  background:radial-gradient(circle at 35% 30%,#fff6d0,#eec05a 55%,#a8721e);box-shadow:0 3px 8px rgba(0,0,0,.45),0 0 0 3px rgba(255,236,170,.35)}
.luck .med{color:#2a0c4a}
.txt{font:36px/1.35 PM;color:#fff4dc;text-shadow:0 2px 6px rgba(0,0,0,.55)}
.big{position:relative;height:230px;display:flex;align-items:center;justify-content:center;margin-top:-6px}
.rays{position:absolute;width:420px;height:420px;border-radius:50%;
  background:repeating-conic-gradient(rgba(255,214,120,.30) 0 6deg,transparent 6deg 18deg);
  -webkit-mask:radial-gradient(circle,#000 18%,transparent 68%)}
.halo{position:absolute;width:300px;height:300px;border-radius:50%;background:radial-gradient(circle,rgba(255,215,120,.55),transparent 65%)}
.five{position:relative;font:230px/1 KB;background:linear-gradient(180deg,#fffbe6 0%,#ffe08a 30%,#e9a93a 62%,#a86a12 100%);
  -webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 6px 0 #5a2a06) drop-shadow(0 0 24px rgba(255,200,90,.75));padding:0 10px}
.plabel{text-align:center;font:30px/1.2 KS;color:#f3d58a;margin:6px 0 16px;letter-spacing:2px}
.plabel:before,.plabel:after{content:"";display:inline-block;width:70px;height:2px;background:linear-gradient(90deg,transparent,#e2b04a);vertical-align:middle;margin:0 14px}
.plabel:after{transform:scaleX(-1)}
.chips{display:flex;justify-content:center;gap:22px;padding-bottom:6px}
.chip{width:124px;height:84px;border-radius:20px;display:flex;align-items:center;justify-content:center;font:56px/1 KX;color:#ffe39a;
  background:linear-gradient(180deg,rgba(70,26,110,.9),rgba(30,10,56,.95));border:3px solid #e2b04a;
  box-shadow:inset 0 0 16px rgba(255,210,120,.25),0 4px 12px rgba(0,0,0,.45);text-shadow:0 0 12px rgba(255,200,90,.6),0 3px 0 #5a2a06}
.hide{visibility:hidden}
body.item .row{border-color:transparent}
'''


def frame(kind, title, body, sub=''):
    corners = ''.join(f'<div class="c {p}">{CORNER}</div>' for p in ('tl', 'tr', 'bl', 'br'))
    s = f'<div class="sub">{html.escape(sub)}</div>' if sub else ''
    return f'<div class="card {kind} CARDVIS"><div class="inner"></div>{corners}<div class="ribbon">{html.escape(title)}</div>{s}{body}</div>'


def page(inner, top=150, item=False):
    css = CSS
    for k, f in {'kx': 'Kanit-ExtraBold.ttf', 'kb': 'Kanit-Black.ttf', 'ks': 'Kanit-SemiBold.ttf', 'pm': 'Prompt-Medium.ttf'}.items():
        css = css.replace(f'@{k}@', furl(f))
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body class="{("item" if item else "")}" style="--top:{top}px">{inner}</body></html>'


def shot(htmltext, out):
    tmp = out[:-4] + '.html'
    open(tmp, 'w', encoding='utf-8').write(htmltext)
    r = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                        f'--window-size={W},{H}', '--default-background-color=00000000', '--virtual-time-budget=2000',
                        f'--screenshot={out}', 'file:///' + tmp.replace('\\', '/')],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if not os.path.exists(out):
        sys.exit('วาดการ์ดไม่ได้: ' + out + '\n' + (r.stderr or '')[-800:])
    os.remove(tmp)


def list_card(name, kind, title, items, sub, top):
    """ชั้น base (กรอบ+หัวข้อ) และ i1..iN (เฉพาะข้อนั้น) → คืน path ตามลำดับ"""
    paths = []
    for layer in ['base'] + [f'i{k}' for k in range(1, len(items) + 1)]:
        rows = ''.join(f'<div class="row"><div class="med {"" if layer == f"i{i+1}" else "hide"}">{i+1}</div>'
                       f'<div class="txt {"" if layer == f"i{i+1}" else "hide"}">{html.escape(t)}</div></div>'
                       for i, t in enumerate(items))
        doc = frame(kind, title, rows, sub).replace('CARDVIS', '' if layer == 'base' else 'CARDHIDE')
        doc = doc.replace('class="card ' + kind + ' CARDHIDE"', f'class="card {kind}" style="background:none;border-color:transparent;box-shadow:none"')
        if layer != 'base':   # ซ่อนกรอบ หัวข้อ ลายมุม คงไว้แค่ข้อนั้น
            doc = doc.replace('<div class="inner">', '<div class="inner hide">').replace('class="c ', 'class="hide c ') \
                     .replace('<div class="ribbon">', '<div class="ribbon hide">').replace('<div class="sub">', '<div class="sub hide">')
        p = os.path.join(OUTD, f'{name}_{layer}.png')
        shot(page(doc, top, layer != 'base'), p)
        paths.append(p)
    return paths


def num_card(main, pairs, top=120):
    chips = ''.join(f'<div class="chip">{html.escape(x)}</div>' for x in pairs)
    out = {}
    for layer in ('base', 'num', 'pairs'):
        body = (f'<div class="big"><div class="rays {"" if layer == "num" else "hide"}"></div><div class="halo {"" if layer == "num" else "hide"}"></div>'
                f'<div class="five {"" if layer == "num" else "hide"}">{html.escape(main)}</div></div>'
                f'<div class="plabel {"" if layer == "pairs" else "hide"}">เลขคู่</div><div class="chips {"" if layer == "pairs" else "hide"}">{chips}</div>')
        doc = frame('num', 'เลขเด่น', body).replace('CARDVIS', '')
        if layer != 'base':
            doc = doc.replace('class="card num "', 'class="card num" style="background:none;border-color:transparent;box-shadow:none"') \
                     .replace('<div class="inner">', '<div class="inner hide">').replace('class="c ', 'class="hide c ') \
                     .replace('<div class="ribbon">', '<div class="ribbon hide">')
        p = os.path.join(OUTD, f'num_{layer}.png')
        shot(page(doc, top), p)
        out[layer] = p
    return out


def render(warn, luck, main, pairs):
    if not CHROME:
        sys.exit('ไม่พบ Chrome/Edge สำหรับวาดการ์ด')
    os.makedirs(OUTD, exist_ok=True)
    return {'warn': list_card('warn', 'warn', 'ระวัง 4 เรื่อง', warn, 'ตำราว่าไว้ ฝันเห็นงูกัด', top=600),
            'luck': list_card('luck', 'luck', 'โชคเข้าข้าง 4 เรื่อง', luck, 'เรื่องดีที่กำลังมา', top=600),
            'num': num_card(main, pairs)}


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.path.insert(0, HERE)
    import edit as E
    r = render(E.WARN, E.LUCK, E.NUM_MAIN, [x.strip() for x in E.NUM_PAIRS.split('·')])
    print('✓', OUTD)
