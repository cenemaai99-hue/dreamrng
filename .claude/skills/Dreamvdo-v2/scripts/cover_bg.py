"""ภาพพื้นปกของตอน (9:16) จาก <ตอน>/prompts/COVER.txt ด้วย GPT Image 2 ผ่าน gen.py ของตอน (~$0.06 ต่อภาพ)

python cover_bg.py <โฟลเดอร์ตอน> --refs WLO [--dry-run] [--yes]
  --refs = ตัวอักษรใน REF_FILE ของ gen.py ตอนนั้น (เช่น W=ตัวเอกชุดในฝัน L=สถานที่ O=ตัวละคร/พร็อพ) ตามลำดับ Image 1, 2, 3 ใน prompt
ผล: <ตอน>/out/COVER.png · มีแล้ว → COVER_02.png, COVER_03.png …
"""
import argparse, os, sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ep')
    ap.add_argument('--refs', default='')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--yes', action='store_true')
    a = ap.parse_args()
    ep = os.path.abspath(a.ep)
    sys.path.insert(0, ep)
    import gen as G  # noqa: E402  (gen.py ของตอน: chdir ไป VDE, F = fal_image)
    prompt_f = os.path.join(ep, 'prompts', 'COVER.txt')
    if not os.path.exists(prompt_f):
        sys.exit(f'! ยังไม่มี {prompt_f}')
    refs = [os.path.join(G.OUT, G.REF_FILE[r] + '.png') for r in a.refs]
    miss = [r for r in refs if not os.path.exists(r)]
    if miss:
        sys.exit('! ไม่มีภาพอ้างอิง: ' + ', '.join(os.path.basename(m) for m in miss))
    dest, n = os.path.join(G.OUT, 'COVER.png'), 1
    while os.path.exists(dest):
        n += 1
        dest = os.path.join(G.OUT, f'COVER_{n:02d}.png')
    print(f'จะส่ง 1 ภาพ ประมาณ ${G.USD:.2f}: {os.path.relpath(dest, ep)} · อ้างอิง {", ".join(os.path.basename(r) for r in refs) or "-"}')
    if a.dry_run:
        return
    if not a.yes and input('ยืนยันส่ง? (y/n) ').strip().lower() != 'y':
        return
    item = {'name': os.path.splitext(os.path.basename(dest))[0], 'prompt': open(prompt_f, encoding='utf-8').read(),
            'refs': refs, 'dest': dest, 'size': G.FRAME_SIZE}
    key = G.F.api_key()
    G.collect(G.submit([item], key), key)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    main()
