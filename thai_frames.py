"""ฝันเห็นงู 3D — กรอบการ์ดลายไทย (ลายรดน้ำ ทองบนพื้นรัก) เจนครั้งเดียวด้วย GPT Image 2 ผ่าน fal (~$0.06/แผ่น)

python thai_frames.py [--only warn,luck,num] [--yes]
ผล: Edit/cards/frame_<ชื่อ>.png (กรอบเปล่า ไม่มีตัวหนังสือ) · มีแล้วไม่ส่งซ้ำ (ลบไฟล์ก่อนถ้าจะเจนใหม่)
cards.py วางข้อความไทยทับกรอบเหล่านี้
"""
import argparse, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen as G  # noqa: E402  (submit, collect, F, USD)

OUTD = os.path.join(HERE, 'Edit', 'cards')

BASE = ('A single ornamental Thai panel in the traditional Lai Rod Nam style (real gold leaf stencilled on lacquer, like an old Thai '
        'manuscript cabinet), seen perfectly flat and straight-on, the panel filling the whole image edge to edge with no background. '
        'BORDER: a rich continuous band of gold Kanok flame scrollwork about one tenth of the width all around, framed by thin double gold '
        'lines; a gold Prachamyam four-petal flower motif at each of the four corners; a small pointed Thai gable crest of gold flame '
        'ornament rising at the centre of the top border. CENTRE: {centre}, smooth and completely empty, reserved for text added later, '
        'with only a very faint gold Kanok tracery near the inner edge. Symmetric, crisp, high detail, subtle gold sheen and slight '
        'aged lacquer texture. Flat graphic design, no perspective, no drop shadow, no frame outside the panel. '
        'No text, no letters, no numbers, no Thai script, no figures, no people, no animals, no Buddha images.')
JOBS = {
    'warn': {'centre': 'deep vermilion-red Thai lacquer (chad) darkening to dark crimson toward the edges', 'size': {'width': 1536, 'height': 1024}},
    'luck': {'centre': 'deep glossy black lacquer with a faint warm purple glow in the middle', 'size': {'width': 1536, 'height': 1024}},
    'num':  {'centre': 'deep glossy black lacquer with soft golden radiant rays fanning out from the centre', 'size': {'width': 1024, 'height': 1024}},
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='')
    ap.add_argument('--yes', action='store_true')
    a = ap.parse_args()
    only = {x for x in a.only.split(',') if x}
    os.makedirs(OUTD, exist_ok=True)
    items = []
    for n, j in JOBS.items():
        dest = os.path.join(OUTD, f'frame_{n}.png')
        if (only and n not in only) or os.path.exists(dest):
            continue
        items.append({'name': n, 'prompt': 'FS3D card frame. ' + BASE.format(centre=j['centre']), 'refs': [], 'dest': dest, 'size': j['size']})
    if not items:
        print('= กรอบครบแล้ว')
        return
    print(f'จะส่ง {len(items)} ภาพ ประมาณ ${len(items) * G.USD:.2f}: {", ".join(i["name"] for i in items)}')
    if not a.yes and input('ยืนยันส่ง? (y/n) ').strip().lower() != 'y':
        return
    key = G.F.api_key()
    G.OUT = OUTD
    G.collect(G.submit(items, key), key)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    main()
