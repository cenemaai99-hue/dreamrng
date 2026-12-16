"""ฝันนี้มีเลข EP06 ฟันหลุด — สร้างภาพตัวละครและสตอรีบอร์ดด้วย GPT Image 2 ผ่าน fal (ใช้ key และบัญชี ledger เดิมของ VDE)

รันจาก Dream Content:
  python 151269_ฝันว่าฟันหลุด/gen.py chars          # ขั้น 1: ชีตใหม่ 3 แผ่น (เพื่อนเก่า ลานวัด เรือนไทย ~$0.18)
  python 151269_ฝันว่าฟันหลุด/gen.py board          # ขั้น 2: สตอรีบอร์ด 9 ช็อต แนบชีตจากขั้น 1 (~$0.54)
  python 151269_ฝันว่าฟันหลุด/gen.py board --only S04,S05   # ทำใหม่เฉพาะบางช็อต (ลบไฟล์ใน out/ ก่อน)
  เพิ่ม --dry-run เพื่อดูว่าจะส่งอะไรโดยไม่เสียเงิน · --yes เพื่อข้ามการยืนยัน

ภาพที่มีอยู่แล้วใน out/ จะไม่ถูกส่งซ้ำ จึงรันซ้ำได้โดยไม่เสียเงินซ้ำ
ผลลัพธ์: out/*.png และ board.html (เปิดดูภาพทั้งหมดในหน้าเดียว)
"""
import argparse, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
VDE = os.environ.get('VDE_ROOT') or next((p for p in [os.path.expanduser('~/Desktop/ที่เก็บ/VisualDramaEngine_Codex')] if os.path.isdir(p)), r'C:\Users\snoyk\OneDrive\Documents\VisualDramaEngine_Codex')   # เครื่องมือ fal/xAI/ElevenLabs/ledger/sfx เท่านั้น · งานทั้งหมดอยู่ในโฟลเดอร์นี้ (Dream Content)
ROOT = VDE
sys.path.insert(0, os.path.join(ROOT, '.claude', 'skills', 'vde-episode', 'scripts'))
os.chdir(ROOT)
import fal_image as F  # noqa: E402  (api_key, http, download, ref_data_uri, ledger)

OUT = os.path.join(HERE, 'out')
PROMPTS = os.path.join(HERE, 'prompts')
USD = 0.06
SHEET_SIZE = {'width': 1920, 'height': 1080}
FRAME_SIZE = {'width': 1080, 'height': 1920}
# ชีตของตอนนี้ (ชื่อ: ภาพอ้างอิงที่แนบตอนเจนชีต) · C01_Jan_CS (แม่จันทร์ชุดอยุธยา) มีใน out/ แล้ว ไม่เจนใหม่
CHAR_REFS = {'C01_Jan_CS': [],                           # แม่จันทร์ สไบแดงชาด ผ้านุ่งม่วง (มีแล้ว = ข้าม)
             'C03_Friend_CS': [],                        # เพื่อนเก่า หญิงวัยเดียวกัน (ไม่แนบชีตแม่จันทร์ กันหน้าซ้ำ)
             'L05_TempleFair_LS': [],                    # ลานวัดงานบุญยามค่ำ + จานขนมชั้นบนเสื่อ (P06) + ถุงเงินผ้าไหม (P07)
             'L01_House_LS': []}                         # เรือนไทย: ห้องนอนในมุ้ง+ประทีป (P02) / บันไดหน้าเรือนยามเช้า + ปิ่นโตทองเหลือง (P13)
CHARS = list(CHAR_REFS)
REF_FILE = {'J': 'C01_Jan_CS', 'F': 'C03_Friend_CS', 'T': 'L05_TempleFair_LS', 'H': 'L01_House_LS', 'G': '_LOGO_ref'}   # G = โลโก้ลูกค้า (เจนลงป้ายในฉาก)
SHOT_REFS = json.load(open(os.path.join(HERE, 'refs.json'), encoding='utf-8'))


