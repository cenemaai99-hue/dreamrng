"""ภาพปกคลิป "ฝันนี้มีเลข" 9:16 (1080x1920) — ภาพเหตุการณ์ในฝัน + ชื่อตอนทองแบบโลโก้แม่แบบ

python cover.py <ภาพพื้นหลัง> "ฝันเห็นคนเสียชีวิต..." "เคราะห์ในบ้าน หรือ ลาภการค้า?" [--out path.png] [--y 215] [--w 900] [--halo 0.45] [--bg-y 260]

- ชื่อตอน (บรรทัดทอง) ยาวพอดี → 1 บรรทัด · ยาวเกิน → ตัดเป็น 2 บรรทัดให้เอง (รวมคำโปรยเป็น 3 บรรทัด)
  บังคับจุดตัดเองได้ด้วย | เช่น "ฝันเห็นคนเสียชีวิต|ในงานศพ..."
- คำโปรยที่มีคำว่า "หรือ" แยกสีให้เอง: ก่อน "หรือ" = เงิน · "หรือ" = เงินตัวเล็ก · หลัง "หรือ" = ทอง
- ตัวอักษรวาดด้วย Chrome (สระ/วรรณยุกต์ไทยถูกตำแหน่ง ไม่ต้องตรวจตัวสะกดแบบภาพจากโมเดล) ฟรี ไม่เสียเครดิต
- ใช้ชื่อตอนแบบโลโก้แม่แบบ (Asset/dream_title_transparent.png): สร้างด้วย logo.py ของตอนก่อน แล้ว
  python cover.py <ภาพพื้นหลัง> --title <ตอน>/Edit/logo/title_01.png --bg-y 220
- ไม่ใส่ --out → <โฟลเดอร์ตอน>/Edit/cover/cover_NN.png (เลขถัดไปทุกครั้ง)
"""
import argparse, html, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, 'Edit', 'fonts', 'Kanit-Black.ttf')
TEMPLATE = os.path.join(HERE, 'Asset', 'dream_title_transparent.png')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
W, H = 1080, 1920


def ornaments(tmp):
    """ตัดลายดอกบัวบน/ล่างจากโลโก้แม่แบบ"""
    from PIL import Image
    im = Image.open(TEMPLATE).convert('RGBA')
    top, bot = os.path.join(tmp, 'orn_top.png'), os.path.join(tmp, 'orn_bot.png')
    for box, dst in (((0, 0, im.width, 66), top), ((0, 300, im.width, im.height), bot)):
        c = im.crop(box)
        c.crop(c.getbbox()).save(dst)
    return top, bot


def fit_bg(src, tmp, shift=0):
    """ครอปภาพให้เป็น 9:16 · shift > 0 = เลื่อนภาพลง (ไม่ให้ชื่อตอนบังหน้า) ช่องบนเติมด้วยภาพเดียวกันแบบเบลอ"""
    from PIL import Image, ImageFilter
    im = Image.open(src).convert('RGB')
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H))
    if shift > 0:
        blur = im.crop((0, 0, W, H // 3)).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
        # ภาพจริงจางเข้าหาพื้นเบลอช่วง 320px บนสุด ไม่ให้เห็นรอยต่อ
        mask = Image.new('L', (W, H), 255)
        mask.paste(Image.linear_gradient('L').resize((W, 320)), (0, 0))
        blur.paste(im, (0, shift), mask)
        im = blur
    dst = os.path.join(tmp, 'bg.jpg')
    im.save(dst, quality=95)
    return dst


def gold_text(text, cls):
    """ข้อความ 2 ชั้น: ชั้นหลัง = ขอบน้ำตาล+เงา · ชั้นหน้า = ไล่สีโลหะ"""
    t = html.escape(text).replace('|', '<br>')
    return f'<span class="t {cls}"><span class="back">{t}</span><span class="front">{t}</span></span>'


def tagline(text):
    if ' หรือ ' in f' {text} ':
        a, b = text.split('หรือ', 1)
        parts = []
        if a.strip():
            parts.append(gold_text(a.strip(), 'silver'))
        parts.append(gold_text('หรือ', 'silver small'))
        if b.strip():
            parts.append(gold_text(b.strip(), 'gold'))
        return ' '.join(parts)
    return gold_text(text, 'gold')


def build_html(bg, top, bot, line1, line2, y, title_png=None, tw=900, halo=0.6):
    url = lambda p: 'file://' + p
    if title_png:   # ชื่อตอนจากโลโก้แม่แบบ (logo.py) มีลายดอกบัวในตัวแล้ว → วางทั้งภาพ
        body = f'<img src="{url(title_png)}" style="display:block;width:100%">'
    else:           # ชื่อตอนพิมพ์เอง (Kanit) + ลายดอกบัวที่ตัดจากแม่แบบ
        body = f'''<img class="orn" src="{url(top)}">
  <div id="l1">{gold_text(line1, 'gold')}</div>
  <div id="rule"></div>
  <div id="l2">{tagline(line2)}</div>
  <img class="orn" src="{url(bot)}">'''
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: K; src: url("{url(FONT)}"); }}
html,body {{ margin:0; width:{W}px; height:{H}px; overflow:hidden; background:#000; }}
#bg {{ position:absolute; inset:0; background:url("{url(bg)}") center/cover; }}
#shade {{ position:absolute; left:0; right:0; top:0; height:1000px;
  background:linear-gradient(to bottom, rgba(10,8,30,.82) 0%, rgba(10,8,30,.62) 38%, rgba(10,8,30,0) 100%); }}
