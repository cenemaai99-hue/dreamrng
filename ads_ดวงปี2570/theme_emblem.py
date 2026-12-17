"""ธีมตราราศีทอง (ตามภาพตัวอย่าง "ดูดวงปี 2570 12 ราศี · ราศีเมษ" ที่ผู้ใช้ส่งมา 17 ธ.ค. 2569)
ซ้ายบน: ตราราศีทองในวงกรอบทอง · ขวาบน: หัวทอง + ป้ายชื่อแดงเลือดหมู
ล่าง: การ์ดครีมขอบทอง 4 แถว (ไอคอนทอง | ป้ายหัวข้อแดง | คำทำนาย 2 บรรทัด)
ทั้งภาพทำด้วยโค้ด ไม่ใช้รูป ไม่ใช้ AI · ไม่มีดาว ไม่มีโลโก้
"""
import html, random

W, H = 1080, 1350
GLYPH = {'aries': '♈', 'taurus': '♉', 'gemini': '♊', 'cancer': '♋', 'leo': '♌', 'virgo': '♍',
         'libra': '♎', 'scorpio': '♏', 'sagittarius': '♐', 'capricorn': '♑', 'aquarius': '♒', 'pisces': '♓'}
TITLE = ['ดูดวงปี 2570', '12 ราศี']

GOLD_DEF = ('<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#FFF1BC"/><stop offset=".45" stop-color="#F0C45A"/>'
            '<stop offset=".75" stop-color="#C08424"/><stop offset="1" stop-color="#8A5A12"/></linearGradient></defs>')
HEART = 'M50 86C22 64 6 47 6 31 6 17 17 7 30 7c9 0 16 5 20 12 4-7 11-12 20-12 13 0 24 10 24 24 0 16-16 33-44 55z'
ICONS = {
    'การงาน': f'''<svg viewBox="0 0 100 100">{GOLD_DEF}
      <path d="M36 26v-8a5 5 0 0 1 5-5h18a5 5 0 0 1 5 5v8" fill="none" stroke="url(#g)" stroke-width="6"/>
      <rect x="10" y="26" width="80" height="60" rx="8" fill="url(#g)" stroke="#7A4E0C" stroke-width="2"/>
      <path d="M10 50h80" stroke="#7A4E0C" stroke-width="3" opacity=".55"/>
      <rect x="42" y="44" width="16" height="13" rx="2" fill="#FFE9A6" stroke="#7A4E0C" stroke-width="2.5"/></svg>''',
    'การเงิน': f'''<svg viewBox="0 0 100 100">{GOLD_DEF}''' + ''.join(
        f'<ellipse cx="{x}" cy="{y}" rx="22" ry="8" fill="url(#g)" stroke="#7A4E0C" stroke-width="2"/>'
        for x, y in [(30, 84), (30, 76), (30, 68), (66, 84), (66, 76), (66, 68), (66, 60), (66, 52), (66, 44), (48, 36)]) + '</svg>',
    'ความรัก': f'''<svg viewBox="0 0 100 100">{GOLD_DEF}
      <g transform="translate(2 8) scale(.62)"><path d="{HEART}" fill="none" stroke="url(#g)" stroke-width="10"/></g>
      <g transform="translate(36 26) scale(.62)"><path d="{HEART}" fill="none" stroke="url(#g)" stroke-width="10"/></g></svg>''',
    'สุขภาพ': f'''<svg viewBox="0 0 100 100">{GOLD_DEF}
      <path d="{HEART}" fill="none" stroke="url(#g)" stroke-width="7"/>
      <path d="M18 48h18l6-12 8 24 6-12h26" fill="none" stroke="url(#g)" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/></svg>''',
}


