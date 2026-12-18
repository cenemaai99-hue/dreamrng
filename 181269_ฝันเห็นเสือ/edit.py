"""ฝันนี้มีเลข EP11 ฝันเห็นเสือ — ตัดต่อ Draft: คลิปตามเสียงพากย์ + ซับ Kanit + การ์ดคัมภีร์ Taviraj (โลโก้หวยเจ๊ไฝอยู่บนป้ายในภาพ S08)

รันจาก Dream Content:   python 181269_ฝันเห็นเสือ/edit.py
ใช้ take ล่าสุดของแต่ละช็อตใน out_video/ · ผล: Edit/เสือ_DraftNN.mp4 (เลขถัดไปทุกครั้ง)
ข้อความบนจอทั้งหมดแก้ที่ส่วน "ข้อความ" ด้านล่างที่เดียว
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(os.path.dirname(HERE), 'kit')   # Dream Content/kit (cards.py + fonts)
VDE = os.environ.get('VDE_ROOT') or next((p for p in [os.path.expanduser('~/Desktop/ที่เก็บ/VisualDramaEngine_Codex')] if os.path.isdir(p)), r'C:\Users\snoyk\OneDrive\Documents\VisualDramaEngine_Codex')   # เครื่องมือ fal/xAI/ElevenLabs/ledger/sfx เท่านั้น · งานทั้งหมดอยู่ในโฟลเดอร์นี้ (Dream Content)
ROOT = VDE
sys.path.insert(0, KIT)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), '.claude', 'skills', 'Dreamvdo-v2', 'scripts'))
import cards_v2 as cards  # noqa: E402   (Dreamvdo-v2: shot/shade/note/caption · การ์ด S06/S07 มาจาก dream-card)
# การ์ด S06/S07: 'dream-card' = ภาพจากสกิล dream-card (อ่านข้อความ/เลขจากบทเอง ตัวอักษรวางด้วยฟอนต์เครื่อง ขึ้นทีละข้อ) · 'cards' = วาดด้วย cards.py แบบเดิม
CARD_STYLE = 'dream-card'   # Dreamvdo-v2: การ์ดจาก dream-card (ข้อความ/เลขอ่านจากบท)
DREAM_CARD = os.path.join(os.path.dirname(HERE), '.claude', 'skills', 'Dreamvdo-v2', 'scripts')

OV, VO, ED = os.path.join(HERE, 'out_video'), os.path.join(HERE, 'เสียง', 'บรรยาย'), os.path.join(HERE, 'Edit')
SFX = lambda f: os.path.join(ROOT, 'sfx', f)
# เพลงคลอไทย Atlas • Thailand (Vadim_Makes_Sound · Pixabay 562340 · ระนาด ขิม ฆ้อง ขลุ่ย) ทั้งคลิป (ผู้ใช้เลือก 17 ธ.ค.) · เดิม mystery_dark + happy_uplifting
MUSIC_DREAM = MUSIC_WARM = os.path.join(HERE, 'เสียง', 'เพลง', 'atlas_thailand_562340.mp3')
UNROLL_SFX, UNROLL_SS, UNROLL_VOL = SFX('paper_rustle_0199bc54.mp3'), 1.55, 5.0   # ใช้ช่วงที่กระดาษดังต่อเนื่อง (ไฟล์เงียบช่วงต้น) เร่งเสียง ~+11 dB · d23cdeef เดิมเงียบ 1 วิแรก ผู้ใช้ไม่ได้ยิน   # เสียงกระดาษคลี่ตอนคัมภีร์/การ์ดเลขเลื่อนลง (ผู้ใช้สั่ง 17 ธ.ค.)
UNROLL_AT = []
USE_UNROLL_SFX = False   # ผู้ใช้สั่ง 17 ธ.ค. หลังฟัง Draft09: ไม่เอาเสียงคลี่คัมภีร์
STING, WHOOSH, SPARKLE = SFX('fs_suspense_sting_fs-506295.mp3'), SFX('whoosh_0453066f.mp3'), SFX('sparkle_mi829ba4f9.mp3')
W, H, FPS = 720, 1280, 24
XF = 0.4   # วินาทีเฟดผสมรอยต่อคลิปต่อเนื่อง (chain)
PAD, VO_IN, HOLD = 0.45, 0.12, 4.0     # HOLD = การ์ดเลขค้างหลังเสียงจบ ให้คนแคปจอ
COVER_LEN = 0.5   # เปิดคลิปด้วยภาพปก Edit/cover/cover_NN.png ล่าสุด แทนโลโก้ชื่อตอนบนช็อตหลับ (ผู้ใช้สั่ง 16 ธ.ค.)
# ท่อนชื่อตอน (S01) เล่นหลังฝันจบ (หลัง S05) · ถ้าเสียง S01 ยังมี "ฟังข้าเล่าก่อน…" ตัดทิ้งที่ช่วงเงียบสุดท้าย (ผู้ใช้สั่ง 16 ธ.ค.)

# ---- ข้อความ
DREAM = 'ฝันเห็นเสือ'
# คำทำนาย ฝันเห็นเสือ จาก sanook.com/horoscope/play/dream + /170553 (สองตัว) + /229821 (สามตัว ยืมจาก ฝันเห็นงูไล่ตามแต่ไม่กัด) · ดูบท Script/สคริปต์_ฝันเห็นเสือ.md
# ข้อความในการ์ดต้องมีคำเดียวกับใน narration.json (ข้อขึ้นพร้อมซับท่อนที่มี 7 ตัวอักษรแรกของข้อ)
MEAN_T, MEAN = '', []                                  # บทนี้ไม่มีช่วงความเชื่อโบราณ
WARN_T, WARN = 'ระวัง ๔ เรื่อง', ['ระวังระหองระแหงในบ้าน', 'ระวังขัดใจกับเพื่อนฝูง', 'งานยุ่ง ค่าใช้จ่ายบาน', 'ห่วงสุขภาพคนในบ้าน']
LUCK_T, LUCK = 'โชคลาภ ๔ เรื่อง', ['มีโชคลาภลอยมา', 'การค้าได้กำไร', 'การงานมีโชค', 'มีลาภจากความเสน่หา']
NOSUB = {'S06w', 'S06L', 'S07', 'S08'}        # ช่วงการ์ด + ปิดท้าย ไม่ใส่ซับ (ผู้ใช้สั่ง)
CROP = {'S05': 0.84, 'S01': 0.9, 'S08': 0.84}   # ซูมเข้าจากขอบบน ตัดขอบล่าง: ห้ามเห็นเท้า (ผู้ใช้สั่ง 16 ธ.ค.) · วิดีโอชอบถอยกล้อง/ขยับขาจนเท้าโผล่ท้ายคลิป        # ช่วงการ์ด + ปิดท้าย ไม่ใส่ซับ (ผู้ใช้สั่ง)
CARD_TOP = 40                                  # คัมภีร์ครึ่งบน ตัวละครครึ่งล่าง
PAIRS, SINGLES = ['84', '98', '40'], ['196', '918']   # สองตัว: ฝันเห็นเสือ (248317) · สามตัว: บทความ 9565 (ผู้ใช้เลือก 16 ธ.ค.)
LABEL1, LABEL2 = 'สองตัว', 'สามตัว'
NUM_DREAM = 'ฝันเห็น<br>เสือ'
# โลโก้ลูกค้า (หวยเจ๊ไฝ) เจนลงป้ายในภาพ S08 แล้ว ไม่ใช้ SIGN_BOX / sign_logo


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


SUB_Y = 859   # ขอบบนบรรทัดแรกของซับ (พิกัด 720×1280 ≈ 70% ของจอ) ตรึงทุกท่อนด้วย \pos ไม่ให้ขยับขึ้นลง (ผู้ใช้สั่ง 16 ธ.ค.)
MAX_SYL, MAX_LINES = 6, 2   # ซับไม่เกิน 6 พยางค์ต่อบรรทัด เกินตัดลงบรรทัดใหม่ · ขึ้นจอทีละไม่เกิน 2 บรรทัด (ผู้ใช้สั่ง 16 ธ.ค.)
try:
    from pythainlp.tokenize import syllable_tokenize, word_tokenize   # pip install pythainlp
except ImportError:
    syllable_tokenize = word_tokenize = None
    print('⚠ ไม่มี pythainlp — นับพยางค์แบบประมาณ (pip install pythainlp)')


def sylls(w):
    """แยกพยางค์ (ไม่นับเครื่องหมายวรรคตอน)"""
    if syllable_tokenize:
        return [x for x in syllable_tokenize(w) if x.strip()]
    base = re.sub(r'[\u0E31\u0E34-\u0E3A\u0E47-\u0E4E]', '', w)   # ตัดสระบน/ล่าง วรรณยุกต์ แล้วประมาณ 2.5 ตัวต่อพยางค์
    return [w] * max(1, round(len(base) / 2.5))


def nsyl(w):
    return sum(1 for x in sylls(w) if re.search('[ก-ฮ]', x))


def chunks(text):
    """ตัดซับเป็นบรรทัดละไม่เกิน MAX_SYL พยางค์ ตัดที่ช่องว่างก่อน ถ้าวลียาวเกินค่อยตัดที่รอยต่อคำ"""
    lines, cur, n = [], '', 0
    for ph in text.split():
        k = nsyl(ph)
        if k <= MAX_SYL:                       # วลีสั้น: ต่อท้ายบรรทัดเดิมถ้ายังพอ ไม่งั้นขึ้นบรรทัดใหม่
            if cur and n + k > MAX_SYL:
                lines.append(cur); cur, n = ph, k
            else:
                cur, n = (cur + ' ' + ph).strip(), n + k
            continue
        if cur:                                # วลียาว: ขึ้นบรรทัดใหม่ แล้วแบ่งเท่า ๆ กันที่รอยต่อคำ
            lines.append(cur); cur, n = '', 0
        units = [w for w in (word_tokenize(ph) if word_tokenize else [ph]) if w.strip()]
        units = [y for w in units for y in ([w] if nsyl(w) <= MAX_SYL else sylls(w))]
        target = k / -(-k // MAX_SYL)
        for w in units:
            kw = nsyl(w)
            if cur and kw and (n + kw > MAX_SYL or n >= target - 0.01 or n + kw / 2 > target):
                lines.append(cur); cur, n = w, kw
            else:
                cur, n = cur + w, n + kw
    lines += [cur] if cur else []
    return ['\n'.join(lines[i:i + MAX_LINES]) for i in range(0, len(lines), MAX_LINES)]


SCROLL_FRAME = (82, 213, 557)        # คัมภีร์ ๔ ข้อ left top กว้าง บนเฟรม 720×1280 → ราว x 82–639 y 213–545 (กรอบเขียวที่ผู้ใช้วาด 17 ธ.ค. "ย่อคัมภีร์ให้พอดี ไม่ใหญ่เกินไป" · เดิม 0,48,720 ใหญ่เกิน)
SCROLL_H, SCROLL_HEAD, SCROLL_ITEM, SCROLL_CY = 874, 92, 70, 445   # กระดาษสูง (px ของภาพคัมภีร์ 1462 กว้าง) · ขนาดหัวข้อ/ข้อ · กลางบล็อกตัวอักษร


def tall_scroll(dc):
    """ทำคัมภีร์สูงขึ้นโดยแทรกเนื้อกระดาษช่วงกลาง (ใต้พู่ เหนือลายมุมล่าง) แบบกลับด้านสลับกันไม่ให้เห็นรอยต่อ · ตัวอักษรวางใหม่ ไม่ยืด"""
    import numpy as np
    from PIL import Image
    b = np.asarray(Image.open(dc.BANNER).convert('RGBA'))
    band = b[390:500]; add = SCROLL_H - b.shape[0]
    tiles, k = [], 0
    while sum(len(t) for t in tiles) < add:
        tiles.append(band if k % 2 else band[::-1]); k += 1
    fill = np.concatenate(tiles)[:add]
    out = np.concatenate([b[:445], fill, b[445:]])
    path = os.path.join(ED, '_tmp', 'scroll_tall.png'); os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(out).save(path)
    dc.BANNER, dc.V_SCROLL = path, SCROLL_FRAME
    dc.B_HEAD, dc.B_ITEM, dc.B_CY = SCROLL_HEAD, SCROLL_ITEM, SCROLL_CY


# ข้อ ๑–๔ ขึ้นตรงคำว่า หนึ่ง/สอง/สาม/สี่ ในเสียงพากย์ (ผู้ใช้สั่ง 16 ธ.ค.) · ลำดับ: ITEM_AT (วินาทีในไฟล์เสียง) → <เสียง>.parts.json จาก voice.py → เวลาประมาณจากซับ
# ตั้งเองได้ต่อช่วง (ใช้แทนค่าที่หาเอง) · ตอนนี้อัดเสียงก่อน voice.py บันทึกเวลาท่อน จึงวัดจากช่วงเงียบด้วยมือ
ITEM_AT = {}


def pauses(mp3, n=-30, d=0.15):
    """ช่วงเงียบในไฟล์เสียง [(เริ่ม, จบ)] (ช่วงที่ติดกันรวมเป็นช่วงเดียว)"""
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', mp3, '-af', f'silencedetect=n={n}dB:d={d}', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    ps = list(zip(map(float, re.findall(r'silence_start: ([\d.]+)', o)), map(float, re.findall(r'silence_end: ([\d.]+)', o))))
    out = []
    for a, b in ps:
        if out and a - out[-1][1] < 0.05:
            out[-1] = (out[-1][0], b)
        else:
            out.append((a, b))
    return out


def item_cues(mp3, items):
    """เวลาที่เริ่มพูดแต่ละข้อในไฟล์เสียง (วิ) จาก <เสียง>.parts.json ที่ voice.py บันทึก (เวลาเริ่มของแต่ละท่อน ||)
    ข้อที่อยู่ต้นท่อน = เวลาเริ่มท่อนนั้นพอดี · ข้อกลางท่อน = ประมาณตามจำนวนตัวอักษรแล้วจับจุดเริ่มพูดหลังช่วงเงียบที่ใกล้ที่สุด
    ไม่มีไฟล์ = None (ใช้เวลาจากซับ) · บทพากย์ควรขึ้นท่อนใหม่ || ทุกข้อ: "|| หนึ่ง … || สอง … || สาม … || สี่ …" """
    pj = mp3.replace('.mp3', '.parts.json')
    if not os.path.exists(pj):
        return [None] * len(items)
    marks, total = json.load(open(pj, encoding='utf-8')), dur(mp3)
    nums = ('หนึ่ง', 'สอง', 'สาม', 'สี่')
    clean = lambda x: re.sub(r'\[[^\]]*\]|\s', '', x)
    starts = [b for a, b in pauses(mp3)]
    out, k0, p0 = [], 0, 0
    for i, it in enumerate(items):
        at = None
        for k in range(k0, len(marks)):
            pt = clean(marks[k]['text']); key = clean(it)[:7]
            pos = pt.find(key, p0 if k == k0 else 0)
            if pos >= 0 and i < 4:                  # ถอยไปที่คำนับข้อ (หนึ่ง/สอง/…) ที่พูดนำหน้าข้อ
                q = pt.rfind(nums[i], 0, pos)
                pos = q if q >= 0 and pos - q <= len(nums[i]) + 2 else pos
            if pos < 0:
                continue
            a = marks[k]['start']; b = marks[k + 1]['start'] if k + 1 < len(marks) else total
            if pos <= 1:
                at = a
            else:
                est = a + (b - a) * pos / len(pt)
                c = [x for x in starts if a < x < b and abs(x - est) <= 0.8]
                at = min(c, key=lambda x: abs(x - est)) if c else est
            k0, p0 = k, pos + 1
            break
        out.append(at)
    return out


_SC = SCROLL_FRAME[2] / 1462
UNROLL, ROD_TOP, ROD_BOT = 0.9, round(SCROLL_FRAME[1] + 130 * _SC), round(SCROLL_FRAME[1] + (SCROLL_H - 117) * _SC)   # คัมภีร์คลี่ลงมา (วิ) · แถวล่างของไม้ม้วนบน / แถวบนของไม้ม้วนล่าง บนเฟรม (ผู้ใช้สั่ง 16 ธ.ค.)


NUM_ROD_TOP, NUM_ROD_BOT, NUM_PAPER_X = 280, 1018, (125, 580)   # การ์ดเลข S07: แถวล่างไม้ม้วนบน / แถวบนไม้ม้วนล่าง / ช่วง x ของกระดาษ (พู่ที่ห้อยข้างนอกช่วงนี้แสดงตลอด) · คลี่ลงมาเหมือนคัมภีร์ ๔ ข้อ (ผู้ใช้สั่ง 17 ธ.ค.)


def unroll(base_png, out, rod_top=None, rod_bot=None, keep_x=None):
    """ภาพเคลื่อนไหวคัมภีร์คลี่: ไม้ม้วนบนอยู่กับที่ ไม้ม้วนล่างเลื่อนลง เผยกระดาษ (และหัวข้อ) จากบนลงล่าง · .mov มีช่องใส
    keep_x = (x0, x1) ช่วงกระดาษ: ของที่อยู่นอกช่วงนี้เหนือไม้ม้วนล่าง (พู่ห้อยจากไม้ม้วนบน) แสดงเต็มตั้งแต่แรก"""
    import numpy as np
    from PIL import Image
    ROD_TOP = rod_top or globals()['ROD_TOP']; ROD_BOT = rod_bot or globals()['ROD_BOT']
    b = np.asarray(Image.open(base_png).convert('RGBA')); bot = b[ROD_BOT:]
    side = None
    if keep_x:
        side = b[:ROD_BOT].copy(); side[:, keep_x[0]:keep_x[1]] = 0
    d = os.path.join(os.path.dirname(out), os.path.basename(out) + '_f'); os.makedirs(d, exist_ok=True)
    n = round(UNROLL * FPS)
    for i in range(n):
        p = (i + 1) / n; e = 1 - (1 - p) ** 3           # ease-out: เร็วตอนแรก ค่อยๆ ช้าลงตอนกางสุด
        h = round(e * (ROD_BOT - ROD_TOP))
        f = np.zeros_like(b); f[:ROD_TOP + h] = b[:ROD_TOP + h]
        y = ROD_TOP + h; f[y:y + len(bot)] = np.maximum(f[y:y + len(bot)] * (bot[..., 3:] == 0), bot[:b.shape[0] - y])
        if side is not None:
            f[:ROD_BOT] = np.where(f[:ROD_BOT, :, 3:] > 0, f[:ROD_BOT], side)
        Image.fromarray(f).save(os.path.join(d, f'{i:03d}.png'))
    run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(d, '%03d.png'), '-c:v', 'png', out])
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    tmp, ovd = os.path.join(ED, '_tmp'), os.path.join(ED, 'overlay')
    os.makedirs(tmp, exist_ok=True); os.makedirs(ovd, exist_ok=True)
    nar = json.load(open(os.path.join(HERE, 'narration.json'), encoding='utf-8'))
    vof = {s: os.path.join(VO, s + '.mp3') for s in nar}
    vof['S01'] = os.path.join(tmp, 'S01_cut.mp3')
    src1 = os.path.join(VO, 'S01.mp3'); cut = dur(src1)
    if 'ฟังข้าเล่าก่อน' in nar['S01']:
        gaps = [a for a, b in pauses(src1, n=-26, d=0.25) if b < cut - 0.3]
        cut = gaps[-1] + 0.1 if gaps else cut
    run(['ffmpeg', '-v', 'error', '-y', '-i', src1, '-t', f'{cut:.2f}', '-af', f'afade=t=out:st={cut - 0.2:.2f}:d=0.2', vof['S01']])
    nar['S01'] = re.sub(r'\s*ฟังข้าเล่าก่อน\S*', '', nar['S01'])
    vod = {s: dur(vof[s]) for s in nar}

    # ---- 1) ตารางช็อต
    segs = []
    def add(shot, clip, need):
        f = take(clip); d = dur(f) - 0.05
        speed = max(d / need, 0.7) if need > d else 1.0
        segs.append({'shot': shot, 'file': f, 'len': round(min(need, d / speed), 2), 'speed': speed})
    def addh(shot, clip, need, slow=0.8):
        """คลิปสั้นกว่าเสียงมาก: ยืดได้ถึง slow แล้วค้างเฟรมท้ายส่วนที่เหลือ (ช่วงการ์ด คนดูอ่านการ์ดอยู่)"""
        f = take(clip); d = dur(f) - 0.05
        speed = max(d / need, slow) if need > d else 1.0
        run_len = min(need, d / speed)
        segs.append({'shot': shot, 'file': f, 'len': round(need, 2), 'speed': speed, 'hold': round(max(need - run_len, 0), 2)})
    def still(shot, img, need):
        segs.append({'shot': shot, 'file': os.path.join(HERE, 'out', img), 'len': round(need, 2), 'speed': 1.0, 'still': 1})
    cov = sorted(f for f in os.listdir(os.path.join(ED, 'cover')) if re.fullmatch(r'cover_\d\d\.png', f)) if os.path.isdir(os.path.join(ED, 'cover')) else []
    if not cov:
        sys.exit('! ยังไม่มีภาพปก Edit/cover/cover_NN.png — ทำปกก่อน (dream-cover) คลิปเปิดด้วยปก 0.5 วิ')
    cov = cov[-1]
    segs.append({'shot': 'COVER', 'file': os.path.join(ED, 'cover', cov), 'len': COVER_LEN, 'speed': 1.0, 'still': 'plain'})
    def chain(shot, c1, c2, need):
        """ช่วงการ์ดยาว: คลิปแรกเต็มคลิป ต่อด้วยคลิปต่อเนื่องจากเฟรมท้าย (<c>2) ไม่ให้ภาพค้าง"""
        d1 = min(dur(take(c1)) - 0.05, need)
        add(shot, c1, d1)
        if need - d1 > 0.1 and not any(re.fullmatch(rf'{c2}_T\d\d\.mp4', f) for f in os.listdir(OV)):
            print(f'~ ไม่มีวิดีโอ {c2}: ใช้ {c1} เล่นถอยหลัง-เดินหน้าวนแทน (ไม่ค้างภาพ)')
            segs.append({'shot': shot, 'file': take(c1), 'len': round(need - d1, 2), 'speed': 1.0, 'still': 'loopc'})
        elif need - d1 > 0.1:
            addh(shot, c2, need - d1 + XF, slow=0.85)
            segs[-1]['xf'] = XF   # เฟดผสมรอยต่อ: เฟรมแรกของคลิปต่อสี/รายละเอียดไม่ตรงเฟรมท้ายคลิปแรก ตัดชนแล้วเห็นภาพกระโดด (ผู้ใช้บอกกระตุก 16 ธ.ค.)
    for s in ['S02', 'S03']:
        add(s, s, vod[s] + VO_IN + PAD)
    chain('S04', 'S04a', 'S04', vod['S04'] + VO_IN + PAD)   # EP14: S04a ก้าวเข้าหาเสือ ขี่ กระโจนข้ามเหว (ต่อจากเฟรมท้าย S03) → เฟดผสมเข้า S04 ลงหน้าประตูวัง
    add('S05', 'S05', vod['S05'] + VO_IN + PAD)
    add('S01', 'S01', vod['S01'] + VO_IN + PAD)          # ชื่อตอน หลังฝันจบ (ภาพช็อตหลับ S01)
    chain('S06w', 'S06b', 'S06b2', vod['S06w'] + VO_IN + PAD)   # การ์ด ระวัง ๔ เรื่อง
    chain('S06L', 'S06c', 'S06c2', vod['S06L'] + VO_IN + PAD)   # การ์ด โชคลาภ ๔ เรื่อง
    segs.append({'shot': 'S07', 'file': take('S06c2'), 'len': round(vod['S07'] + VO_IN + HOLD, 2), 'speed': 1.0, 'still': 'loop'})   # ฉากหลังการ์ดเลข: ฟุตเทจเดิม S06c2 เล่นถอยหลังจากเฟรมท้าย (ต่อเนื่องกับช่วงก่อน) แล้วเดินหน้า วน · ไม่เบลอ หรี่แสงเล็กน้อย (ผู้ใช้สั่ง 16 ธ.ค.)
    add('S08', 'S08', max(vod['S08'] + VO_IN + 0.9, 5.0))

    # ---- 2) ตัดทุกช่วงให้รูปแบบเดียวกัน
    parts, t, start = [], 0.0, {}
    for i, g in enumerate(segs):
        out = os.path.join(tmp, f'{i:02d}.mp4')
        if g.get('still'):
            vf = f'scale={W}:{H},gblur=sigma=16,eq=brightness=-0.15:saturation=0.8,fps={FPS},format=yuv420p'
            if g['still'] in ('loop', 'loopc'):   # loopc = วนแบบไม่หรี่แสง (แทนคลิปต่อเนื่องที่ยังไม่มี)
                run(['ffmpeg', '-v', 'error', '-y', '-i', g['file'], '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-filter_complex',
                     f'[0:v]scale={W}:{H},fps={FPS},split[a][b];[a]reverse[r];[r][b]concat=n=2:v=1:a=0,loop=-1:size=32767,'
                     + (f'eq=brightness=-0.15:saturation=0.8,' if g['still'] == 'loop' else '') + 'format=yuv420p[v]', '-map', '[v]', '-map', '1:a',
                     '-t', f'{g["len"]:.3f}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-c:a', 'aac', '-ar', '48000', '-ac', '2', out])
                start.setdefault(g['shot'], t); g['start'] = t; t += dur(out); parts.append(out)
                continue
            if g['still'] == 'plain':
                vf = f'scale={W}:{H}:flags=lanczos,fps={FPS},format=yuv420p'
            run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', g['file'], '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
                 '-vf', vf, '-t', f'{g["len"]:.3f}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                 '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-shortest', out])
        else:
            z = CROP.get(g['shot'])
            cz = f'crop=iw*{z}:ih*{z}:(iw-iw*{z})/2:0,' if z else ''
            vf = f'setpts={1/g["speed"]:.4f}*PTS,{cz}scale={W}:{H}:flags=lanczos,fps={FPS},format=yuv420p'
            af = (f'atempo={max(g["speed"],0.5):.4f},' if g['speed'] != 1 else '') + 'aresample=48000,volume=0.35'
            if g.get('hold'):
                vf += f',tpad=stop_mode=clone:stop_duration={g["hold"] + 0.2:.2f}'; af += ',apad'
            run(['ffmpeg', '-v', 'error', '-y', '-i', g['file'], '-vf', vf, '-af', af, '-t', f'{g["len"]:.3f}',
                 '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-c:a', 'aac', '-ar', '48000', '-ac', '2', out])
        if g.get('xf'):
            prev = parts.pop(); lp = dur(prev); t -= lp
            mix = os.path.join(tmp, f'{i:02d}x.mp4')
            run(['ffmpeg', '-v', 'error', '-y', '-i', prev, '-i', out, '-filter_complex',
                 f'[0:v][1:v]xfade=transition=fade:duration={g["xf"]}:offset={lp - g["xf"]:.3f},format=yuv420p[v];[0:a][1:a]acrossfade=d={g["xf"]}[a]',
                 '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-c:a', 'aac', '-ar', '48000', '-ac', '2', mix])
            g['start'] = t + lp - g['xf']; out = mix
        else:
            g['start'] = t
        start.setdefault(g['shot'], t)
        t += dur(out)
        parts.append(out)
    total = t
    lst = os.path.join(tmp, 'list.txt')
    open(lst, 'w', encoding='utf-8').write(''.join(f"file '{p}'\n" for p in parts))
    picture = os.path.join(tmp, 'picture.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', picture])
    end = lambda s: start[s] + sum(g['len'] for g in segs if g['shot'] == s)

    # ---- 3) ซับ (ASS, Kanit SemiBold) · Hook ไม่มีซับเพราะโลโก้บอกคำเดียวกัน
    #      ตำแหน่ง: ชิดบน MarginV 859 ขนาด 75 = บรรทัดแรกอยู่ราว 68–71% ของความสูงจอ บรรทัดที่ 2 ต่อลงด้านล่าง (ตามภาพตัวอย่างผู้ใช้ 16 ธ.ค.)
    E, SUBT = [], {}
    for s, text in nar.items():
        clean = re.sub(r'\[[a-zA-Z ,\-]+\]\s*', '', text).replace('...', '… ').replace('||', ' ').strip()
        cs, t0, d = chunks(clean), start[s] + VO_IN, vod[s]
        n = sum(len(c) for c in cs)
        for c in cs:
            t1 = t0 + d * len(c) / n
            SUBT.setdefault(s, []).append((t0, c.replace('\n', ' ')))
            if s not in NOSUB:
                E.append(f'Dialogue: 0,{ts(t0)},{ts(t1)},Sub,,0,0,0,,{{\\an8\\pos({W // 2},{SUB_Y})}}{c.replace(chr(10), chr(92) + "N")}')
            t0 = t1
    def said(s, word, default):
        hit = [t for t, c in SUBT.get(s, []) if word in c.replace(' ', '')]
        return hit[0] if hit else default
    ass = os.path.join(tmp, 'subs.ass')
    open(ass, 'w', encoding='utf-8').write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Kanit SemiBold,75,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,4,2.5,8,30,30,859,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(E) + '\n')

    # ---- 4) ภาพซ้อน (cards.py) · OV_EV = (png, เริ่ม, จบ)
    if CARD_STYLE == 'dream-card':     # ข้อความ/เลขบนการ์ดมาจากบท (Script/สคริปต์_<ฝัน>.md) ไม่ใช้ WARN/LUCK/PAIRS/SINGLES ด้านบน
        sys.path.insert(0, DREAM_CARD); import dreamcard  # noqa: E402
        tall_scroll(dreamcard)   # คัมภีร์ ๔ ข้อ สูงเกือบเต็มจอ ตัวอักษรใหญ่ (ผู้ใช้สั่ง 16 ธ.ค. ตามภาพตัวอย่าง)
        dc = dreamcard.video_layers(HERE, outdir=ovd)
        warn, luck, num, warn_i, luck_i = dc['warn'], dc['luck'], dc['num'], dc['warn_items'], dc['luck_items']
    else:
        warn = cards.list_card(ovd, 'warn', WARN_T, WARN, top=CARD_TOP)
        luck = cards.list_card(ovd, 'luck', LUCK_T, LUCK, top=CARD_TOP)
        num = cards.number_card(ovd, NUM_DREAM, PAIRS, SINGLES, LABEL2, LABEL1)
        warn_i, luck_i = WARN, LUCK
    logo = sorted(f for f in os.listdir(os.path.join(ED, 'logo')) if re.fullmatch(r'title_\d\d\.png', f))[-1]
    hook_logo = cards.shot(f'<img src="{cards.u(os.path.join(ED, "logo", logo))}" style="position:absolute;left:30px;top:150px;width:660px">',
                           os.path.join(ovd, 'hook_logo.png'))
    OV_EV = []   # ไม่มีโลโก้ชื่อตอนแล้ว (ใช้ภาพปกเปิดคลิป)
    def card(sh, layers, items):
        c0, c1 = start[sh] + 0.3, end(sh) - 0.1
        OV_EV.append((unroll(layers[0], os.path.join(tmp, sh + '_unroll.mov')), c0, c0 + UNROLL + 0.05)); UNROLL_AT.append(c0)
        OV_EV.append((layers[0], c0 + UNROLL, c1, 0))
        prev = c0 + UNROLL
        auto = item_cues(vof[sh], items)
        for i, it in enumerate(items):          # ข้อขึ้นตามลำดับ: หาท่อนซับที่มีคำของข้อนี้ หลังเวลาของข้อก่อนหน้า
            key = it.replace(' ', '')[:7]
            hit = [t for t, c in SUBT.get(sh, []) if t >= prev - 0.01 and key in c.replace(' ', '')] or \
                  [t for t, c in SUBT.get(sh, []) if t >= prev - 0.01 and ('หนึ่ง', 'สอง', 'สาม', 'สี่')[i] in c.replace(' ', '')]   # สำรอง: คำนับข้อที่พูด
            prev = max(hit[0] if hit else prev + 1.6, c0 + 0.3)
            v0 = start[sh] + VO_IN                # ข้อขึ้นตรงจังหวะที่เริ่มพูดข้อนี้จริง (ITEM_AT หรือหาจากช่วงเงียบ) ไม่ใช่เวลาประมาณจากซับ
            at = ITEM_AT[sh][i] if sh in ITEM_AT else (auto[i] if auto[i] is not None else prev - v0)
            print(f'  {sh} ข้อ {i + 1}: {at:.2f} วิ ในเสียง (ซับประมาณ {prev - v0:.2f})')
            prev = max(v0 + at - 0.05, c0 + UNROLL)
            OV_EV.append((layers[i + 1], prev, c1))
    card('S06w', warn, warn_i)
    card('S06L', luck, luck_i)
    a, b = start['S07'] + 0.2, end('S07')
    OV_EV.append((unroll(num['base'], os.path.join(tmp, 'S07_unroll.mov'), NUM_ROD_TOP, NUM_ROD_BOT, NUM_PAPER_X), a, a + UNROLL + 0.05)); UNROLL_AT.append(a)
    a += UNROLL                                  # การ์ดเลขคลี่ลงมาก่อน แล้วเลขขึ้น (ผู้ใช้สั่ง 17 ธ.ค.)
    OV_EV += [(num['base'], a, b, 0), (num['pairs'], a + 0.4, b), (num['singles'], a + 1.0, b),
              (cards.note(ovd), start['S07'], total)]
    # โลโก้ลูกค้าเจนลงป้ายในภาพ S08 แล้ว ไม่แปะ sign_logo ทับ (ผู้ใช้สั่ง 15 ธ.ค.) · S08 ไม่มีข้อความ "ลิงก์ใต้คอมเมนต์ / ใครฝันแบบไหน ไปถามในเว็บ" บนจอ (ผู้ใช้สั่งลบ 16 ธ.ค.)

    # ---- 5) เสียง: พากย์ + เพลงสองช่วง (ducking) + SFX
    ins, flt, k, vo_l = ['-i', picture], [], 1, []
    for s in nar:
        ins += ['-i', vof[s]]; ms = int((start[s] + VO_IN) * 1000)
        flt.append(f'[{k}:a]aresample=48000,adelay={ms}|{ms},volume=1.6[v{k}]'); vo_l.append(f'[v{k}]'); k += 1
    flt.append(''.join(vo_l) + f'amix=inputs={len(vo_l)}:normalize=0,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,asplit=2[vo][vo2]')
    split = start['S06w']
    ins += ['-i', MUSIC_DREAM]; flt.append(f'[{k}:a]aresample=48000,atrim=0:{split + 1:.2f},afade=t=in:d=1.0,afade=t=out:st={split - 0.6:.2f}:d=1.2,volume=0.2[m1]'); k += 1
    ins += ['-i', MUSIC_WARM]; ms = int((split - 0.3) * 1000)
    mo = split - 0.3 if MUSIC_WARM == MUSIC_DREAM else 0   # เพลงเดียวทั้งคลิป: ช่วงหลังเล่นต่อจากตำแหน่งเดิม ไม่เริ่มเพลงใหม่
    flt.append(f'[{k}:a]aresample=48000,atrim={mo:.2f}:{mo + total - split + 1:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=1.2,afade=t=out:st={total - split - 1.2:.2f}:d=1.5,adelay={ms}|{ms},volume=0.2[m2]'); k += 1
    sx = []
    for f, at, vol in [(STING, start['S04'], 0.45), (SPARKLE, start['S04'] + 0.2, 0.5),   # ไม่ใช้ whoosh (ผู้ใช้ไม่เอา)
                       (SPARKLE, start['S07'] + 0.6, 0.45)]:
        if os.path.exists(f):
            ins += ['-i', f]; ms = int(at * 1000)
            flt.append(f'[{k}:a]aresample=48000,adelay={ms}|{ms},volume={vol}[x{k}]'); sx.append(f'[x{k}]'); k += 1
    for at in UNROLL_AT if USE_UNROLL_SFX and os.path.exists(UNROLL_SFX) else []:   # กระดาษคลี่ยาวเท่าคัมภีร์คลี่ แล้วเฟดออก
        ins += ['-i', UNROLL_SFX]; ms = int(max(at - 0.05, 0) * 1000)
        flt.append(f'[{k}:a]aresample=48000,atrim={UNROLL_SS}:{UNROLL_SS + UNROLL + 0.35:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st={UNROLL - 0.1:.2f}:d=0.45,adelay={ms}|{ms},volume={UNROLL_VOL}[x{k}]'); sx.append(f'[x{k}]'); k += 1
    flt.append('[m1][m2]amix=inputs=2:normalize=0,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[mus]')
    flt.append('[mus][vo]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=350[musd]')
    flt.append('[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[amb0]')
    flt.append('[amb0][musd][vo2]' + ''.join(sx) + f'amix=inputs={3 + len(sx)}:normalize=0,alimiter=limit=0.95[aout]')
    cur = '0:v'
    for j, (png, t0, t1, *fin) in enumerate(OV_EV):
        if png.endswith('.mov'):                 # ภาพเคลื่อนไหว (คัมภีร์คลี่) เล่นครั้งเดียวเริ่มที่ t0
            ins += ['-i', png]
            flt.append(f'[{k}:v]format=rgba,setpts=PTS+{t0:.3f}/TB[c{j}]')
        else:
            ins += ['-loop', '1', '-framerate', str(FPS), '-t', f'{total:.2f}', '-i', png]
            fi = f'fade=in:st={t0:.2f}:d=0.3:alpha=1,' if (fin[0] if fin else 0.3) else ''
            flt.append(f'[{k}:v]format=rgba,{fi}fade=out:st={t1 - 0.25:.2f}:d=0.25:alpha=1[c{j}]')
        flt.append(f"[{cur}][c{j}]overlay=0:0:enable='between(t,{t0:.2f},{t1:.2f})'[o{j}]")
        cur, k = f'o{j}', k + 1
    fp = lambda p: p.replace('\\', '/').replace(':', r'\:')
    flt.append(f"[{cur}]ass='{fp(ass)}':fontsdir='{fp(os.path.join(KIT, 'fonts'))}':shaping=complex[vout]")
    n = 1
    while os.path.exists(os.path.join(ED, f'เสือ_Draft{n:02d}.mp4')):
        n += 1
    outp = os.path.join(ED, f'เสือ_Draft{n:02d}.mp4')
    run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(flt), '-map', '[vout]', '-map', '[aout]',
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-c:a', 'aac', '-b:a', '192k', '-t', f'{total:.2f}',
         '-movflags', '+faststart', outp])
    json.dump({'segments': segs, 'start': start, 'total': round(total, 2)},
              open(os.path.join(ED, f'Draft{n:02d}_timeline.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'✓ {os.path.relpath(outp, HERE)} ยาว {total:.1f} วิ')
    print('เวลาเริ่ม:', {s: round(v, 1) for s, v in start.items()})
    for g in segs:
        if g['speed'] != 1:
            print(f"~ {g['shot']} ({os.path.basename(g['file'])}): ยืดช้าเป็น {g['speed']:.2f}x")


if __name__ == '__main__':
    main()