#title {{ position:absolute; left:{(W - tw) // 2}px; width:{tw}px; top:{y}px; text-align:center; font-family:K; font-style:italic; }}
.orn {{ display:block; margin:0 auto; width:600px; filter:drop-shadow(0 4px 8px rgba(0,0,0,.6)); }}
#l1 {{ line-height:1.22; text-wrap:balance; margin-top:14px; }}
#rule {{ height:4px; width:640px; margin:10px auto 6px;
  background:radial-gradient(ellipse at center, #fff3b0 0%, #f2b33a 30%, rgba(242,179,58,0) 70%); }}
#l2 {{ line-height:1.3; text-wrap:balance; margin-bottom:16px; white-space:nowrap; }}
.t {{ position:relative; display:inline-block; padding:0 .06em; }}
.t > span {{ display:block; }}
.back {{ color:#3a1f05; -webkit-text-stroke:.09em #2a1503; paint-order:stroke fill;
  /* เงาตกใต้ตัวอักษร: ขอบหนาใกล้ตัว + เงาฟุ้งเลื่อนลงขวา + แสงทองจางรอบ */
  text-shadow:.02em .05em 0 #1a0c00, .04em .09em .04em rgba(0,0,0,.85), .06em .14em .22em rgba(0,0,0,.7),
    0 0 .5em rgba(255,190,60,.3); }}
/* เงาตก + เงาฟุ้งรอบตัวอักษร (ตามรูปตัวอักษร) ให้ชื่ออ่านง่ายบนพื้นที่มีรายละเอียด */
#title {{ filter:drop-shadow(6px 12px 10px rgba(0,0,0,.65)) drop-shadow(0 0 14px rgba(0,0,0,{min(1, halo * 1.2):.2f})); }}
/* แผ่นเงาฟุ้งรีด้านหลังทั้งกล่องชื่อ */
#title::before {{ content:''; position:absolute; z-index:-1; left:-90px; right:-90px; top:-40px; bottom:-40px;
  background:radial-gradient(ellipse closest-side, rgba(5,3,15,{halo:.2f}) 0%, rgba(5,3,15,{halo * .6:.2f}) 50%, rgba(5,3,15,0) 100%); }}
