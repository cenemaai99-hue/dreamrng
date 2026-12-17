"""ภาพ ads ดวงปี 2570 รายราศี (ไทยทองแบบซีรีส์ฝัน) — วางตัวอักษรด้วย Chrome headless ตัวอักษรไทยไม่เพี้ยน ไม่เสียเครดิต

  python3 ads_ดวงปี2570/make.py ตุลย์        # ภาพเดียว
  python3 ads_ดวงปี2570/make.py all          # ทุกราศี (ธีม night ไม่ใช้รูปตัวราศี ไม่แสดงดาว — แสดงแค่คำทำนาย)

ข้อมูลเรียบเรียงจาก hora.in.th/duang-pi/2570 (อ่าน 17 ธ.ค. 2569) · ดาวเต็ม 5 · 1.5 = ระวังมาก
"""
import os, subprocess, sys, html, json
import theme_night, theme_emblem

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, 'work')
OUT = os.path.join(HERE, 'out')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
W, H = 1080, 1350
THEME = os.environ.get('THEME', 'emblem')   # emblem = ตราราศีทอง (ค่าเริ่มต้น ตามตัวอย่างราศีเมษ) · night = การ์ดม่วง-ทอง · scroll = คัมภีร์อยุธยา
PRED = json.load(open(os.path.join(HERE, 'pred.json'), encoding='utf-8'))   # คำทำนายสั้น งาน/เงิน/รัก/สุขภาพ (เรียบเรียงใหม่)

# key, ชื่อ, วันเกิด, ดาวรวม, งาน, เงิน, รัก, สุขภาพ, ฮุก, เดือนปัง, เดือนระวัง
SIGNS = [
    ('aries', 'เมษ', '14 เม.ย. – 14 พ.ค.', 3, 1.5, 3, 4, 3, 'หัวใจปัง แต่งานต้องอึด', 'ม.ค. · ก.ค. · ต.ค.', 'เม.ย. · ก.ย. · พ.ย.'),
    ('taurus', 'พฤษภ', '15 พ.ค. – 14 มิ.ย.', 3, 3, 4, 3, 3, 'เงินเข้าต่อเนื่องทั้งปี', 'มี.ค. · เม.ย. · พ.ย.', ''),
    ('gemini', 'เมถุน', '15 มิ.ย. – 16 ก.ค.', 3, 3, 4, 3, 2, 'มีรายได้เสริม แต่ร่างกายต้องดูแล', 'ก.พ. · มี.ค. · ต.ค.', 'มิ.ย. · ส.ค. · ก.ย.'),
    ('cancer', 'กรกฎ', '17 ก.ค. – 16 ส.ค.', 3, 3, 4, 1.5, 4, 'เงินดี แต่หัวใจต้องระวังมือที่สาม', 'เม.ย. · ส.ค. · ธ.ค.', ''),
    ('leo', 'สิงห์', '17 ส.ค. – 17 ก.ย.', 4, 4, 3, 3, 4, 'ปีแห่งผลงาน ใครเห็นก็ต้องยอมรับ', 'พ.ค. · มิ.ย. · ก.ย.', 'ก.พ. · มี.ค.'),
    ('virgo', 'กันย์', '18 ก.ย. – 17 ต.ค.', 3, 3, 3, 1.5, 3, 'ปีที่ต้องประคองหัวใจ', 'ก.พ. · เม.ย. · ธ.ค.', 'ม.ค. · มี.ค. · ส.ค.'),
    ('libra', 'ตุลย์', '18 ต.ค. – 16 พ.ย.', 4, 5, 4, 3, 4, 'งานใหญ่มาหา ผู้ใหญ่หนุนเต็มที่', 'ม.ค. · มี.ค. · พ.ค.', ''),
    ('scorpio', 'พิจิก', '17 พ.ย. – 16 ธ.ค.', 4, 5, 3, 3, 3, 'ปีขยับตำแหน่ง เริ่มกิจการได้', 'ม.ค. · ส.ค. · ก.ย.', ''),
    ('sagittarius', 'ธนู', '17 ธ.ค. – 14 ม.ค.', 3, 3, 1.5, 3, 3, 'ปีนี้เงินต้องเก็บ อย่าลงทุนตามกระแส', 'ก.ย. · ต.ค. · ธ.ค.', 'ม.ค. · เม.ย.'),
    ('capricorn', 'มังกร', '15 ม.ค. – 12 ก.พ.', 3, 4, 3, 4, 1.5, 'งานรุ่ง รักหวาน แต่อย่าฝืนร่างกาย', 'มี.ค. · ก.ค. · พ.ย.', 'ก.พ. · ก.ย.'),
    ('aquarius', 'กุมภ์', '13 ก.พ. – 14 มี.ค.', 3, 3, 3, 4, 2, 'ความรักลงตัว แต่อย่าเครียดสะสม', 'เม.ย. · ส.ค. · ก.ย.', 'ก.พ. · มี.ค. · มิ.ย.'),
    ('pisces', 'มีน', '15 มี.ค. – 13 เม.ย.', 3, 2, 4, 4, 1.5, 'เงินดี รักดี แต่ต้องระวังอุบัติเหตุ', 'ก.พ. · พ.ค. · มิ.ย.', 'ก.ค.'),
]