def starfield(n=90, seed=11, w=W, h=H):
    r = random.Random(seed)
    out = []
    for _ in range(n):
        x, y, a = r.randint(0, w), r.randint(0, h), r.uniform(.3, .9)
        sz = r.choice([1, 1, 1.5, 2, 2.5])
        out.append(f'radial-gradient({sz}px {sz}px at {x}px {y}px,rgba(255,255,255,{a:.2f}),transparent)')
    return ','.join(out)


def clouds(seed=3):
    """ปุยเมฆม่วงด้านล่างหัวและท้ายภาพ"""
    r = random.Random(seed)
    out = []
    for band_y, n in ((470, 14), (1330, 14)):
        for i in range(n):
            x = int(i * W / (n - 1)) + r.randint(-30, 30)
            y = band_y + r.randint(-40, 30)
            rad = r.randint(90, 160)
            out.append(f'radial-gradient({rad}px {int(rad * .6)}px at {x}px {y}px,rgba(120,86,190,.55),transparent 70%)')
    return ','.join(out)


def nowrap(text):
    """ตัดบรรทัดเฉพาะที่ช่องว่าง (วลีไทยไม่ถูกหั่นกลางคำ)"""
    return ' '.join(f'<span class="nw">{html.escape(w)}</span>' for w in text.split(' '))


CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:%(W)dpx;height:%(H)dpx;overflow:hidden;position:relative;font-family:Kanit;color:#4A1420;
  background:%(CLOUDS)s,%(STARS)s,radial-gradient(700px 520px at 300px 240px,rgba(140,90,210,.45),transparent 70%%),
  linear-gradient(180deg,#22104A 0%%,#3A1E6E 35%%,#2A1458 65%%,#1A0B3A 100%%)}
.gold{background:linear-gradient(180deg,#FFF3C4 0%%,#F6D37A 38%%,#C98B22 62%%,#FFE39A 82%%,#A86C12 100%%);-webkit-background-clip:text;color:transparent;
  filter:drop-shadow(0 3px 0 #5A3305) drop-shadow(0 6px 14px rgba(0,0,0,.55))}
/* ตราราศี */
.emb{position:absolute;left:70px;top:44px;width:420px;height:420px;border-radius:50%%;
  background:radial-gradient(circle at 62%% 40%%,rgba(225,205,255,.55),rgba(150,110,220,.35) 35%%,rgba(60,30,110,.9) 70%%);
  border:10px solid #E2B654;box-shadow:0 0 0 4px #8A5A12,0 0 0 16px rgba(226,182,84,.25),0 0 60px rgba(255,200,90,.55),inset 0 0 40px rgba(0,0,0,.5)}
.emb:before{content:"";position:absolute;inset:16px;border-radius:50%%;border:3px solid rgba(240,196,90,.7)}
.emb .sp{position:absolute;inset:0;border-radius:50%%;background:%(EMBSTARS)s}
.glyph{position:absolute;left:0;right:0;top:50%%;transform:translateY(-52%%);text-align:center;font-family:"Apple Symbols";font-size:250px;line-height:1}
.crown{position:absolute;left:50%%;top:-46px;transform:translateX(-50%%);font-size:60px;color:#F2C964;text-shadow:0 0 14px rgba(255,210,110,.9)}
/* หัว */
.title{position:absolute;left:520px;right:30px;top:96px;text-align:center;font-family:Chonburi;font-size:68px;line-height:1.12;transform:skewX(-8deg)}
.orn{position:absolute;left:560px;width:470px;text-align:center;color:#F2C964;font-size:34px;text-shadow:0 0 10px rgba(255,210,110,.8)}
.orn:before,.orn:after{content:"";display:inline-block;width:150px;height:3px;vertical-align:middle;margin:0 14px;
  background:linear-gradient(90deg,transparent,#F2C964)}
.orn:after{background:linear-gradient(90deg,#F2C964,transparent)}
.pill{position:absolute;left:560px;width:470px;top:268px;height:118px;border-radius:60px;
  background:linear-gradient(180deg,#B3283C,#7A1024 70%%,#5E0A1B);border:6px solid #E7BF5E;
  box-shadow:0 8px 20px rgba(0,0,0,.45),inset 0 2px 0 rgba(255,255,255,.25),0 0 30px rgba(255,190,80,.35);
  display:flex;align-items:center;justify-content:center;font-weight:700;font-size:%(PILLSIZE)dpx;color:#FFF5E2;text-shadow:0 3px 0 #4A0712;white-space:nowrap}
.born{position:absolute;left:560px;width:470px;top:432px;text-align:center;font-size:27px;font-weight:500;color:#FFE7B0;text-shadow:0 2px 6px #000}
/* การ์ด */
.card{position:absolute;left:58px;right:58px;top:498px;height:742px;border-radius:40px;
  background:linear-gradient(180deg,#FFF8EA,#F5E5C6);border:7px solid #E2B654;
  box-shadow:0 0 0 3px #8A5A12 inset,0 18px 50px rgba(0,0,0,.55),0 0 46px rgba(255,200,90,.45)}
.card:after{content:"";position:absolute;inset:11px;border-radius:30px;border:2px solid rgba(201,139,34,.45)}
.rows{position:absolute;left:44px;right:40px;top:22px;bottom:22px;display:flex;flex-direction:column;justify-content:space-between}
.row{flex:1;display:flex;align-items:center;gap:22px;position:relative}
.row+.row{border-top:2px solid rgba(201,139,34,.5)}
.row+.row:before{content:"✦";position:absolute;left:50%%;top:-19px;transform:translateX(-50%%);font-size:26px;color:#D99B22;background:#FAEFD9;padding:0 6px;line-height:1.3}
.ic{flex:none;width:104px;height:104px;filter:drop-shadow(0 4px 4px rgba(90,50,10,.35))}
.ic svg{width:100%%;height:100%%}
.bar{flex:none;width:4px;height:96px;background:linear-gradient(180deg,transparent,#D99B22,transparent)}
.lab{flex:none;width:208px;height:76px;border-radius:40px;background:linear-gradient(180deg,#B3283C,#7A1024 70%%,#5E0A1B);
  border:3px solid #E7BF5E;box-shadow:0 4px 10px rgba(90,20,32,.35);display:flex;align-items:center;justify-content:center;
  font-size:38px;font-weight:600;color:#FFF5E2;text-shadow:0 2px 0 #4A0712}
.p{flex:1;font-size:35px;font-weight:500;line-height:1.28;color:#3A1018}
.nw{white-space:nowrap}
.note{position:absolute;bottom:30px;width:100%%;text-align:center;font-size:21px;color:rgba(255,240,210,.65)}
"""


def page(s, pred):
    key, name, born = s[0], s[1], s[2]
    css = CSS % {'W': W, 'H': H, 'STARS': starfield(), 'CLOUDS': clouds(),
                 'EMBSTARS': starfield(30, seed=len(key), w=400, h=400),
                 'PILLSIZE': 84 if len(name) <= 4 else 74}
    rows = ''.join(f'<div class="row"><div class="ic">{ICONS[l]}</div><div class="bar"></div>'
                   f'<div class="lab">{l}</div><div class="p">{nowrap(t)}</div></div>'
                   for l, t in zip(['การงาน', 'การเงิน', 'ความรัก', 'สุขภาพ'], pred))
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="emb"><div class="sp"></div><div class="crown">❀</div><div class="glyph gold">{GLYPH[key]}&#xFE0E;</div></div>
<div class="orn" style="top:40px">❀</div>
<div class="title gold">{TITLE[0]}<br>{TITLE[1]}</div>
<div class="pill">ราศี{name}</div>
<div class="orn" style="top:396px">✦</div>
<div class="born">เกิด {born}</div>
<div class="card"><div class="rows">{rows}</div></div>
<div class="note">โปรดใช้วิจารณญาณในการรับชม</div>
</body></html>'''