.front {{ position:absolute; inset:0; padding:0 .06em; -webkit-background-clip:text; background-clip:text; color:transparent; }}
.gold .front {{ background-image:linear-gradient(to bottom, #fff8d0 0%, #ffe07a 22%, #f2b336 48%, #b06a12 58%, #e9a83a 74%, #ffe596 100%); }}
.silver .front {{ background-image:linear-gradient(to bottom, #ffffff 0%, #eceff3 30%, #a9adb5 55%, #7d8089 62%, #d7dae0 82%, #ffffff 100%); }}
.small {{ font-size:.62em; }}
</style></head><body>
<div id="bg"></div><div id="shade"></div>
<div id="title">
  {body}
</div>
<script>
// ปรับขนาดตัวอักษรหลังฟอนต์โหลด: ชื่อตอน 1 บรรทัดถ้าได้ขนาด >= 118px ไม่งั้นยอมตัดเป็น 2 บรรทัด
document.fonts.ready.then(() => {{
  if (!document.getElementById('l1')) return;
  const box = document.getElementById('title'), maxW = box.clientWidth;
  const l1 = document.getElementById('l1'), t1 = l1.querySelector('.t');
  const l2 = document.getElementById('l2');
  const forced = t1.querySelector('br') !== null;
  const lines = el => Math.round(el.querySelector('.back').getBoundingClientRect().height / (parseFloat(getComputedStyle(el).fontSize) * 1.22));
  let s;
  if (!forced) {{
    l1.style.whiteSpace = 'nowrap';
    for (s = 150; s >= 118; s -= 2) {{ l1.style.fontSize = s + 'px'; if (t1.getBoundingClientRect().width <= maxW) break; }}
    if (s < 118) l1.style.whiteSpace = 'normal';
  }}
  if (l1.style.whiteSpace !== 'nowrap') {{
    for (s = 120; s >= 70; s -= 2) {{
      l1.style.fontSize = s + 'px';
      if (t1.getBoundingClientRect().width <= maxW && lines(l1) <= 2) break;
    }}
  }}
  const cap = Math.min(parseFloat(l1.style.fontSize) * 0.78, 110);
  for (s = cap; s >= 50; s -= 2) {{ l2.style.fontSize = s + 'px'; if (l2.scrollWidth <= maxW) break; }}
  document.title = 'ready';
}});
</script></body></html>'''


def next_out(bg):
    ep = os.path.dirname(os.path.dirname(os.path.abspath(bg)))
    d = os.path.join(ep, 'Edit', 'cover')
    os.makedirs(d, exist_ok=True)
    n = 1
    while os.path.exists(os.path.join(d, f'cover_{n:02d}.png')):
        n += 1
    return os.path.join(d, f'cover_{n:02d}.png')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('bg', help='ภาพเหตุการณ์ในฝัน (เช่น out/S04.png)')
    ap.add_argument('line1', nargs='?', help='ชื่อตอน บรรทัดทอง ใช้ | บังคับตัดบรรทัด')
    ap.add_argument('line2', nargs='?', help='คำโปรย เช่น "ลางร้าย หรือ โชคหล่นใส่?"')
    ap.add_argument('--title', help='ภาพชื่อตอนพื้นใสจาก logo.py (Edit/logo/title_NN.png) — ใช้แทน line1/line2')
    ap.add_argument('--out')
    # ค่าเริ่มต้นตามภาพเรฟ: ชื่อเริ่มที่ ~11% ของความสูง กว้าง ~83% ของภาพ
    ap.add_argument('--y', type=int, default=215, help='ระยะจากขอบบนถึงกล่องชื่อ (px)')
    ap.add_argument('--w', type=int, default=900, help='ความกว้างกล่องชื่อ (px)')
    ap.add_argument('--halo', type=float, default=0.45, help='ความเข้มเงาฟุ้งรองหลังชื่อ 0–1 (0 = ไม่มี)')
    ap.add_argument('--bg-y', type=int, default=0, help='เลื่อนภาพพื้นหลังลง (px) ถ้าชื่อตอนบังหน้าตัวละคร')
    a = ap.parse_args()
    if not a.title and not (a.line1 and a.line2):
        ap.error('ต้องใส่ --title หรือ line1 และ line2')
    out = os.path.abspath(a.out or next_out(a.bg))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        top, bot = ornaments(tmp)
        page = os.path.join(tmp, 'cover.html')
        with open(page, 'w', encoding='utf-8') as f:
            f.write(build_html(fit_bg(a.bg, tmp, a.bg_y), top, bot, a.line1 or '', a.line2 or '', a.y, a.title and os.path.abspath(a.title), a.w, a.halo))
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                        f'--window-size={W},{H}', '--virtual-time-budget=8000', '--allow-file-access-from-files',
                        f'--screenshot={out}', 'file://' + page],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f'✓ {out}')


if __name__ == '__main__':
    main()
