"""ธีมคืนม่วง-ทอง (ตามภาพตัวอย่างการ์ดทำนายฝันที่ผู้ใช้ส่งมา 17 ธ.ค. 2569)
ฟ้าม่วงมีดาว · หัวทอง Chonburi · การ์ดครีมขอบทอง · ป้ายชื่อแดงเลือดหมู · ลูกกลมแดงขอบทอง · ฟอนต์เนื้อหา Kanit
"""
import html, random

W, H = 1080, 1350


def starfield(n=80, seed=7):
    r = random.Random(seed)
    dots = []
    for _ in range(n):
        x, y, a = r.randint(0, W), r.randint(0, 600), r.uniform(.35, .95)
        sz = r.choice([1, 1, 1.5, 2, 2.5])
        dots.append(f'radial-gradient({sz}px {sz}px at {x}px {y}px, rgba(255,255,255,{a:.2f}), transparent)')
    return ','.join(dots)


def stars(n, cls='st'):
    full = int(n)
    half = n - full > 0
    s = '★' * full + ('<span class="half">★</span>' if half else '') + '<span class="off">★</span>' * (5 - full - half)
    return f'<span class="{cls}">{s}</span>'


def row(label, short, n, text):
    """ไม่แสดงดาว (ผู้ใช้สั่ง 17 ธ.ค.) — ใช้คะแนนแค่ตัดสินว่าเป็นด้านที่ต้องระวังหรือไม่"""
    warn = n < 2.5
    tag = '<em>ระวัง</em>' if warn else ''
    return (f'<div class="row{" bad" if warn else ""}"><div class="ball"><b>{short}</b></div>'
            f'<div class="tx"><div class="h">{label}{tag}</div>'
            f'<div class="p">{html.escape(text)}</div></div></div>')


CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:%(W)dpx;height:%(H)dpx;overflow:hidden;position:relative;font-family:Kanit;color:#5A1420;
  background:%(STARS)s,radial-gradient(420px 420px at 820px 250px,rgba(255,236,200,.25),transparent 70%%),
  linear-gradient(180deg,#2A1650 0%%,#3B2170 38%%,#2A1650 70%%,#140A2E 100%%)}
.moon{position:absolute;left:650px;top:60px;width:330px;height:330px;border-radius:50%%;
  background:radial-gradient(circle at 40%% 38%%,rgba(255,240,215,.5),rgba(230,205,190,.25) 60%%,rgba(200,180,200,.1))}
.mist{position:absolute;left:0;right:0;bottom:0;height:420px;background:linear-gradient(0deg,rgba(20,10,46,.95),transparent)}
.gold{background:linear-gradient(180deg,#FFF3C4 0%%,#F6D37A 38%%,#C98B22 62%%,#FFE39A 82%%,#A86C12 100%%);-webkit-background-clip:text;color:transparent;
  filter:drop-shadow(0 3px 0 #5A3305) drop-shadow(0 6px 14px rgba(0,0,0,.55))}
.orn{position:absolute;top:30px;width:100%%;text-align:center;font-size:30px;color:#F2C964;letter-spacing:12px;text-shadow:0 0 12px rgba(255,210,110,.8)}
.title{position:absolute;top:62px;width:100%%;text-align:center;font-family:Chonburi;font-size:100px;line-height:1.1}
.card{position:absolute;left:64px;right:64px;top:292px;height:885px;border-radius:44px;
  background:linear-gradient(180deg,#FFF8EA,#F7E9CF);border:7px solid #E2B654;
  box-shadow:0 0 0 3px #8A5A12 inset,0 18px 50px rgba(0,0,0,.55),0 0 40px rgba(255,200,90,.35);overflow:hidden}
.card:after{content:"";position:absolute;inset:12px;border-radius:34px;border:2px solid rgba(201,139,34,.45)}
.pill{position:absolute;left:50%%;top:234px;transform:translateX(-50%%);min-width:520px;padding:0 50px;height:116px;border-radius:60px;
  background:linear-gradient(180deg,#B3283C,#7A1024 70%%,#5E0A1B);border:6px solid #E7BF5E;
  box-shadow:0 8px 20px rgba(0,0,0,.45),inset 0 2px 0 rgba(255,255,255,.25);
  display:flex;align-items:center;justify-content:center;font-weight:700;font-size:66px;color:#FFF5E2;text-shadow:0 3px 0 #4A0712}
.in{position:absolute;left:62px;right:62px;top:74px;bottom:30px;display:flex;flex-direction:column}
.born{text-align:center;font-size:29px;font-weight:600;color:#B07A1C}
.hook{text-align:center;font-size:40px;font-weight:600;color:#6A1424;line-height:1.3;margin-top:10px}
.dash{border-top:3px dashed rgba(201,139,34,.55);margin:14px 6px}
.row{display:flex;align-items:center;gap:24px;margin:21px 0}
.ball{flex:none;width:98px;height:98px;border-radius:50%%;background:radial-gradient(circle at 40%% 32%%,#B3283C,#7A1024 62%%,#4E0816);
  border:5px solid #E7BF5E;box-shadow:0 6px 12px rgba(90,20,32,.35);display:flex;flex-direction:column;align-items:center;justify-content:center;line-height:1}
.ball b{font-size:46px;font-weight:700;color:#FFD86E}
.tx .h{font-size:34px;font-weight:700;color:#5A1420;display:flex;align-items:center;gap:12px}
.tx em{font-style:normal;font-size:21px;font-weight:600;color:#fff;background:#A3242B;border-radius:20px;padding:0 14px}
.tx .p{font-size:29px;color:#4A3424;line-height:1.3} .row.bad .p{color:#A3242B}
.months{display:flex;justify-content:space-around;font-size:27px;color:#4A3424}
.months b{color:#7A1024;font-weight:700} .months .bad b{color:#A3242B}
.foot{position:absolute;bottom:64px;width:100%%;text-align:center;font-size:36px;font-weight:600;color:#FFF0D2;text-shadow:0 2px 8px #000}
.note{position:absolute;bottom:24px;width:100%%;text-align:center;font-size:20px;color:rgba(255,240,210,.6)}
"""


def page(s, pred, char):
    key, name, born, total, work, money, love, health, hook, good, bad = s
    css = CSS % {'W': W, 'H': H, 'STARS': starfield()}
    rows = ''.join(row(l, sh, n, t) for l, sh, n, t in zip(['การงาน', 'การเงิน', 'ความรัก', 'สุขภาพ'], ['๑', '๒', '๓', '๔'],
                                                          [work, money, love, health], pred))
    badm = f'<div class="bad"><b>เดือนระวัง</b> {bad}</div>' if bad else '<div><b>เดือนระวัง</b> ไม่มี</div>'
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="moon"></div><div class="mist"></div>
<div class="orn">✦ ✧ ✦</div>
<div class="title gold">ดวงปี 2570</div>
<div class="card"><div class="in">
  <div class="born">✦ เกิด {born} ✦</div>
  <div class="hook">“{html.escape(hook)}”</div>
  <div class="dash"></div>
  {rows}
  <div class="dash" style="margin-top:auto"></div>
  <div class="months"><div><b>เดือนปัง</b> {good}</div>{badm}</div>
</div></div>
<div class="pill">ราศี{name}</div>
<div class="foot">ปีใหม่ ดวงใหม่ มาลุ้นไปด้วยกัน</div>
<div class="note">โปรดใช้วิจารณญาณในการรับชม</div>
</body></html>'''
