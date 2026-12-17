"""ฝันนี้มีเลข — อัดเสียงบรรยายของผู้ฝันทีละช็อตด้วย elevenlabs.py tts ของ VDE แล้ววัดความยาว

รันจาก Dream Content:
  python 161269_ฝันว่าโดนหมากัด/voice.py                 # ทุกช็อตที่ยังไม่มีไฟล์เสียง
  python 161269_ฝันว่าโดนหมากัด/voice.py --only S07,S08  # ทำใหม่เฉพาะบางช็อต (ไฟล์เดิมถูกเก็บเป็น _old)
  python 161269_ฝันว่าโดนหมากัด/voice.py --dry-run       # ดูบทและจำนวนตัวอักษรโดยไม่อัด
บทอยู่ใน narration.json (แก้บทได้ที่นั่น) · ผล: เสียง/บรรยาย/S01.mp3 … + durations.json + บรรยาย_รวม.mp3
"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VDE = os.environ.get('VDE_ROOT') or next((p for p in [os.path.expanduser('~/Desktop/ที่เก็บ/VisualDramaEngine_Codex')] if os.path.isdir(p)), r'C:\Users\snoyk\OneDrive\Documents\VisualDramaEngine_Codex')   # เครื่องมือ fal/xAI/ElevenLabs/ledger/sfx เท่านั้น · งานทั้งหมดอยู่ในโฟลเดอร์นี้ (Dream Content)
ROOT = VDE
os.chdir(ROOT)
EL = os.path.join(ROOT, '.claude', 'skills', 'vde-edit', 'scripts', 'elevenlabs.py')
OUT = os.path.join(HERE, 'เสียง', 'บรรยาย')
VOICE = 'kp2WxAx3qaZtiS2MR5iY'   # นักเล่าชาย (ชายวัย 30 เสียงกลาง ไม่ทุ้ม · Voice Design รอบ04/preview_1 · เสียงชายมาตรฐาน 17 ธ.ค.) · เสียงชายเดิม Kirin = uI1epevl1X6hqrxEciKt
SPEEDS = {'kp2WxAx3qaZtiS2MR5iY': 0.9}   # เสียงที่ต้องปรับความเร็วหลังอัด (นักเล่าชายพูดเร็ว: ผู้ใช้เลือกช้าลง 90%)
SPEED = SPEEDS.get(VOICE, 1.0)
TRIES = 3      # ElevenLabs v3 บางครั้งตัดท้ายประโยค: ตรวจว่าท้ายไฟล์เงียบ ไม่งั้นอัดใหม่


def dur(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                       capture_output=True, text=True)
    return round(float(r.stdout.strip()), 2) if r.stdout.strip() else None


def pcm(p):
    import numpy as np
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(float) / 32768


def speech_end(p, floor_db=-38):
    """วินาทีที่เสียงพูดจบจริง (ช่วง 50 ms สุดท้ายที่ดังกว่า floor)"""
    import numpy as np
    a, w = pcm(p), 800
    db = [20 * np.log10(np.sqrt((a[i:i + w] ** 2).mean()) + 1e-9) for i in range(0, len(a) - w, w)]
    loud = [i for i, d in enumerate(db) if d > floor_db]
    return ((loud[-1] + 1) * 0.05 if loud else 0), len(a) / 16000


def tail_silent(p):
    end, total = speech_end(p)
    return total - end >= 0.15          # มีช่วงเงียบท้ายไฟล์ = พูดจบครบ


def trim_tail(p, keep=0.25):
    """ตัดความเงียบท้ายที่ยาวเกิน (เหลือ 0.25 วิ) ให้จังหวะตัดต่อแน่น"""
    end, total = speech_end(p)
    if total - end > keep + 0.1:
        tmp = p.replace('.mp3', '_t.mp3')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-t', f'{end + keep:.2f}', '-af', f'afade=t=out:st={end:.2f}:d={keep}',
                        '-c:a', 'libmp3lame', '-q:a', '2', tmp], check=True)
        os.replace(tmp, p)


def slow_down(p, speed=SPEED):
    """ปรับความเร็วพูด (atempo ไม่เปลี่ยนระดับเสียง)"""
    if abs(speed - 1) < 0.001:
        return
    tmp = p.replace('.mp3', '_s.mp3')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-af', f'atempo={speed}', '-c:a', 'libmp3lame', '-q:a', '2', tmp], check=True)
    os.replace(tmp, p)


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
        total += len(text.replace('||', ''))
        print(f'{sid} ({len(text)} ตัวอักษร): {text}')
        if a.dry_run:
            continue
        if os.path.exists(dest):
            os.replace(dest, dest.replace('.mp3', '_old.mp3'))
        parts = [x.strip() for x in text.split('||')]     # บทยาว: แบ่งอัดเป็นท่อนด้วย || แล้วต่อกัน (กันโมเดลตัดท้าย)
        tag = parts[0][:parts[0].index(']') + 1] if parts[0].startswith('[') else ''
        files = []
        for j, part in enumerate(parts):
            pdest = dest if len(parts) == 1 else dest.replace('.mp3', f'_p{j}.mp3')
            say0 = part if j == 0 or part.startswith('[') else f'{tag} {part}'
            for k in range(TRIES):
                say = say0 + (' ...' if k == 0 else ' ... ...')   # ช่วงหายใจท้ายประโยค จะได้ไม่ตัดคำสุดท้าย
                r = subprocess.run([sys.executable, EL, 'tts', VOICE, say, '--out', pdest, '--stability', a.stability])
                if r.returncode:
                    sys.exit(f'! {sid}: อัดเสียงไม่สำเร็จ')
                if tail_silent(pdest):
                    break
                print(f"~ {sid}: ท้ายเสียงยังดังอยู่ (อาจถูกตัดคำ)" + (f" อัดใหม่ รอบ {k + 2}" if k + 1 < TRIES else ""))
            else:
                print(f'! {sid}: อัด {TRIES} รอบแล้วท้ายเสียงยังไม่เงียบ ต้องฟังเอง')
            trim_tail(pdest)
            slow_down(pdest)
            files.append(pdest)
        t, marks = 0.0, []                    # เวลาเริ่มของแต่ละท่อน || ในไฟล์รวม → edit.py ให้ข้อคัมภีร์ขึ้นตรงเสียง (ผู้ใช้สั่ง 16 ธ.ค.)
        for f, part in zip(files, parts):
            marks.append({'start': round(t, 3), 'text': part}); t += dur(f)
        json.dump(marks, open(dest.replace('.mp3', '.parts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        if len(files) > 1:
            lst = dest + '.txt'
            open(lst, 'w', encoding='utf-8').write(''.join(f"file '{f}'\n" for f in files))
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c:a', 'libmp3lame', '-q:a', '2', dest], check=True)
            for f in files + [lst]:
                os.remove(f)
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