def stars(n, cls='st'):
    full = int(n)
    s = '★' * full + ('<span class="half">★</span>' if n - full else '') + '<span class="off">★</span>' * (5 - full - (1 if n - full else 0))
    return f'<span class="{cls}">{s}</span>'


def bar(label, n, text):
    warn = n < 2.5
    tag = '<b class="warn">ระวัง</b>' if warn else ''
    return (f'<div class="row{" bad" if warn else ""}"><div class="h"><span class="lab">{label}</span>{stars(n, "st sm")}{tag}</div>'
            f'<div class="p">{html.escape(text)}</div></div>')


def page(s, bg='bg45.jpg', char=None):
    key, name, born, total, work, money, love, health, hook, good, bad = s
    char = char or f'{key}.png'
    pr = PRED[name]
    months = f'<div class="m"><b>เดือนปัง</b> {good}</div>'
    months += f'<div class="m bad"><b>เดือนระวัง</b> {bad}</div>' if bad else '<div class="m"><b>เดือนระวัง</b> ไม่มี</div>'
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;position:relative;font-family:Thonburi;color:#24160B}}
.bg{{position:absolute;inset:0;background:url({bg}) center/cover}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(20,10,0,.78) 0%,rgba(20,10,0,.25) 26%,rgba(20,10,0,.1) 45%,rgba(20,10,0,.55) 62%,rgba(12,6,0,.9) 100%)}}
.glow{{position:absolute;left:50%;top:395px;width:460px;height:340px;transform:translate(-50%,-50%);background:radial-gradient(closest-side,rgba(255,214,120,.85),rgba(255,190,80,.35) 55%,transparent)}}
.char{{position:absolute;left:50%;top:392px;height:255px;transform:translate(-50%,-50%);filter:drop-shadow(0 12px 18px rgba(0,0,0,.45))}}
.gold{{background:linear-gradient(180deg,#FFF6C8 0%,#F4D27A 35%,#C8922A 60%,#FFE7A0 80%,#B57A1E 100%);-webkit-background-clip:text;color:transparent;
  filter:drop-shadow(0 3px 0 #4A2A05) drop-shadow(0 6px 10px rgba(0,0,0,.7))}}
.top{{position:absolute;top:26px;width:100%;text-align:center}}
.year{{font-family:Taviraj;font-weight:600;font-size:46px;letter-spacing:2px}}
.sign{{font-family:Taviraj;font-weight:700;font-size:100px;line-height:1.05}}
.born{{font-size:28px;color:#FFE9B0;text-shadow:0 2px 6px #000;margin-top:4px}}
.total{{position:absolute;top:512px;width:100%;text-align:center;font-size:46px;letter-spacing:6px}}
.total .st{{color:#FFD45A;text-shadow:0 0 14px rgba(255,200,60,.9),0 3px 0 #5A3305}}
.total .off{{color:rgba(255,255,255,.28);text-shadow:none}}
.total .half{{background:linear-gradient(90deg,#FFD45A 50%,rgba(255,255,255,.28) 50%);-webkit-background-clip:text;color:transparent}}
.scroll{{position:absolute;left:12px;top:568px;width:1056px;height:720px;background:url(scroll.png) center/100% 100% no-repeat}}
.in{{position:absolute;left:160px;right:160px;top:138px;bottom:112px;display:flex;flex-direction:column;justify-content:space-between}}
.hook{{font-family:Taviraj;font-weight:700;font-size:40px;text-align:center;color:#7C4F08;line-height:1.15}}
.row .h{{display:flex;align-items:center;gap:14px;font-size:31px;font-weight:bold}}
.row .p{{font-size:27px;line-height:1.3;padding-left:4px;color:#3A2610}}
.row.bad .p{{color:#8A1C22}}
.lab{{width:112px}}
.track{{flex:1;height:22px;border-radius:11px;background:rgba(124,79,8,.18);border:2px solid rgba(124,79,8,.55);overflow:hidden}}
.fill{{display:block;height:100%;background:linear-gradient(90deg,#B57A1E,#F4D27A)}}
.fill.bad{{background:linear-gradient(90deg,#7A1218,#C8383F)}}
.st.sm{{font-size:26px;color:#B57A1E;letter-spacing:1px}}
.st.sm .off{{color:rgba(124,79,8,.25)}}
.st.sm .half{{background:linear-gradient(90deg,#B57A1E 50%,rgba(124,79,8,.25) 50%);-webkit-background-clip:text;color:transparent}}
.warn{{font-size:24px;color:#fff;background:#A3242B;border-radius:8px;padding:0 10px;margin-left:-6px}}
.months{{display:flex;justify-content:space-between;font-size:25px;border-top:2px solid rgba(124,79,8,.35);padding-top:10px}}
.m b{{color:#7C4F08}} .m.bad b{{color:#A3242B}}
.logo{{position:absolute;right:30px;bottom:14px;height:92px}}
.note{{position:absolute;left:30px;bottom:24px;font-size:20px;color:rgba(255,233,176,.75)}}
</style></head><body>
<div class="bg"></div><div class="shade"></div><div class="glow"></div>
<img class="char" src="{char}">
<div class="top"><div class="year gold">ดวงปี 2570</div><div class="sign gold">ราศี{name}</div><div class="born">เกิด {born}</div></div>
<div class="total">{stars(total)}</div>
<div class="scroll"><div class="in">
  <div class="hook">“{html.escape(hook)}”</div>
  {bar('การงาน', work, pr[0])}{bar('การเงิน', money, pr[1])}{bar('ความรัก', love, pr[2])}{bar('สุขภาพ', health, pr[3])}
  <div class="months">{months}</div>
</div></div>
<div class="note">โปรดใช้วิจารณญาณในการรับชม</div>
</body></html>'''


def render(s):
    os.makedirs(OUT, exist_ok=True)
    f = os.path.join(WORK, f'_{s[0]}.html')
    open(f, 'w', encoding='utf-8').write(theme_emblem.page(s, PRED[s[1]]) if THEME == 'emblem' else
                                         theme_night.page(s, PRED[s[1]], s[0] + '.png') if THEME == 'night' else page(s))
    dest = os.path.join(OUT, f'ดวงปี2570_{s[1]}.png')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                    f'--window-size={W},{H}', f'--screenshot={dest}', '--virtual-time-budget=3000', 'file://' + f],
                   check=True, capture_output=True)
    print('>', dest)


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'ตุลย์'
    todo = [s for s in SIGNS if arg == 'all' and (THEME != 'scroll' or os.path.exists(os.path.join(WORK, s[0] + '.png'))) or s[1] == arg]
    if not todo:
        sys.exit('ไม่พบราศี ' + arg)
    for s in todo:
        render(s)
