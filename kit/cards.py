"""ฝันนี้มีเลข — ภาพซ้อน PNG ใส 720×1280 สำหรับตัดต่อ (HTML + Chrome headless ไม่เสียเงิน) ใช้ร่วมทุกตอน

มาตรฐานฟอนต์ (ผู้ใช้เลือก 2026-12-15):
  บนคัมภีร์: หัวข้อ + ตัวเลข = Taviraj Bold · ข้อความ = Taviraj SemiBold · สีหมึก แดงชาด #a3242b / น้ำตาลเข้ม #3d1a08
  ซับและคำบนจอ (นอกคัมภีร์) = Kanit SemiBold
ของประกอบจากทีม (อ่านอย่างเดียว): Dream Content/Asset — SCROLL* (คัมภีร์กว้าง) · S07* (คัมภีร์ตั้ง) · Logo/โลโก้มีเฮงสีทองพร้อมตรา 88 สีแดง.png
ทุกชั้นวางผังเดียวกัน แล้วซ่อนส่วนที่ไม่ใช่ของชั้นนั้น (visibility:hidden) ซ้อนกันจึงตรงกันพอดี
.fit ย่อบรรทัดเองถ้ายาวเกินพื้นที่กระดาษ · line-height เผื่อสระบน/วรรณยุกต์ไม่ชนเส้นคั่น
"""
import glob, os, subprocess

