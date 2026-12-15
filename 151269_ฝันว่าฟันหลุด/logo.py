"""โลโก้ชื่อตอน (แม่แบบ Dream Content/Asset/dream_title_transparent.png) — เปลี่ยนชื่อตามตอนด้วย GPT Image 2 edit (~$0.06)

python _ทดลอง/ฝันเห็นงู_3D/logo.py "ฝันว่าโดนงูกัด..." "ลางร้าย หรือ โชคหล่นใส่?" [--yes]
ผล: Edit/logo/title_<n>.png (พื้นใส) + title_<n>_raw.png (พื้นเขียวจากโมเดล) · เลขถัดไปทุกครั้ง เลือกรอบที่สวยที่สุด
ตรวจตัวสะกดไทยเองทุกครั้ง: โมเดลวาดตัวอักษรไทยพลาดได้
"""
import argparse, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen as G  # noqa: E402  (F = fal_image, USD)
F = G.F

TEMPLATE = r'C:\Users\snoyk\OneDrive\Documents\Dream Content\Asset\dream_title_transparent.png'
OUTD = os.path.join(HERE, 'Edit', 'logo')


def flat_template(dst):
    """แม่แบบพื้นใส → วางบนพื้นเขียวล้วน (โมเดลรับภาพใสไม่ดี และเราลบเขียวออกทีหลังได้ง่าย)"""
    from PIL import Image
    im = Image.open(TEMPLATE).convert('RGBA')
    bg = Image.new('RGBA', im.size, (0, 177, 64, 255))
    bg.alpha_composite(im)
    bg.convert('RGB').save(dst)


def key_green(src, dst):
    """ลบพื้นเขียวออก: ใสตามระยะห่างจากสีเขียว + ลดเขียวที่ขอบ (despill)"""
    import numpy as np
    from PIL import Image
    a = np.array(Image.open(src).convert('RGB')).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    green = g - np.maximum(r, b)                      # เขียวเด่นแค่ไหน
    alpha = np.clip(1 - (green - 25) / 60, 0, 1)      # >85 = พื้นล้วน, <25 = ทึบ
    g2 = np.minimum(g, np.maximum(r, b) + 10)         # despill
    out = np.dstack([r, np.where(alpha < 1, g2, g), b, alpha * 255]).astype(np.uint8)
    img = Image.fromarray(out, 'RGBA')
    img = img.crop(img.getbbox())
    img.save(dst)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('line1')
    ap.add_argument('line2')
    ap.add_argument('--yes', action='store_true')
    a = ap.parse_args()
    os.makedirs(OUTD, exist_ok=True)
    n = 1
    while os.path.exists(os.path.join(OUTD, f'title_{n:02d}.png')):
        n += 1
    ref = os.path.join(OUTD, '_template_green.png')
    flat_template(ref)
    prompt = (
        'Edit this Thai title logo. Keep EVERYTHING about the design exactly the same: the same Thai calligraphic italic '
        'lettering style, the same polished 3D gold bevel with dark brown edge, the silver second-line words, the gold lotus '
        'ornaments above and below, the same layout, size, proportions and the flat solid green background. '
        f'Change ONLY the wording. First line, large gold: "{a.line1}". '
        f'Second line: "{a.line2}" — keep the existing second-line style (silver word, small silver word, gold words). '
        'Spell the Thai text exactly as given, every vowel and tone mark in the right place. No other text, no extra marks.')
    print(f'จะส่ง 1 ภาพ ประมาณ ${G.USD:.2f}: โลโก้ "{a.line1}" / "{a.line2}"')
    if not a.yes and input('ยืนยันส่ง? (y/n) ').strip().lower() != 'y':
        return
    key = F.api_key()
    raw = os.path.join(OUTD, f'title_{n:02d}_raw.png')
    item = {'name': f'title_{n:02d}', 'prompt': 'FNML06 title logo. ' + prompt, 'refs': [ref], 'dest': raw,
            'size': {'width': 1632, 'height': 752}}
    G.OUT = OUTD
    G.collect(G.submit([item], key), key)
    if not os.path.exists(raw):
        sys.exit('! ไม่ได้ภาพ')
    out = os.path.join(OUTD, f'title_{n:02d}.png')
    key_green(raw, out)
    print(f'✓ {out}')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    main()