def jobs(phase, only):
    names = CHARS if phase == 'chars' else sorted(SHOT_REFS)
    out = []
    for n in names:
        if only and n not in only:
            continue
        dest = os.path.join(OUT, n + '.png')
        if os.path.exists(dest):
            print(f'= {n}: มีภาพแล้ว ข้าม')
            continue
        refs = ([os.path.join(OUT, r + '.png') for r in CHAR_REFS[n]] if phase == 'chars'
                else [os.path.join(OUT, REF_FILE[r] + '.png') for r in SHOT_REFS[n]])
        miss = [r for r in refs if not os.path.exists(r)]
        if miss:
            sys.exit(f'{n}: ยังไม่มีภาพตัวละคร {", ".join(os.path.basename(m) for m in miss)} — รัน chars ก่อน')
        prompt = open(os.path.join(PROMPTS, n + '.txt'), encoding='utf-8').read()
        out.append({'name': n, 'prompt': prompt, 'refs': refs, 'dest': dest,
                    'size': SHEET_SIZE if phase == 'chars' else FRAME_SIZE})
    return out


def submit(items, key):
    sent = []
    for it in items:
        body = {'prompt': it['prompt'], 'image_size': it['size'], 'quality': 'medium',
                'num_images': 1, 'output_format': 'png'}
        endpoint = F.TEXT
        if it['refs']:
            endpoint = F.EDIT
            body['image_urls'] = [F.ref_data_uri(r) for r in it['refs']]
        try:
            r = F.http('POST', f'https://queue.fal.run/{endpoint}', key, body)
        except RuntimeError as e:
            print(f'! {it["name"]}: ส่งไม่สำเร็จ {e}')
            if '401' in str(e) or '403' in str(e) or 'balance' in str(e).lower():
                break
            continue
        print(f'> {it["name"]}: ส่งแล้ว')
        sent.append({**it, 'status_url': r['status_url'], 'response_url': r['response_url']})
    return sent


def collect(sent, key, wait=900):
    deadline = time.time() + wait
    pending = list(sent)
    while pending and time.time() < deadline:
        left = []
        for j in pending:
            try:
                s = F.http('GET', j['status_url'], key)
                if s.get('status') != 'COMPLETED':
                    left.append(j)
                    continue
                res = F.http('GET', j['response_url'], key)
                os.makedirs(OUT, exist_ok=True)
                F.download(res['images'][0]['url'], j['dest'])
                print(f'✓ {j["name"]}: {os.path.relpath(j["dest"], HERE)}')
            except Exception as e:  # noqa: BLE001
                print(f'! {j["name"]}: ล้มเหลว {str(e)[:300]}')
        pending = left
        if pending:
            time.sleep(10)
    for j in pending:
        print(f'… {j["name"]}: ยังไม่เสร็จ — รันคำสั่งเดิมอีกครั้งภายหลังจะส่งใหม่เฉพาะภาพที่ยังไม่มี')


def board_html():
    rows = []
    for title, names in (('ตัวละคร', CHARS), ('สตอรีบอร์ด', sorted(SHOT_REFS))):
        cells = ''.join(f'<figure><img src="out/{n}.png" alt="{n}"><figcaption>{n}</figcaption></figure>'
                        for n in names if os.path.exists(os.path.join(OUT, n + '.png')))
        rows.append(f'<h2>{title}</h2><div class="g {"w" if title == "ตัวละคร" else ""}">{cells}</div>')
    html = ('<!doctype html><meta charset="utf-8"><title>ฝันว่าฟันหลุด</title><style>'
            'body{font-family:sans-serif;background:#15112B;color:#F5EEDD;margin:24px}'
            '.g{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.g.w{grid-template-columns:repeat(2,1fr)}'
            'img{width:100%;border-radius:8px}figcaption{font-size:13px;opacity:.7}</style>'
            '<h1>ฝันว่าฟันหลุด — ตัวละครและสตอรีบอร์ด</h1>' + ''.join(rows))
    open(os.path.join(HERE, 'board.html'), 'w', encoding='utf-8').write(html)
    print(f'หน้าดูภาพ: {os.path.relpath(os.path.join(HERE, "board.html"), HERE)}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('phase', choices=['chars', 'board'])
    ap.add_argument('--only', default='')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--yes', action='store_true')
    a = ap.parse_args()
    only = {x.strip() for x in a.only.split(',') if x.strip()}
    items = jobs(a.phase, only)
    if not items:
        board_html()
        return
    est = len(items) * USD
    print(f'จะส่ง {len(items)} ภาพ ประมาณ ${est:.2f}: {", ".join(i["name"] for i in items)}')
    if a.dry_run:
        return
    if not a.yes and input('ยืนยันส่ง? (y/n) ').strip().lower() != 'y':
        return
    key = F.api_key()
    collect(submit(items, key), key)
    board_html()


if __name__ == '__main__':
    main()
