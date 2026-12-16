"""Dreamvdo — เริ่มตอนใหม่ของซีรีส์ "ฝันนี้มีเลข" จากตอนแม่แบบใน Dream Content (ค่าเริ่มต้น 151269_ฝันเห็นคนเสียชีวิต = EP02 ที่ผู้ใช้ผ่านแล้ว)

python "C:/Users/snoyk/OneDrive/Documents/Dream Content/.claude/skills/Dreamvdo/scripts/new_ep.py" EP03 พญานาค "ฝันเห็นพญานาค" FNML03 [--from <โฟลเดอร์แม่แบบใน Dream Content>]

สร้าง Dream Content/<วดป พ.ศ.>_<ชื่อฝัน>/ (ผู้ใช้สั่ง 15 ธ.ค.: งานทุกชิ้นเก็บใน Dream Content ไม่เก็บใน VDE)
คัดลอก: gen.py vid.py voice.py logo.py edit.py (ชี้เครื่องมือ VDE อยู่แล้ว) · ชีตแม่จันทร์ชุดอยุธยา + ภาพอ้างอิงโลโก้ป้าย จาก kit/sheets/
สร้างว่าง: prompts/ prompts_video/ refs.json narration.json storyboard.json (โครงช่วงมาตรฐาน) · ไม่เสียเงิน
หลังจากนี้: แก้ CHAR_REFS / REF_FILE ใน gen.py ตามตัวละครของตอน · เขียน prompts · กรอก storyboard.json · แก้ส่วน "ข้อความ" และ "ตารางช็อต" ใน edit.py
"""
import datetime, json, os, re, shutil, sys

