"""ฝันเห็นงู 3D — วิดีโอ Grok Imagine 1.5 Lite (720p) จากภาพสตอรีบอร์ด ผ่าน xai_video.py เดิมของ VDE

รันจาก Dream Content:
  python 151269_ฝันเห็นคนเสียชีวิต/vid.py all              # ทุกช็อตที่ยังไม่มีวิดีโอ (ส่งพร้อมกัน แล้วต่อด้วยช็อตที่ใช้เฟรมท้าย)
  python 151269_ฝันเห็นคนเสียชีวิต/vid.py S04 S10          # ทำใหม่เฉพาะช็อตที่ระบุ (ได้ take ถัดไป T02, T03 …)
  เพิ่ม --dry-run เพื่อดูราคาโดยไม่ส่ง · --yes เพื่อข้ามการยืนยัน
หัวไฟล์ prompts_video/<ช็อต>.txt:
  # วินาที: 5
  # ภาพตั้งต้น: S07        ← out/S07.png
  # ภาพตั้งต้น: last:S07a  ← เฟรมสุดท้ายของวิดีโอ S07a take ล่าสุด (ต่อเนื่องเป็นช็อตเดียวกัน)
ผลลัพธ์: out_video/<ช็อต>_T01.mp4
"""
import argparse, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
VDE = os.environ.get('VDE_ROOT') or next((p for p in [os.path.expanduser('~/Desktop/ที่เก็บ/VisualDramaEngine_Codex')] if os.path.isdir(p)), r'C:\Users\snoyk\OneDrive\Documents\VisualDramaEngine_Codex')   # เครื่องมือ fal/xAI/ElevenLabs/ledger/sfx เท่านั้น · งานทั้งหมดอยู่ในโฟลเดอร์นี้ (Dream Content)
ROOT = VDE
sys.path.insert(0, os.path.join(ROOT, '.claude', 'skills', 'vde-episode', 'scripts'))
os.chdir(ROOT)
import xai_video as X  # noqa: E402
import ledger           # noqa: E402

MODEL = X.CFG.get('model_lock', {}).get('video') or 'grok-imagine-video-1.5-lite'
USD_SEC = X.CFG.get('grok_usd_per_sec_lite', 0.032)
PV = os.path.join(HERE, 'prompts_video')
OV = os.path.join(HERE, 'out_video')


def takes(shot):
    return sorted(f for f in os.listdir(OV) if re.fullmatch(rf'{re.escape(shot)}_T\d\d\.mp4', f)) if os.path.isdir(OV) else []


def load(shot):
    lines = open(os.path.join(PV, shot + '.txt'), encoding='utf-8').read().splitlines()
    head = {}
    for l in lines:
        m = re.match(r'#\s*([^:]+):\s*(.+)', l)
        if m:
            head[m.group(1).strip()] = m.group(2).strip()
    prompt = '\n'.join(l for l in lines if not l.startswith('#')).strip()
    return int(head['วินาที']), head.get('ภาพตั้งต้น', shot), prompt


def start_image(src):
    if not src.startswith('last:'):
        return os.path.join(HERE, 'out', src + '.png')
    prev = src[5:]
    t = takes(prev)
    if not t:
        return None
    out = os.path.join(OV, '_frames', f'{prev}_last.png')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-sseof', '-0.1', '-i', os.path.join(OV, t[-1]),
                    '-frames:v', '1', '-update', '1', out], check=True)
    return out


def submit(shot, key):
    sec, src, prompt = load(shot)
    img = start_image(src)
    if not img or not os.path.exists(img):
        print(f'! {shot}: ไม่พบภาพตั้งต้น ({src})')
        return None
    n = len(takes(shot)) + 1
    dest = os.path.join(OV, f'{shot}_T{n:02d}.mp4')
    body = {'model': MODEL, 'prompt': prompt, 'duration': sec, 'aspect_ratio': '9:16', 'resolution': X.RES,
            'image': {'url': X.image_data_uri(img)}}
    try:
        r = X.http('POST', f'{X.API}/videos/generations', key, body)
    except RuntimeError as e:
        print(f'! {shot}: ส่งไม่สำเร็จ {e}')
        return None
    est = round(sec * USD_SEC + X.IMG_USD, 3)
    ledger.log(est, 'video', 'FNML02', job=r['request_id'], event='submit', source='estimate', provider='xai',
               clip=shot, model=MODEL, seconds=sec)
    print(f'> {shot}: ส่งแล้ว ({sec} วิ)')
    return {'shot': shot, 'rid': r['request_id'], 'dest': dest, 'est': est}


def collect(jobs, key, wait=900):
    deadline, total = time.time() + wait, 0.0
    while jobs and time.time() < deadline:
        time.sleep(10)
        left = []
        for j in jobs:
            try:
                s = X.http('GET', f"{X.API}/videos/{j['rid']}", key)
            except RuntimeError:
                left.append(j)
                continue
            st = s.get('status')
            if st not in ('done', 'failed', 'expired'):
                left.append(j)
                continue
            vid = s.get('video') or {}
            if st != 'done' or vid.get('respect_moderation') is False:
                print(f"! {j['shot']}: ล้มเหลว {s.get('error') or 'moderation'}")
                continue
            os.makedirs(OV, exist_ok=True)
            X.download(vid['url'], j['dest'])
            u = s.get('usage') or {}
            t = u.get('cost_in_usd_ticks', u.get('costInUsdTicks'))
            cost = round(int(t) / X.TICKS_PER_USD, 4) if t is not None else j['est']
            total += cost
            print(f"✓ {j['shot']}: {os.path.relpath(j['dest'], HERE)} ${cost}")
        jobs = left
    for j in jobs:
        print(f"… {j['shot']}: ยังไม่เสร็จ request_id={j['rid']}")
    return total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('shots', nargs='+')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--yes', action='store_true')
    a = ap.parse_args()
    allp = sorted(f[:-4] for f in os.listdir(PV) if f.endswith('.txt'))
    want = [s for s in allp if not takes(s)] if a.shots == ['all'] else a.shots
    if not want:
        print('ทุกช็อตมีวิดีโอแล้ว')
        return
    dep = {s: load(s)[1] for s in want}
    second = [s for s in want if dep[s].startswith('last:') and dep[s][5:] in want]
    first = [s for s in want if s not in second]
    est = sum(load(s)[0] * USD_SEC + X.IMG_USD for s in want)
    print(f'จะส่ง {len(want)} คลิป รวม {sum(load(s)[0] for s in want)} วิ ประมาณ ${est:.2f}: {", ".join(want)}')
    if a.dry_run:
        return
    if not a.yes and input('ยืนยันส่ง? (y/n) ').strip().lower() != 'y':
        return
    key = X.api_key()
    total = collect([j for j in (submit(s, key) for s in first) if j], key)
    if second:
        print('— รอบสอง: ช็อตที่ต่อจากเฟรมท้าย')
        total += collect([j for j in (submit(s, key) for s in second) if j], key)
    print(f'ค่าใช้จ่ายจริงรวม ${total:.2f}')


if __name__ == '__main__':
    main()