KIT = os.path.dirname(os.path.abspath(__file__))
ASSET = os.path.join(os.path.dirname(KIT), 'Asset')
LOGO_MEHENG = os.path.join(ASSET, 'Logo', 'โลโก้มีเฮงสีทองพร้อมตรา 88 สีแดง.png')   # แนวนอนเท่านั้น (ไม่ใช้แบบแนวตั้ง)
CHROME = next((p for p in ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', r'C:\Program Files\Google\Chrome\Application\chrome.exe'] if os.path.exists(p)), '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
W, H = 720, 1280
u = lambda p: 'file:///' + p.replace('\\', '/')
FONT = {k: u(os.path.join(KIT, 'fonts', f)) for k, f in
        [('TB', 'Taviraj-Bold.ttf'), ('TS', 'Taviraj-SemiBold.ttf'), ('KS', 'Kanit-SemiBold.ttf')]}


def asset(prefix):
    return u(glob.glob(os.path.join(ASSET, prefix + '*.png'))[0])


CSS = '''@font-face{font-family:TB;src:url("@TB@")}@font-face{font-family:TS;src:url("@TS@")}@font-face{font-family:KS;src:url("@KS@")}
html,body{margin:0;width:720px;height:1280px;background:transparent;overflow:hidden}
.img{position:absolute;background-size:100% 100%;filter:drop-shadow(0 14px 24px rgba(0,0,0,.55))}
.safe{position:absolute;display:flex;flex-direction:column;align-items:center;justify-content:center}
.fit{white-space:nowrap;text-align:center}
.t{font:56px/1.5 TB;color:#a3242b}
.list{text-align:left}
.row{display:flex;align-items:baseline;gap:12px;font:36px/1.45 TS;color:#3d1a08;white-space:nowrap}
.row b{font-family:TB;font-weight:normal;color:#a3242b;min-width:30px}
.n{font:80px/1.25 TB;color:#a3242b}
.dot{font:50px/1 TB;color:#b58a2e;margin:0 4px;position:relative;top:-8px}
.orn{height:3px;width:60%;margin:22px 0 14px;background:linear-gradient(90deg,transparent,#a3242b 20%,#d9b45f 50%,#a3242b 80%,transparent)}
.cap{position:absolute;left:0;right:0;text-align:center;font:50px/1.35 KS;color:#fff;
 text-shadow:0 0 3px #15112B,0 0 3px #15112B,0 3px 6px #000,0 0 14px rgba(0,0,0,.6)}
.cap em{font-style:normal;color:#ffd979}
.note{position:absolute;right:22px;top:26px;font:22px/1.2 KS;color:#f5eedd;padding:5px 14px;border-radius:20px;background:rgba(21,17,43,.55)}
.hide{visibility:hidden}
'''
FIT = ('<script>document.fonts.ready.then(()=>{document.querySelectorAll(".fit").forEach(e=>{const max=e.parentElement.clientWidth;'
       'let s=1;while(e.scrollWidth*s>max&&s>.4)s-=.02;if(s<1){e.style.transform=`scale(${s})`;e.style.transformOrigin="center"}})});</script>')


def shot(html, png):
    css = CSS
    for k, v in FONT.items():
        css = css.replace(f'@{k}@', v)
    h = png[:-4] + '.html'
    if os.path.exists(png):
        os.remove(png)
    open(h, 'w', encoding='utf-8').write(f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{html}{FIT}</body></html>')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                    '--allow-file-access-from-files', '--default-background-color=00000000', f'--window-size={W},{H}',
                    '--virtual-time-budget=4000', f'--screenshot={png}', u(h)], capture_output=True)
    os.remove(h)
    if not os.path.exists(png):
        raise SystemExit(f'! ทำภาพไม่สำเร็จ {png}')
    return png


def list_card(out, name, title, items, top=640):
    """คัมภีร์กว้าง: หัวข้อ + รายการ → [base, item1, item2, ...] (ข้อขึ้นทีละข้อตามเสียงพากย์)
    ข้อความอยู่กลางกระดาษทั้งแนวนอนและแนวตั้ง: พื้นที่กระดาษด้านในลายทอง = กว้าง 13–87% สูง 27–73% ของภาพคัมภีร์"""
    sh = int((70 + 52 * len(items)) / 0.46) + 10   # ความสูงคัมภีร์ตามจำนวนข้อ (พื้นที่กระดาษ 46% ของความสูง)
    def page(show):
        rows = ''.join(f'<div class="row{"" if show != "base" and i in show else " hide"}"><b>{"๑๒๓๔๕๖"[i]}.</b><span>{t}</span></div>'
                       for i, t in enumerate(items))
        base = '' if show == 'base' else ' hide'
        return (f'<div class="img{base}" style="left:0;top:{top}px;width:720px;height:{sh}px;background-image:url(\'{asset("SCROLL")}\')"></div>'
                f'<div class="safe" style="left:{int(720*.15)}px;width:{int(720*.70)}px;top:{top + int(sh*.27)}px;height:{int(sh*.46)}px">'
                f'<div class="fit t{base}" style="font-size:50px;line-height:1.35">{title}</div><div class="fit list">{rows}</div></div>')
    files = [shot(page('base'), os.path.join(out, f'{name}_base.png'))]
    files += [shot(page({i}), os.path.join(out, f'{name}_i{i + 1}.png')) for i in range(len(items))]
    return files


def number_card(out, dream, pairs, singles, label2='เลขเดี่ยว', label1='เลขนำโชค'):
    """คัมภีร์ตั้ง: ชื่อฝัน + แถวบน (label1) + แถวล่าง (label2) → {base, pairs, singles}
    มาตรฐานตั้งแต่ 15 ธ.ค. 2569: label1='สองตัว', label2='สามตัว' · ป้ายและตัวเลข Taviraj Bold"""
    def nums(v):
        return '<span class="dot">·</span>'.join(f'<span class="n">{x}</span>' for x in v)
    def page(part):
        h = lambda p: '' if part == p else ' hide'
        return (f'<div class="img{h("base")}" style="left:90px;top:170px;width:540px;height:930px;background-image:url(\'{asset("S07")}\')"></div>'
                f'<div class="safe" style="left:195px;width:330px;top:360px;height:600px">'
                f'<div class="fit{h("base")}" style="font:42px/1.5 TS;color:#3d1a08">{dream}</div><div class="orn{h("base")}"></div>'
                f'<div class="fit t{h("base")}">{label1}</div><div class="fit{h("pairs")}">{nums(pairs)}</div>'
                f'<div class="orn{h("base")}" style="width:45%"></div>'
                f'<div class="fit t{h("base")}">{label2}</div><div class="fit{h("singles")}">{nums(singles)}</div></div>')
    return {p: shot(page(p), os.path.join(out, f'num_{p}.png')) for p in ('base', 'pairs', 'singles')}


def caption(out, name, text, y):
    """คำบนจอ (Kanit SemiBold ขาว ขอบเข้ม) · ใช้ <em> ทำคำเน้นสีทอง · \\n ขึ้นบรรทัดใหม่"""
    return shot(f'<div class="cap" style="top:{y}px">{text.replace(chr(10), "<br>")}</div>', os.path.join(out, f'cap_{name}.png'))


def note(out, text='เพื่อความบันเทิง'):
    return shot(f'<div class="note">{text}</div>', os.path.join(out, 'note.png'))


def shade(out):
    return shot('<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,8,25,.75) 0%,rgba(10,8,25,.35) 45%,rgba(10,8,25,0) 70%)"></div>',
                os.path.join(out, 'hook_shade.png'))


def sign_logo(out, box, logo=LOGO_MEHENG, tilt=0.0):
    """โลโก้บนป้ายในฉาก: box = (x, y, กว้าง, สูง) ด้านในกรอบป้ายในพิกัด 720×1280 · ตัดขอบใสของไฟล์โลโก้ก่อน
    แล้วขยายให้เต็มกล่อง (คงสัดส่วน) ใส่เงาบางๆ ให้ดูปิดทองบนไม้"""
    from PIL import Image
    im = Image.open(logo).convert('RGBA')
    tight = os.path.join(out, 'sign_logo_src.png')
    im.crop(im.getchannel('A').point(lambda a: 255 if a > 20 else 0).getbbox()).save(tight)
    x, y, w, h = box
    lw, lh = Image.open(tight).size
    k = min(w / lw, h / lh)
    dw, dh = round(lw * k), round(lh * k)
    return shot(f'<img src="{u(tight)}" style="position:absolute;left:{x + (w - dw) // 2}px;top:{y + (h - dh) // 2}px;width:{dw}px;height:{dh}px;'
                f'transform:rotate({tilt}deg);filter:drop-shadow(0 2px 1px rgba(0,0,0,.7)) brightness(.97)">',
                os.path.join(out, 'sign_logo.png'))
