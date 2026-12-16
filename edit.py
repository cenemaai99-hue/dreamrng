"""ฝันเห็นงู 3D — ตัดต่อ Draft: เรียงคลิปตามเสียงบรรยาย + เสียงบรรยาย + เพลง/SFX + ซับไทย + การ์ด (ASS/libass)

รันจากโฟลเดอร์ Dream Content:   python edit.py
ใช้ take ล่าสุดของแต่ละช็อตใน out_video/ อัตโนมัติ · ผล: Edit/ฝันเห็นงู_DraftNN.mp4 (เลขถัดไปทุกครั้ง)
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get('VDE_ROOT') or next((p for p in [os.path.expanduser('~/Desktop/ที่เก็บ/VisualDramaEngine_Codex')] if os.path.isdir(p)), r'C:\Users\snoyk\OneDrive\Documents\VisualDramaEngine_Codex')   # VDE: เครื่องมือ fal/xAI/ElevenLabs, sfx, ledger
OV, VO, ED = os.path.join(HERE, 'out_video'), os.path.join(HERE, 'เสียง', 'บรรยาย'), os.path.join(HERE, 'Edit')
FONT_SRC = os.path.join(ROOT, '_เก็บ', 'โฆษณา_เจ๊ไฝ', 'Ads', 'หวยเจ๊ไฝ_15วิ', 'font.ttf')   # Leelawadee (มีภาษาไทย)
SFX = lambda f: os.path.join(ROOT, 'sfx', f)
MUSIC_DREAM = SFX('mystery_dark_ba64326f.mp3')      # pixabay
MUSIC_LUCK = SFX('happy_uplifting_f35eae20.mp3')    # pixabay
STING, WHOOSH, GASP = SFX('fs_suspense_sting_fs-506295.mp3'), SFX('whoosh_0453066f.mp3'), SFX('gasp_cb703db1.mp3')
W, H, FPS = 720, 1280, 24
PAD = 0.45      # เผื่อท้ายเสียงบรรยายแต่ละช็อต
VO_IN = 0.12    # เสียงเริ่มหลังภาพตัดเข้า

WARN = ['คนใกล้ตัวคิดไม่ซื่อ', 'เรื่องเงินและการให้ยืม', 'อุบัติเหตุระหว่างเดินทาง', 'คำพูดที่อาจนำเรื่องมาให้']
LUCK = ['เนื้อคู่กำลังมา', 'ผู้ใหญ่เมตตา', 'มีลาภลอย', 'ปัญหาค้างคาคลี่คลาย']
NUM_MAIN, NUM_PAIRS = '5', '56 · 65 · 55'


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        sys.exit('คำสั่งล้มเหลว: ' + ' '.join(cmd)[:300] + '\n' + r.stderr[-1500:])
    return r.stdout


def dur(p):
    return float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).strip())


def take(s):
    t = sorted(f for f in os.listdir(OV) if re.fullmatch(rf'{s}_T\d\d\.mp4', f))
    if not t:
        sys.exit(f'ไม่มีวิดีโอ {s}')
    return os.path.join(OV, t[-1])


def ts(t):
    h, t = divmod(max(t, 0), 3600); m, s = divmod(t, 60)
    return f'{int(h)}:{int(m):02d}:{s:05.2f}'


def chunks(text, maxlen=22):
    words, out, cur = text.split(), [], ''
    for w in words:
        if cur and len(cur) + 1 + len(w) > maxlen:
            out.append(cur); cur = w
        else:
            cur = (cur + ' ' + w).strip()
    if cur:
        out.append(cur)
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    os.makedirs(os.path.join(ED, 'fonts'), exist_ok=True)
    os.makedirs(os.path.join(ED, '_tmp'), exist_ok=True)
    font = os.path.join(ED, 'fonts', 'Prompt-SemiBold.ttf')   # Google Fonts (OFL) · ไฟล์ Leelawadee ในโปรเจกต์เป็นแบบตัดอักษร วรรณยุกต์ซ้อนหาย
    if not os.path.exists(font):
        sys.exit(f'ไม่พบฟอนต์ {font} — โหลด Prompt-SemiBold.ttf จาก Google Fonts มาวางไว้')
    nar = json.load(open(os.path.join(HERE, 'narration.json'), encoding='utf-8'))
    vod = {s: dur(os.path.join(VO, s + '.mp3')) for s in nar}

    # ---- 1) ตารางช็อต: (ชื่อช็อต, ไฟล์, ใช้กี่วิ, ความเร็ว)
    segs = []
    def add(shot, clip, need):
        f = take(clip); d = dur(f) - 0.05
        speed = 1.0
        if need > d:                 # คลิปสั้นกว่าเสียง: ยืดช้าลง (ไม่เกิน 0.7x)
            speed = max(d / need, 0.7)
        segs.append({'shot': shot, 'file': f, 'len': round(min(need, d / speed), 2), 'speed': speed})
    for s in ['S01', 'S02', 'S03', 'S04', 'S05', 'S06']:
        add(s, s, vod[s] + VO_IN + PAD)
    a = dur(take('S07a')) - 0.05
    add('S07', 'S07a', a); add('S07', 'S07b', vod['S07'] + VO_IN + PAD - a)
    a = dur(take('S08a')) - 0.05
    add('S08', 'S08a', a); add('S08', 'S08b', vod['S08'] + VO_IN + PAD - a)
    add('S09', 'S09', vod['S09'] + VO_IN + PAD)
    add('S10', 'S10', max(vod['S10'] + VO_IN + 0.9, 4.5))

    # ---- 2) ตัดและทำทุกช่วงให้รูปแบบเดียวกัน
    parts, t, start = [], 0.0, {}
    for i, g in enumerate(segs):
        out = os.path.join(ED, '_tmp', f'{i:02d}.mp4')
        vf = f'setpts={1/g["speed"]:.4f}*PTS,scale={W}:{H}:flags=lanczos,fps={FPS},format=yuv420p'
        af = (f'atempo={max(g["speed"],0.5):.4f},' if g['speed'] != 1 else '') + 'aresample=48000,volume=0.35'
        run(['ffmpeg', '-v', 'error', '-y', '-i', g['file'],
             '-vf', vf, '-af', af, '-t', f'{g["len"]:.3f}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
             '-c:a', 'aac', '-ar', '48000', '-ac', '2', out])
        start.setdefault(g['shot'], t)
        g['start'] = t
        t += dur(out)
        parts.append(out)
    total = t
    lst = os.path.join(ED, '_tmp', 'list.txt')
    open(lst, 'w', encoding='utf-8').write(''.join(f"file '{p}'\n" for p in parts))
    picture = os.path.join(ED, '_tmp', 'picture.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', picture])

    # ---- 3) ASS: Hook ซับ การ์ด
    def ev(t0, t1, style, text, layer=0):
        return f'Dialogue: {layer},{ts(t0)},{ts(t1)},{style},,0,0,0,,{text}'
    E = [ev(0.05, 2.9, 'Hook', r'{\fad(150,250)}ฝันว่าโดนงูกัด\N{\fs64\c&HFFFFFF&}หมายถึงอะไร?', 2)]
    SUBT = {}   # เวลาเริ่มของซับแต่ละท่อน → ให้ข้อในการ์ดขึ้นพร้อมท่อนที่พูดข้อนั้น
    for s, text in nar.items():
        clean = re.sub(r'\[[a-zA-Z ,\-]+\]\s*', '', text).replace('...', '… ').strip()
        cs, t0, d = chunks(clean), start[s] + VO_IN, vod[s]
        n = sum(len(c) for c in cs)
        for c in cs:
            t1 = t0 + d * len(c) / n
            SUBT.setdefault(s, []).append((t0, c))
            E.append(ev(t0, t1 + 0.05, 'Sub', c))
            t0 = t1
    # การ์ดคำทำนาย = ภาพ PNG จาก cards.py ซ้อนด้วย overlay (ไม่ใช่ ASS แล้ว) · OV_EV = (png, เริ่ม, จบ)
    import cards
    C = cards.render(WARN, LUCK, NUM_MAIN, [x.strip() for x in NUM_PAIRS.split('·')])
    OV_EV = []
    def card(s, key, items):
        t0, t1 = start[s] + 0.2, start[s] + vod[s] + VO_IN + PAD - 0.1
        OV_EV.append((C[key][0], t0, t1))
        step = (vod[s] * 0.72) / len(items)
        for i, it in enumerate(items):
            hit = [t for t, c in SUBT.get(s, []) if it[:5] in c.replace(' ', '')]
            a = hit[0] if hit else start[s] + VO_IN + vod[s] * 0.25 + i * step
            OV_EV.append((C[key][i + 1], a, t1))
    card('S07', 'warn', WARN)
    card('S08', 'luck', LUCK)
    a, b = start['S09'] + VO_IN + 0.3, start['S09'] + vod['S09'] + VO_IN + PAD
    OV_EV += [(C['num']['base'], a, b), (C['num']['num'], a + 0.15, b), (C['num']['pairs'], a + 1.2, b)]
    E.append(ev(start['S09'], total, 'Note', 'เพื่อความบันเทิง โปรดใช้วิจารณญาณ', 1))
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Prompt SemiBold,44,&H00FFFFFF,&H00FFFFFF,&H00201015,&H80000000,0,0,0,0,100,100,0,0,1,3.2,1.5,2,40,40,120,1
Style: Hook,Prompt SemiBold,82,&H005FC3E8,&H00FFFFFF,&H002B1115,&H90000000,0,0,0,0,100,100,0,0,1,4.5,2,8,30,30,150,1
Style: Box,Prompt SemiBold,20,&H50201015,&H00FFFFFF,&H005FC3E8,&H00000000,0,0,0,0,100,100,0,0,1,2.5,0,7,60,0,140,1
Style: CardT,Prompt SemiBold,54,&H005FC3E8,&H00FFFFFF,&H00201015,&H00000000,0,0,0,0,100,100,0,0,1,3,0,8,0,0,165,1
Style: Item,Prompt SemiBold,40,&H00F0F5FB,&H00FFFFFF,&H00201015,&H00000000,0,0,0,0,100,100,0,0,1,2.5,0,7,0,0,0,1
Style: NumBox,Prompt SemiBold,20,&H40201015,&H00FFFFFF,&H005FC3E8,&H00000000,0,0,0,0,100,100,0,0,1,3,0,8,0,0,170,1
Style: NumT,Prompt SemiBold,46,&H00F0F5FB,&H00FFFFFF,&H00201015,&H00000000,0,0,0,0,100,100,0,0,1,2.5,0,8,0,0,190,1
Style: Num,Prompt SemiBold,150,&H005FC3E8,&H00FFFFFF,&H002B1115,&H00000000,0,0,0,0,100,100,0,0,1,4,2,8,0,0,240,1
Style: Pairs,Prompt SemiBold,58,&H005FC3E8,&H00FFFFFF,&H002B1115,&H00000000,0,0,0,0,100,100,4,0,1,3,1,8,0,0,420,1
Style: Note,Prompt SemiBold,24,&H00E6E6E6,&H00FFFFFF,&H00201015,&H00000000,0,0,0,0,100,100,0,0,1,2,0,9,0,24,40,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ass = os.path.join(ED, '_tmp', 'subs.ass')
    open(ass, 'w', encoding='utf-8').write(head + '\n'.join(E) + '\n')

    # ---- 4) เสียง: บรรยาย + เพลงสองช่วง (ducking ใต้เสียงพูด) + SFX
    ins, flt, mix = ['-i', picture], [], ['[0:a]volume=1.0[amb]']
    k = 1
    vo_labels = []
    for s in nar:
        ins += ['-i', os.path.join(VO, s + '.mp3')]
        ms = int((start[s] + VO_IN) * 1000)
        flt.append(f'[{k}:a]aresample=48000,adelay={ms}|{ms},volume=1.6[v{k}]'); vo_labels.append(f'[v{k}]'); k += 1
    flt.append(''.join(vo_labels) + f'amix=inputs={len(vo_labels)}:normalize=0,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,asplit=2[vo][vo2]')
    split = start['S07']
    ins += ['-i', MUSIC_DREAM]; flt.append(f'[{k}:a]aresample=48000,atrim=0:{split + 1:.2f},afade=t=in:d=1.5,afade=t=out:st={split - 0.5:.2f}:d=1.5,volume=0.22[m1]'); k += 1
    ins += ['-i', MUSIC_LUCK]; ms = int((split - 0.3) * 1000)
    flt.append(f'[{k}:a]aresample=48000,atrim=0:{total - split + 1:.2f},afade=t=in:d=1.2,afade=t=out:st={total - split - 1.2:.2f}:d=1.5,adelay={ms}|{ms},volume=0.2[m2]'); k += 1
    sfx_lab = []
    for f, at, vol in [(STING, start['S04'], 0.6), (WHOOSH, start['S05'] + 0.1, 0.9)]:
        ins += ['-i', f]; ms = int(at * 1000)
        flt.append(f'[{k}:a]aresample=48000,adelay={ms}|{ms},volume={vol}[x{k}]'); sfx_lab.append(f'[x{k}]'); k += 1
    flt.append('[m1][m2]amix=inputs=2:normalize=0,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[mus]')
    flt.append('[mus][vo]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=350[musd]')
    flt.append('[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,volume=1.0[amb0]')
    flt.append('[amb0][musd][vo2]' + ''.join(sfx_lab) + f'amix=inputs={3 + len(sfx_lab)}:normalize=0,alimiter=limit=0.95[aout]')
    fontsdir = os.path.join(ED, 'fonts')
    fp = lambda p: p.replace('\\', '/').replace(':', r'\:')   # path Windows ใน filter: / และ escape ':' ของไดรฟ์
    vf = f"ass='{fp(ass)}':fontsdir='{fp(fontsdir)}':shaping=complex"   # complex = วางวรรณยุกต์ซ้อนสระบนให้ถูก
    os.makedirs(ED, exist_ok=True)
    n = 1
    while os.path.exists(os.path.join(ED, f'ฝันเห็นงู_Draft{n:02d}.mp4')):
        n += 1
    outp = os.path.join(ED, f'ฝันเห็นงู_Draft{n:02d}.mp4')
    cur = '0:v'
    for j, (png, t0, t1) in enumerate(OV_EV):
        ins += ['-loop', '1', '-framerate', str(FPS), '-t', f'{total:.2f}', '-i', png]
        flt.append(f'[{k}:v]format=rgba,fade=in:st={t0:.2f}:d=0.3:alpha=1,fade=out:st={t1 - 0.25:.2f}:d=0.25:alpha=1[c{j}]')
        flt.append(f"[{cur}][c{j}]overlay=0:0:enable='between(t,{t0:.2f},{t1:.2f})'[o{j}]")
        cur, k = f'o{j}', k + 1
    flt.append(f'[{cur}]{vf}[vout]')
    run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(flt), '-map', '[vout]', '-map', '[aout]',
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-c:a', 'aac', '-b:a', '192k', '-t', f'{total:.2f}',
         '-movflags', '+faststart', outp])
    json.dump({'segments': segs, 'total': round(total, 2)}, open(os.path.join(ED, f'Draft{n:02d}_timeline.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(f'✓ {os.path.relpath(outp, HERE)} ยาว {total:.1f} วิ')
    for g in segs:
        if g['speed'] != 1:
            print(f"~ {g['shot']} ({os.path.basename(g['file'])}): คลิปสั้นกว่าเสียง ยืดช้าเป็น {g['speed']:.2f}x")


if __name__ == '__main__':
    main()
