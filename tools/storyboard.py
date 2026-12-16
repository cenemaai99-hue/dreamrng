"""ฝันนี้มีเลข — สตอรี่บอร์ดรายช็อตที่มี ภาพ + เวลา + ฉาก + Action + บทพากย์ + บนจอ (ผู้ใช้สั่ง 15 ธ.ค. 2569)

python "C:/Users/snoyk/OneDrive/Documents/Dream Content/tools/storyboard.py" <โฟลเดอร์ตอน>

อ่าน <ตอน>/storyboard.json + narration.json + out/*.png → เขียน storyboard.html และ storyboard_sheet.jpg (Chrome headless ไม่เสียเงิน)
storyboard.json = {"title": "...", "shots": [{"shot", "img", "nar", "time", "scene", "action", "screen", "sound"?}]}
  img  = ชื่อภาพใน out/ (ไม่ใส่ .png) · ช็อตที่ใช้ภาพซ้ำ/เบลอใส่ชื่อภาพเดิม แล้วบอกใน screen
  nar  = key ใน narration.json (ไม่ใส่ = ไม่มีเสียงพากย์) · แท็กอารมณ์ [..] และ || ถูกตัดออกตอนแสดง
  action = สิ่งที่ตัวละคร/กล้องทำตลอดช็อต (ใช้เป็นต้นทางของ prompts_video ACTION)
"""
import html, json, os, re, subprocess, sys

CHROME = next((p for p in ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', r'C:\Program Files\Google\Chrome\Application\chrome.exe'] if os.path.exists(p)), '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
KIT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'kit')
u = lambda p: 'file:///' + os.path.abspath(p).replace('\\', '/')
WIDTH, CARD_H, HEAD_H = 1500, 650, 150


def clean(t):
    return re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', t).replace('||', ' ')).strip()


def build(ep_dir):
    ep_dir = os.path.abspath(ep_dir)
    sb = json.load(open(os.path.join(ep_dir, 'storyboard.json'), encoding='utf-8'))
    nar = json.load(open(os.path.join(ep_dir, 'narration.json'), encoding='utf-8'))
    e = html.escape
    cards = []
    for s in sb['shots']:
        img = os.path.join(ep_dir, 'out', s['img'] + '.png')
        pic = f'<img src="{u(img)}">' if os.path.exists(img) else '<div class="miss">ยังไม่มีภาพ</div>'
        vo = clean(nar.get(s.get('nar', ''), '')) or '— ไม่มีเสียงพากย์ —'
        rows = [('ฉาก', s.get('scene', '')), ('Action', s.get('action', '')),
                ('บทพากย์', vo), ('บนจอ', s.get('screen', '') or '—')]
        if s.get('sound'):
            rows.append(('เสียง', s['sound']))
        body = ''.join(f'<dt>{k}</dt><dd class="{ "vo" if k == "บทพากย์" else "" }">{e(v)}</dd>' for k, v in rows)
        cards.append(f'<section><div class="pic">{pic}</div><div class="txt"><h2>{e(s["shot"])}'
                     f'<span>{e(s.get("time", ""))}</span><small>ภาพ {e(s["img"])}</small></h2><dl>{body}</dl></div></section>')
    rows_n = (len(cards) + 1) // 2
    height = HEAD_H + rows_n * (CARD_H + 20) + 20
    page = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>{e(sb["title"])}</title><style>
@font-face{{font-family:KS;src:url("{u(os.path.join(KIT, 'fonts', 'Kanit-SemiBold.ttf'))}")}}
body{{margin:0;width:{WIDTH}px;background:#15112B;color:#F5EEDD;font:20px/1.45 KS,sans-serif}}
header{{height:{HEAD_H - 30}px;padding:24px 28px 0}} h1{{margin:0;font-size:38px;color:#D9B45F}} header p{{margin:6px 0 0;opacity:.75}}
main{{display:grid;grid-template-columns:1fr 1fr;gap:20px;padding:0 20px 20px}}
section{{display:flex;gap:18px;height:{CARD_H}px;background:#211a3d;border:1px solid #3b3166;border-radius:14px;padding:14px;box-sizing:border-box}}
.pic img,.miss{{width:298px;height:530px;object-fit:cover;border-radius:8px;display:block}} .miss{{background:#333;display:flex;align-items:center;justify-content:center}}
.txt{{flex:1;min-width:0;overflow:hidden}} h2{{margin:0 0 8px;font-size:30px;color:#D9B45F}}
h2 span{{font-size:18px;color:#F5EEDD;margin-left:12px;opacity:.8}} h2 small{{float:right;font-size:14px;opacity:.5;margin-top:10px}}
dl{{margin:0}} dt{{font-size:15px;color:#D9B45F;margin-top:8px;letter-spacing:.5px}} dd{{margin:2px 0 0;font-size:18px}}
dd.vo{{background:#2d2450;border-left:4px solid #A3242B;padding:6px 10px;border-radius:4px;font-size:19px}}
</style></head><body><header><h1>{e(sb["title"])}</h1><p>สตอรี่บอร์ดรายช็อต · {len(cards)} ช่วง · ภาพ + Action + บทพากย์ + ข้อความบนจอ</p></header>
<main>{"".join(cards)}</main></body></html>'''
    hp = os.path.join(ep_dir, 'storyboard.html')
    open(hp, 'w', encoding='utf-8').write(page)
    jp = os.path.join(ep_dir, 'storyboard_sheet.jpg')
    png = jp[:-4] + '.png'
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                    '--allow-file-access-from-files', f'--window-size={WIDTH},{height}', '--virtual-time-budget=4000',
                    f'--screenshot={png}', u(hp)], capture_output=True)
    if not os.path.exists(png):
        sys.exit('! ทำแผ่นสตอรี่บอร์ดไม่สำเร็จ (Chrome)')
    from PIL import Image
    Image.open(png).convert('RGB').save(jp, quality=88)
    os.remove(png)
    return jp, len(cards)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    p, n = build(sys.argv[1])
    print(f'แผ่นสตอรี่บอร์ด {n} ช่วง: {p}')
