"""ฝันนี้มีเลข (Dreamvdo-v2) — ภาพซ้อน PNG ใส 720×1280 แบบใหม่ตามภาพตัวอย่างผู้ใช้ 16 ธ.ค. 2569
ใช้แทน kit/cards.py ได้ทันที (ชื่อฟังก์ชันและพารามิเตอร์เหมือนเดิม) · ไม่แก้ kit/cards.py ของ skill เดิม

  การ์ด ๔ ข้อ (ระวัง / โชคลาภ) = reference/การ์ด4ข้อ_ตัวอย่าง.png
    คัมภีร์กว้าง SCROLL left 32 top 38 กว้าง 655 (สูง 347 ตามสัดส่วนภาพ) ขนาดคงที่ทุกตอน
    หัวข้อ Taviraj Bold สีทองหม่นไล่เฉด กลาง · รายการ Taviraj Bold น้ำตาลเกือบดำ เลขข้อไทย ๑. ๒. ๓. ๔. สีเดียวกับข้อความ
  การ์ดเลขนำโชค = reference/การ์ดเลข_ตัวอย่าง.png
    คัมภีร์ตั้ง S07 left 62 top 168 กว้าง 582 (สูง 1003) · ชื่อฝัน 2 บรรทัด Kanit Medium เกือบดำ
    เส้นคั่นลายทอง · ป้ายกรอบทอง "เลขนำโชค" / "เลขเดี่ยว" · ตัวเลข Taviraj Bold แดงชาด คั่นด้วยข้าวหลามตัดแดง

edit.py: `sys.path.insert(0, <skill>/scripts); import cards_v2 as cards` แล้วเรียกเหมือนเดิม
"""
import glob, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
DC = os.path.dirname(os.path.dirname(os.path.dirname(SKILL)))          # Dream Content (โฟลเดอร์โปรเจ็ค)
KIT = os.path.join(DC, 'kit')
ASSET = os.path.join(DC, 'Asset')
LOGO_MEHENG = os.path.join(ASSET, 'Logo', 'โลโก้มีเฮงสีทองพร้อมตรา 88 สีแดง.png')
CHROME = next((p for p in ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                           r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe'] if os.path.exists(p)),
              '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
W, H = 720, 1280
u = lambda p: 'file:///' + p.replace('\\', '/')
# ฟอนต์ตามภาพตัวอย่างเท่านั้น (ผู้ใช้สั่ง 16 ธ.ค.): การ์ด ๔ ข้อ = TH Sarabun New Bold · ชื่อฝัน = Noto Sans Thai SemiCondensed SemiBold · ป้าย = Medium
# ตัวเลข = Times New Roman Bold (ฟอนต์ระบบ มีทั้ง Windows และ Mac) · Kanit SemiBold ใช้กับคำบนจอนอกคัมภีร์เท่านั้น
FONT = {'SB': u(os.path.join(SKILL, 'fonts', 'THSarabunNew-Bold.ttf')), 'NSC': u(os.path.join(SKILL, 'fonts', 'NotoSansThai_SemiCondensed-Medium.ttf')),
        'NSB': u(os.path.join(SKILL, 'fonts', 'NotoSansThai_SemiCondensed-SemiBold.ttf')),
        'KS': u(os.path.join(KIT, 'fonts', 'Kanit-SemiBold.ttf'))}

# ---- ผังคงที่ (วัดจากภาพตัวอย่าง · ห้ามขยับถ้าผู้ใช้ไม่สั่ง)
LIST_BOX = (32, 38, 655)         # คัมภีร์กว้าง: left, top, กว้าง
NUM_BOX = (62, 168, 582)         # คัมภีร์ตั้ง: left, top, กว้าง


def asset(prefix):
    return u(glob.glob(os.path.join(ASSET, prefix + '*.png'))[0])


def asset_size(prefix):
    from PIL import Image
    return Image.open(glob.glob(os.path.join(ASSET, prefix + '*.png'))[0]).size


def paper_center(prefix):
    """กึ่งกลางแนวนอนของเนื้อกระดาษในภาพคัมภีร์ (สัดส่วน 0–1) วัดจากแถวกลางภาพ เฉพาะช่วงทึบที่คร่อมกลางภาพ (ไม่นับพู่)"""
    from PIL import Image
    im = Image.open(glob.glob(os.path.join(ASSET, prefix + '*.png'))[0]).convert('RGBA')
    w, h = im.size
    row = [im.getpixel((x, h // 2))[3] > 200 for x in range(w)]
    l = r = w // 2
    while l > 0 and row[l - 1]:
        l -= 1
    while r < w - 1 and row[r + 1]:
        r += 1
    return (l + r) / 2 / w


INK = '#27170c'                  # หมึกรายการ / ชื่อฝัน
RED = '#942410'                  # ตัวเลข
CSS = '''@font-face{font-family:SB;src:url("@SB@")}@font-face{font-family:NSC;src:url("@NSC@")}@font-face{font-family:NSB;src:url("@NSB@")}@font-face{font-family:KS;src:url("@KS@")}
html,body{margin:0;width:720px;height:1280px;background:transparent;overflow:hidden}
.img{position:absolute;background-size:100% 100%;filter:drop-shadow(0 12px 20px rgba(0,0,0,.5))}
.ab{position:absolute;left:0;width:720px;display:flex;justify-content:center}
.fit{white-space:nowrap;text-align:center}
.gold{font:48px/1.2 SB;background:linear-gradient(180deg,#96692a 0%,#74501a 55%,#5a3a0e 100%);-webkit-background-clip:text;background-clip:text;color:transparent;
 filter:drop-shadow(0 1px 0 rgba(255,240,200,.45))}
.list{text-align:left;display:inline-block}
.row{font:40px/40px SB;color:@INK@;white-space:nowrap;text-shadow:0 1px 0 rgba(255,245,215,.35)}
.row b{font-weight:normal}
.dream{font:71px/88px NSB;color:@INK@;text-shadow:0 1px 0 rgba(255,245,215,.35)}
.lab{position:relative;display:flex;align-items:center;justify-content:center}
.lab span{font:46px/1 NSC;color:@INK@;position:relative;top:-2px}
.lab svg{position:absolute;left:0;top:0}
.n{font:bold 110px/1 'Times New Roman',Times,serif;color:@RED@;text-shadow:0 1px 0 rgba(255,235,200,.3)}
.dia{display:inline-block;width:13px;height:13px;background:@RED@;transform:rotate(45deg);margin:0 var(--gap,9px);position:relative;top:-32px}
.ink{filter:url(#ink)}
.hide{visibility:hidden}
'''.replace('@INK@', INK).replace('@RED@', RED)
# เท็กซ์เจอร์หมึกพิมพ์บนกระดาษ: ขอบตัวอักษรขรุขระเล็กน้อย + จุดหมึกไม่เต็ม + หมึกเข้มอ่อนเป็นปื้น (ผู้ใช้สั่ง 16 ธ.ค.)
INK_SVG = ('<svg width="0" height="0" style="position:absolute"><filter id="ink" x="-5%" y="-5%" width="110%" height="110%">'
           '<feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" seed="7" result="fine"/>'
           '<feDisplacementMap in="SourceGraphic" in2="fine" scale="1.2" xChannelSelector="R" yChannelSelector="G" result="rough"/>'
           '<feColorMatrix in="fine" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  8 0 0 0 -2.2" result="speck"/>'
           '<feComposite in="rough" in2="speck" operator="in" result="printed"/>'
           '<feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="3" result="blot"/>'
           '<feColorMatrix in="blot" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.35 0 0 0 0.8" result="blotA"/>'
           '<feComposite in="printed" in2="blotA" operator="in"/></filter></svg>')
FIT = ('<script>document.fonts.ready.then(()=>{document.querySelectorAll(".fit").forEach(e=>{const max=+(e.dataset.max||e.parentElement.clientWidth);'
       'const sx=+(e.dataset.sx||1);let s=1;while(e.scrollWidth*sx*s>max&&s>.4)s-=.02;'
       'if(s<1||sx!=1){e.style.transform=`scale(${s*sx},${s})`;e.style.transformOrigin="center top"}})});</script>')

# ลายทอง (SVG): เส้นคั่นมีดอกกลาง · กรอบป้ายมีลายกนกสองข้าง
GOLD_DEF = ('<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3dc95"/>'
            '<stop offset=".5" stop-color="#c49a45"/><stop offset="1" stop-color="#8a6324"/></linearGradient></defs>')


def divider(w=200):
    c = w / 2
    return (f'<svg width="{w}" height="26" viewBox="0 0 {w} 26">{GOLD_DEF}'
            f'<path d="M0 13 H{c - 22} M{c + 22} 13 H{w}" stroke="#b8924a" stroke-width="1.6" opacity=".85"/>'
            f'<path d="M{c - 22} 13 Q{c - 14} 6 {c - 8} 13 Q{c - 14} 20 {c - 22} 13Z M{c + 22} 13 Q{c + 14} 6 {c + 8} 13 Q{c + 14} 20 {c + 22} 13Z" fill="url(#g)"/>'
            f'<path d="M{c} 1 L{c + 7} 13 L{c} 25 L{c - 7} 13Z" fill="url(#g)" stroke="#7a561c" stroke-width=".8"/>'
            f'<circle cx="{c}" cy="13" r="2.6" fill="#fff1c2"/></svg>')


def label_frame(w, h=58):
    """กรอบป้ายทองสองเส้นมุมมน + ลายกนกและข้าวหลามตัดสองข้าง + ติ่งบนล่าง"""
    ox = 30                                   # ที่ให้ลายข้าง
    bw, x0, x1 = w - 2 * ox, ox, w - ox
    m = h / 2 + 6
    side = lambda s: (f'<g transform="translate({x0 if s < 0 else x1},{m}) scale({1 if s > 0 else -1},1)">'
                      f'<path d="M0 -14 Q14 -22 20 -8 Q24 0 20 8 Q14 22 0 14" fill="none" stroke="url(#g)" stroke-width="3"/>'
                      f'<path d="M6 0 L16 -7 L26 0 L16 7Z" fill="url(#g)" stroke="#7a561c" stroke-width=".8"/>'
                      f'<circle cx="16" cy="0" r="3" fill="#fff1c2"/>'
                      f'<path d="M2 -16 Q10 -30 24 -24 M2 16 Q10 30 24 24" fill="none" stroke="url(#g)" stroke-width="2.2"/></g>')
    return (f'<svg width="{w}" height="{h + 12}" viewBox="0 0 {w} {h + 12}">{GOLD_DEF}'
            f'<rect x="{x0}" y="6" width="{bw}" height="{h}" rx="12" fill="rgba(255,248,228,.12)" stroke="url(#g)" stroke-width="3.2"/>'
            f'<rect x="{x0 + 6}" y="12" width="{bw - 12}" height="{h - 12}" rx="8" fill="none" stroke="#b8924a" stroke-width="1.3"/>'
            f'<path d="M{w / 2} 0 L{w / 2 + 6} 6 L{w / 2} 12 L{w / 2 - 6} 6Z M{w / 2} {h} L{w / 2 + 6} {h + 6} L{w / 2} {h + 12} L{w / 2 - 6} {h + 6}Z" fill="url(#g)"/>'
            f'{side(-1)}{side(1)}</svg>')


def shot(html, png):
    png = os.path.abspath(png)
    css = CSS
    for k, v in FONT.items():
        css = css.replace(f'@{k}@', v)
    h = png[:-4] + '.html'
    if os.path.exists(png):
        os.remove(png)
    open(h, 'w', encoding='utf-8').write(f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{INK_SVG}{html}{FIT}</body></html>')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                    '--allow-file-access-from-files', '--default-background-color=00000000', f'--window-size={W},{H}',
                    '--virtual-time-budget=4000', f'--screenshot={png}', u(h)], capture_output=True)
    os.remove(h)
    if not os.path.exists(png):
        raise SystemExit(f'! ทำภาพไม่สำเร็จ {png}')
    return png


def list_card(out, name, title, items, top=None):
    """คัมภีร์กว้าง (ขนาดและตำแหน่งคงที่ตามตัวอย่าง): หัวข้อ + ๔ ข้อ → [base, i1, i2, ...] ข้อขึ้นทีละข้อตามเสียงพากย์
    top ไม่ใช้แล้ว (คงไว้ให้ edit.py เดิมเรียกได้)"""
    x, y, w = LIST_BOX
    aw, ah = asset_size('SCROLL')
    sh = round(w * ah / aw)
    dx = round(x + w * paper_center('SCROLL') - W / 2)     # ข้อมูลอยู่กึ่งกลางกระดาษเสมอ (ผู้ใช้สั่ง 16 ธ.ค.)
    def page(show):
        base = '' if show == 'base' else ' hide'
        rows = ''.join(f'<div class="row{"" if show != "base" and i in show else " hide"}"><b>{"๑๒๓๔๕๖"[i]}.</b> {t}</div>'
                       for i, t in enumerate(items))
        return (f'<div class="img{base}" style="left:{x}px;top:{y}px;width:{w}px;height:{sh}px;background-image:url(\'{asset("SCROLL")}\')"></div>'
                f'<div class="ab" style="top:{y + 74}px;left:{dx}px"><div class="fit gold ink{base}" data-max="470">{title}</div></div>'
                f'<div class="ab" style="top:{y + 131}px;left:{dx}px"><div class="fit list ink" data-max="470">{rows}</div></div>')
    files = [shot(page('base'), os.path.join(out, f'{name}_base.png'))]
    files += [shot(page({i}), os.path.join(out, f'{name}_i{i + 1}.png')) for i in range(len(items))]
    return files


def number_card(out, dream, pairs, singles, label2='เลขเดี่ยว', label1='เลขนำโชค'):
    """คัมภีร์ตั้ง: ชื่อฝัน 2 บรรทัด (คั่นด้วย <br>) + ป้าย label1 + pairs + ป้าย label2 + singles → {base, pairs, singles}"""
    x, y, w = NUM_BOX
    aw, ah = asset_size('S07')
    sh = round(w * ah / aw)
    dx = round(x + w * paper_center('S07') - W / 2)        # ข้อมูลอยู่กึ่งกลางกระดาษเสมอ (ผู้ใช้สั่ง 16 ธ.ค.)
    def nums(v, size=None):
        st = f' style="font-size:{size}px"' if size else ''
        return '<span class="dia"></span>'.join(f'<span class="n"{st}>{d}</span>' for d in v)
    lines = [t.strip() for t in dream.split('<br>') if t.strip()]   # บรรทัดบน "ฝันว่า/ฝันเห็น" 80px · บรรทัดล่าง 71px (ตามตัวอย่าง)
    def page(part):
        hd = lambda p: '' if part == p else ' hide'
        return (f'<div class="img{hd("base")}" style="left:{x}px;top:{y}px;width:{w}px;height:{sh}px;background-image:url(\'{asset("S07")}\')"></div>'
                f'<div class="ab" style="top:357px;left:{dx}px"><div class="fit dream ink{hd("base")}" data-max="420" style="font-size:80px">{lines[0]}</div></div>' * (len(lines) > 1)
                + f'<div class="ab" style="top:{439 if len(lines) > 1 else 398}px;left:{dx}px"><div class="fit dream ink{hd("base")}" data-max="420">{lines[-1]}</div></div>'
                f'<div class="ab{hd("base")}" style="top:540px;left:{dx}px">{divider(200)}</div>'
                f'<div class="ab{hd("base")}" style="top:568px;left:{dx}px"><div class="lab">{label_frame(270)}<span class="ink" style="width:270px;height:70px;display:flex;align-items:center;justify-content:center">{label1}</span></div></div>'
                f'<div class="ab" style="top:648px;left:{dx}px"><div class="fit ink{hd("pairs")}" data-max="420" data-sx=".88" style="--gap:15px">{nums(pairs)}</div></div>'
                f'<div class="ab{hd("base")}" style="top:775px;left:{dx}px">{divider(190)}</div>'
                f'<div class="ab{hd("base")}" style="top:806px;left:{dx}px"><div class="lab">{label_frame(252)}<span class="ink" style="width:252px;height:70px;display:flex;align-items:center;justify-content:center">{label2}</span></div></div>'
                f'<div class="ab" style="top:877px;left:{dx}px"><div class="fit ink{hd("singles")}" data-max="420" data-sx=".88" style="--gap:27px">{nums(singles, 100)}</div></div>')
    return {p: shot(page(p), os.path.join(out, f'num_{p}.png')) for p in ('base', 'pairs', 'singles')}


def caption(out, name, text, y):
    """คำบนจอ (Kanit SemiBold ขาว ขอบเข้ม) · <em> = คำเน้นสีทอง · \\n ขึ้นบรรทัดใหม่"""
    body = text.replace('\n', '<br>').replace('<em>', '<em style="font-style:normal;color:#ffd979">')
    return shot(f'<div style="position:absolute;left:0;right:0;top:{y}px;text-align:center;font:50px/1.35 KS;color:#fff;'
                f'text-shadow:0 0 3px #15112B,0 0 3px #15112B,0 3px 6px #000,0 0 14px rgba(0,0,0,.6)">{body}</div>',
                os.path.join(out, f'cap_{name}.png'))


def note(out, text='เพื่อความบันเทิง'):
    return shot(f'<div style="position:absolute;right:22px;top:26px;font:22px/1.2 KS;color:#f5eedd;padding:5px 14px;border-radius:20px;'
                f'background:rgba(21,17,43,.55)">{text}</div>', os.path.join(out, 'note.png'))


def shade(out):
    return shot('<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,8,25,.75) 0%,rgba(10,8,25,.35) 45%,rgba(10,8,25,0) 70%)"></div>',
                os.path.join(out, 'hook_shade.png'))


def sign_logo(out, box, logo=LOGO_MEHENG, tilt=0.0):
    """ทางสำรอง: โลโก้แปะบนป้ายในฉาก box = (x, y, กว้าง, สูง) ในพิกัด 720×1280"""
    from PIL import Image
    im = Image.open(logo).convert('RGBA')
    tight = os.path.join(out, 'sign_logo_src.png')
    im.crop(im.getchannel('A').point(lambda a: 255 if a > 20 else 0).getbbox()).save(tight)
    bx, by, bw, bh = box
    lw, lh = Image.open(tight).size
    k = min(bw / lw, bh / lh)
    dw, dh = round(lw * k), round(lh * k)
    return shot(f'<img src="{u(tight)}" style="position:absolute;left:{bx + (bw - dw) // 2}px;top:{by + (bh - dh) // 2}px;width:{dw}px;height:{dh}px;'
                f'transform:rotate({tilt}deg);filter:drop-shadow(0 2px 1px rgba(0,0,0,.7)) brightness(.97)">',
                os.path.join(out, 'sign_logo.png'))


if __name__ == '__main__':
    # ทดสอบ: python cards_v2.py <โฟลเดอร์ผล> → วาดการ์ดตามข้อมูลในภาพตัวอย่าง + ภาพเทียบ
    import sys
    from PIL import Image
    o = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'cards_v2_test')
    os.makedirs(o, exist_ok=True)
    L = list_card(o, 'luck', 'โชคลาภ ๔ เรื่อง', ['ได้ย้ายงาน เลื่อนขั้น', 'ได้ย้ายเรือนใหม่', 'มีโชคจากต่างถิ่น', 'ผู้ใหญ่เมตตาอุปถัมภ์'])
    N = number_card(o, 'ฝันว่า<br>ตกจากหน้าผา', ['15', '50', '57'], ['2', '3', '4'])
    for nm, layers, ref in [('luck', L, 'การ์ด4ข้อ_ตัวอย่าง.png'), ('num', list(N.values()), 'การ์ดเลข_ตัวอย่าง.png')]:
        r = Image.open(os.path.join(SKILL, 'reference', ref)).convert('RGBA').resize((W, H))
        comp = r.copy()
        for p in layers:
            comp.alpha_composite(Image.open(p).convert('RGBA'))
        side = Image.new('RGBA', (W * 2, H)); side.paste(r, (0, 0)); side.paste(comp, (W, 0))
        side.convert('RGB').save(os.path.join(o, f'compare_{nm}.jpg'), quality=88)
    print('✓', o)