DC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
SHEETS = os.path.join(DC, 'kit', 'sheets')
DEFAULT_SRC = '151269_ฝันเห็นคนเสียชีวิต'
EPS = os.path.join(DC, 'ทำนายฝัน')   # ทุกตอนเก็บใน Dream Content/ทำนายฝัน/ (ผู้ใช้สั่ง 15 ธ.ค.)


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if '--from' in sys.argv:
        a.remove(sys.argv[sys.argv.index('--from') + 1])
    if len(a) < 4:
        sys.exit(__doc__)
    ep, slug, dream, tag = a[:4]
    src = sys.argv[sys.argv.index('--from') + 1] if '--from' in sys.argv else DEFAULT_SRC
    t = datetime.date.today()
    folder = f'{t.day:02d}{t.month:02d}{(t.year + 543) % 100:02d}_{dream}'
    S, D = os.path.join(EPS, src), os.path.join(EPS, folder)
    if os.path.exists(D):
        sys.exit(f'! มีโฟลเดอร์ {D} อยู่แล้ว')
    edit = open(os.path.join(S, 'edit.py'), encoding='utf-8').read()
    old_dream = edit.split("DREAM = '")[1].split("'")[0]
    old_slug = re.search(r"f'([^'{]+)_Draft\{", edit).group(1)
    old_tag = re.search(r"'(FNML\d+)'", open(os.path.join(S, 'vid.py'), encoding='utf-8').read()).group(1)
    for d in ['prompts', 'prompts_video', 'out', 'out_video', 'Edit', os.path.join('เสียง', 'บรรยาย')]:
        os.makedirs(os.path.join(D, d), exist_ok=True)
    for f in ['gen.py', 'vid.py', 'voice.py', 'logo.py', 'edit.py']:
        s = open(os.path.join(S, f), encoding='utf-8').read()
        s = (s.replace(src, folder).replace(old_dream, dream).replace(f'{old_slug}_Draft', f'{slug}_Draft')
              .replace(old_tag, tag))
        open(os.path.join(D, f), 'w', encoding='utf-8').write(s)
    shutil.copy2(os.path.join(SHEETS, 'C01_Jan_CS_อยุธยา.png'), os.path.join(D, 'out', 'C01_Jan_CS.png'))
    shutil.copy2(os.path.join(SHEETS, 'C01_Jan_CS_อยุธยา.txt'), os.path.join(D, 'prompts', 'C01_Jan_CS.txt'))
    shutil.copy2(os.path.join(SHEETS, '_LOGO_ref.png'), os.path.join(D, 'out', '_LOGO_ref.png'))
    json.dump({}, open(os.path.join(D, 'refs.json'), 'w'))
    nar = {'S01': '[intrigued] <ฮุกชวนสงสัย ห้ามขึ้นต้น ฝันเห็น/ฝันว่า ห้ามอ่านชื่อตอน ไม่ซ้ำตอนอื่น>', 'S02': '[warm, storytelling] <เล่าเข้าเหตุการณ์ตรงๆ ห้ามขึ้นต้น คืนนั้น ข้าฝันว่า>',
           'S03': '…', 'S04': '[shocked] …', 'S05': '[gasping, then puzzled] <จังหวะตื่นที่ต่อจากปมของตอนนี้ + คำถาม · ห้ามใช้ประโยคเดิม ก็สะดุ้งตื่น ฝันแบบนี้หมายความว่าอะไร>',
           'S06': '[gentle, reassuring] ตามความเชื่อโบราณ … (ลบถ้าบทไม่มี)', 'S06w': '[clear, serious] … ระวังสี่เรื่องเจ้าค่ะ || หนึ่ง … || สอง … || สาม … || สี่ …',
           'S06L': '[brighter, hopeful] ส่วนโชคลาภ ก็มีสี่เรื่องเจ้าค่ะ || หนึ่ง … || สอง … || สาม … || สี่ …', 'S07': '[excited] ส่วนเลขนำโชคจาก… สองตัว … || สามตัว … จดไว้เลยเจ้าค่ะ',
           'S08': '[friendly, cheerful] ใครฝันแบบไหน ไปถามในเว็บได้เลย ลิงก์อยู่ใต้คอมเมนต์เจ้าค่ะ!'}
    json.dump(nar, open(os.path.join(D, 'narration.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # สตอรี่บอร์ดรายช็อต (ผู้ใช้สั่ง 15 ธ.ค.): เติม time / scene / action / screen / sound ทุกช่วงก่อน approvals.py request
    blank = lambda shot, img, nar, screen: {'shot': shot, 'img': img, 'nar': nar, 'time': '', 'scene': '', 'action': '', 'screen': screen, 'sound': ''}
    sb = {'title': f'{ep} {dream}', 'shots': [
        blank('ปก · 0.5 วิ', 'COVER', '', 'ภาพปก Edit/cover/cover_NN.png (dream-cover) · ไม่มีเสียง ไม่มีซับ'), blank('S01 · Hook', 'S01', 'S01', 'ซับล่าง · ไม่มีโลโก้ชื่อตอน'), blank('S02 · เล่าฝัน', 'S02', 'S02', 'ซับ'),
        blank('S03 · เล่าฝัน', 'S03', 'S03', 'ซับ'), blank('S04 · พีคของฝัน', 'S04', 'S04', 'ซับ'),
        blank('S05 · ตื่น', 'S05', 'S05', 'ซับ · ห้ามมีคำโปรยลอย'), blank('S06 · ความเชื่อโบราณ (ลบถ้าบทไม่มี)', 'S06a', 'S06', 'การ์ด 2 ข้อ ครึ่งบน · ไม่มีซับ'),
        blank('S06w · ระวัง ๔ เรื่อง', 'S06b', 'S06w', 'การ์ด 4 ข้อ ครึ่งบน · ไม่มีซับ'), blank('S06L · โชคลาภ ๔ เรื่อง', 'S06c', 'S06L', 'การ์ด 4 ข้อ ครึ่งบน · ไม่มีซับ'),
        blank('S07 · เลขนำโชค', 'S06c', 'S07', 'การ์ดเลข สองตัว / สามตัว + เพื่อความบันเทิง · ไม่มีซับ'),
        blank('S08 · ปิดท้าย', 'S08', 'S08', '“ใครฝันแบบไหน ถามในเว็บได้เลย / ลิงก์ใต้คอมเมนต์” + เพื่อความบันเทิง · มีซับ (โลโก้หวยเจ๊ไฝเป็นตัวอักษรไม้แกะบนป้ายในภาพ)')]}
    json.dump(sb, open(os.path.join(D, 'storyboard.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'✓ {D}\n  สคริปต์จาก {src} · {old_tag} → {tag} · {old_dream} → {dream} · Draft {old_slug} → {slug}')
    print('  ต่อไป: gen.py CHAR_REFS → prompts/ refs.json → narration.json → storyboard.json → gen.py chars/board → approvals.py request')


if __name__ == '__main__':
    main()
