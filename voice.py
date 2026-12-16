"""ฝันเห็นงู 3D — อัดเสียงบรรยายของมุกทีละช็อตด้วย elevenlabs.py tts ของ VDE แล้ววัดความยาว

รันจากโฟลเดอร์ Dream Content:
  python voice.py                 # ทุกช็อตที่ยังไม่มีไฟล์เสียง
  python voice.py --only S07,S08  # ทำใหม่เฉพาะบางช็อต (ไฟล์เดิมถูกเก็บเป็น _old)
  python voice.py --dry-run       # ดูบทและจำนวนตัวอักษรโดยไม่อัด
บทอยู่ใน narration.json (แก้บทได้ที่นั่น) · ผล: เสียง/บรรยาย/S01.mp3 … + durations.json + บรรยาย_รวม.mp3
"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get('VDE_ROOT') or next((p for p in [os.path.expanduser('~/Desktop/ที่เก็บ/VisualDramaEngine_Codex')] if os.path.isdir(p)), r'C:\Users\snoyk\OneDrive\Documents\VisualDramaEngine_Codex')   # VDE: เครื่องมือ fal/xAI/ElevenLabs, sfx, ledger
os.chdir(ROOT)
EL = os.path.join(ROOT, '.claude', 'skills', 'vde-edit', 'scripts', 'elevenlabs.py')
OUT = os.path.join(HERE, 'เสียง', 'บรรยาย')
VOICE = 'มุก'


def dur(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                       capture_output=True, text=True)
    return round(float(r.stdout.strip()), 2) if r.stdout.strip() else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--stability', default='0.35')
    a = ap.parse_args()
    nar = json.load(open(os.path.join(HERE, 'narration.json'), encoding='utf-8'))
    only = {x.strip() for x in a.only.split(',') if x.strip()}
    os.makedirs(OUT, exist_ok=True)
    total = 0
    for sid, text in nar.items():
        dest = os.path.join(OUT, sid + '.mp3')
        if only and sid not in only:
            continue
        if os.path.exists(dest) and not only:
            continue
        total += len(text)
        print(f'{sid} ({len(text)} ตัวอักษร): {text}')
        if a.dry_run:
            continue
        if os.path.exists(dest):
            os.replace(dest, dest.replace('.mp3', '_old.mp3'))
        r = subprocess.run([sys.executable, EL, 'tts', VOICE, text, '--out', dest, '--stability', a.stability])
        if r.returncode:
            sys.exit(f'! {sid}: อัดเสียงไม่สำเร็จ')
    print(f'รวม {total} ตัวอักษร')
    if a.dry_run:
        return
    d = {sid: dur(os.path.join(OUT, sid + '.mp3')) for sid in nar if os.path.exists(os.path.join(OUT, sid + '.mp3'))}
    json.dump(d, open(os.path.join(HERE, 'durations.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    lst = os.path.join(OUT, '_list.txt')
    with open(lst, 'w', encoding='utf-8') as fh:
        for sid in nar:
            p = os.path.join(OUT, sid + '.mp3')
            if os.path.exists(p):
                fh.write(f"file '{p}'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c:a', 'libmp3lame', '-q:a', '2',
                    os.path.join(HERE, 'เสียง', 'บรรยาย_รวม.mp3')])
    print('ความยาวแต่ละช็อต (วินาที):', json.dumps(d, ensure_ascii=False))
    print(f'รวม {round(sum(v for v in d.values() if v), 1)} วิ · ฟังต่อกันทั้งเรื่องได้ที่ เสียง/บรรยาย_รวม.mp3')


if __name__ == '__main__':
    main()
