"""Dreamvdo-v2 — เริ่มตอนใหม่ของซีรีส์ "ฝันนี้มีเลข" จากตอนแม่แบบใน Dream Content (ค่าเริ่มต้น 161269_ฝันว่าโดนหมากัด = EP07 ที่แก้ตามผู้ใช้ 16 ธ.ค.: ปกเปิดคลิป ชื่อตอนหลังฝันจบ ซับตรึง คัมภีร์ใหญ่คลี่ลง ข้อขึ้นตรงเสียง)

python "C:/Users/snoyk/OneDrive/Documents/Dream Content/.claude/skills/Dreamvdo-v2/scripts/new_ep.py" EP03 พญานาค "ฝันเห็นพญานาค" FNML03 [--from <โฟลเดอร์แม่แบบใน Dream Content>]

สร้าง Dream Content/<วดป พ.ศ.>_<ชื่อฝัน>/ (ผู้ใช้สั่ง 15 ธ.ค.: งานทุกชิ้นเก็บใน Dream Content ไม่เก็บใน VDE)
คัดลอก: gen.py vid.py voice.py logo.py edit.py (ชี้เครื่องมือ VDE อยู่แล้ว) · ชีตแม่จันทร์ชุดอยุธยา + ภาพอ้างอิงโลโก้ป้าย จาก kit/sheets/
สร้างว่าง: prompts/ prompts_video/ refs.json narration.json storyboard.json (โครงช่วงมาตรฐาน) · ไม่เสียเงิน
หลังจากนี้: แก้ CHAR_REFS / REF_FILE ใน gen.py ตามตัวละครของตอน · เขียน prompts · กรอก storyboard.json · แก้ส่วน "ข้อความ" และ "ตารางช็อต" ใน edit.py
"""
import datetime, json, os, re, shutil, sys

DC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
SHEETS = os.path.join(DC, 'kit', 'sheets')
DEFAULT_SRC = '161269_ฝันว่าโดนหมากัด'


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
    S, D = os.path.join(DC, src), os.path.join(DC, folder)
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
        if f == 'edit.py':   # Dreamvdo-v2: การ์ด S06/S07 ในวิดีโอใช้ dream-card (ผู้ใช้สั่ง 16 ธ.ค. "ใช้อันใหม่ที่ส่งให้") · ช่วงปิดท้ายไม่มีซับ
            s = s.replace("import cards  # noqa: E402",
                          "sys.path.insert(0, os.path.join(os.path.dirname(HERE), '.claude', 'skills', 'Dreamvdo-v2', 'scripts'))\n"
                          "import cards_v2 as cards  # noqa: E402   (Dreamvdo-v2: shot/shade/note/caption · การ์ด S06/S07 มาจาก dream-card)")
            dc_dir = "os.path.join(os.path.dirname(HERE), '.claude', 'skills', 'Dreamvdo-v2', 'scripts')"
            if re.search(r"^CARD_STYLE = ", s, flags=re.M):
                s = re.sub(r"^CARD_STYLE = .*$", "CARD_STYLE = 'dream-card'   # Dreamvdo-v2: การ์ดจาก dream-card (ข้อความ/เลขอ่านจากบท)", s, flags=re.M)
                s = re.sub(r"^DREAM_CARD = .*$", "DREAM_CARD = " + dc_dir, s, flags=re.M)
            else:   # แม่แบบรุ่นเก่า: ใส่ตัวเลือกการ์ด dream-card แทน 3 บรรทัด cards.list_card / number_card
                s = s.replace("import cards_v2 as cards", "CARD_STYLE = 'dream-card'\nDREAM_CARD = " + dc_dir + "\nimport cards_v2 as cards", 1)
                s = re.sub(r"^(\s*)warn = cards\.list_card\(.*\n\s*luck = cards\.list_card\(.*\n\s*num = cards\.number_card\(.*$",
                           lambda m: (f"{m.group(1)}sys.path.insert(0, DREAM_CARD); import dreamcard  # noqa: E402\n"
                                      f"{m.group(1)}dc = dreamcard.video_layers(HERE, outdir=ovd)   # ข้อความ/เลขมาจากบท Script/สคริปต์_<ฝัน>.md\n"
                                      f"{m.group(1)}warn, luck, num, WARN, LUCK = dc['warn'], dc['luck'], dc['num'], dc['warn_items'], dc['luck_items']"),
                           s, count=1, flags=re.M)
            s = re.sub(r"^ITEM_AT = .*$", "ITEM_AT = {}", s, flags=re.M)   # เวลาข้อคัมภีร์ที่วัดมือของตอนแม่แบบ ไม่ใช้กับตอนใหม่
            s = re.sub(r"^NOSUB = .*$", "NOSUB = {'S06w', 'S06L', 'S07', 'S08'}        # ช่วงการ์ด + ปิดท้าย ไม่ใส่ซับ (ผู้ใช้สั่ง)", s, flags=re.M)
            if 'cards_v2' not in s or 'dreamcard.video_layers' not in s or "CARD_STYLE = 'dream-card'" not in s:
                sys.exit('! แก้ edit.py ให้ใช้ dream-card ไม่สำเร็จ — ตรวจส่วน "ภาพซ้อน" ในตอนแม่แบบ')
        open(os.path.join(D, f), 'w', encoding='utf-8').write(s)
    shutil.copy2(os.path.join(SHEETS, 'C01_Jan_CS_อยุธยา.png'), os.path.join(D, 'out', 'C01_Jan_CS.png'))
    shutil.copy2(os.path.join(SHEETS, 'C01_Jan_CS_อยุธยา.txt'), os.path.join(D, 'prompts', 'C01_Jan_CS.txt'))
    shutil.copy2(os.path.join(SHEETS, '_LOGO_ref.png'), os.path.join(D, 'out', '_LOGO_ref.png'))
    json.dump({}, open(os.path.join(D, 'refs.json'), 'w'))
    # S01 = ประโยคชื่อตอน เล่นหลังฝันจบ (หลัง S05) ไม่มี "ฟังข้าเล่าก่อน" · S06w/S06L ขึ้นท่อนใหม่ || ทุกข้อ ให้ข้อบนคัมภีร์ขึ้นตรงเสียง (ผู้ใช้สั่ง 16 ธ.ค.)
    nar = {'S01': '[intrigued, hushed] <ชื่อตอน…> <ด้านร้าย> หรือ<ด้านดี>?', 'S02': '[warm, storytelling] คืนนั้น ข้าฝันว่า…',
           'S03': '…', 'S04': '[shocked] …', 'S05': '[gasping, then puzzled] …สะดุ้งตื่น! ฝันแบบนี้ หมายความว่าอะไร?',
           'S06': '[gentle, reassuring] ตามความเชื่อโบราณ … (ลบถ้าบทไม่มี)', 'S06w': '[clear, serious] … ระวังสี่เรื่องเจ้าค่ะ || หนึ่ง … || สอง … || สาม … || สี่ …',
           'S06L': '[brighter, hopeful] ส่วนโชคลาภ ก็มีสี่เรื่องเจ้าค่ะ || หนึ่ง … || สอง … || สาม … || สี่ …', 'S07': '[excited] ส่วนเลขนำโชคจาก… สองตัว … || สามตัว … จดไว้เลยเจ้าค่ะ',
           'S08': '[friendly, cheerful] ใครฝันแบบไหน ไปถามในเว็บได้เลย ลิงก์อยู่ใต้คอมเมนต์เจ้าค่ะ!'}
    json.dump(nar, open(os.path.join(D, 'narration.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # สตอรี่บอร์ดรายช็อต (ผู้ใช้สั่ง 15 ธ.ค.): เติม time / scene / action / screen / sound ทุกช่วงก่อน approvals.py request
    blank = lambda shot, img, nar, screen: {'shot': shot, 'img': img, 'nar': nar, 'time': '', 'scene': '', 'action': '', 'screen': screen, 'sound': ''}
    sb = {'title': f'{ep} {dream}', 'shots': [
        blank('ปก · 0.5 วิ', 'COVER', '', 'ภาพปก Edit/cover/cover_NN.png (dream-cover) · ไม่มีเสียงพากย์ ไม่มีซับ'),
        blank('S02 · เล่าฝัน', 'S02', 'S02', 'ซับ'),
        blank('S03 · เล่าฝัน', 'S03', 'S03', 'ซับ'), blank('S04 · พีคของฝัน', 'S04', 'S04', 'ซับ'),
        blank('S05 · ตื่น', 'S05', 'S05', 'ซับ · ห้ามมีคำโปรยลอย'),
        blank('S01 · ชื่อตอน (หลังฝันจบ)', 'S01', 'S01', 'ซับ · ภาพผู้ฝันตื่นแล้วในมุ้ง (ต่อจากช็อตตื่น) · ไม่มีโลโก้ชื่อตอน'), blank('S06 · ความเชื่อโบราณ (ลบถ้าบทไม่มี)', 'S06a', 'S06', 'การ์ด 2 ข้อ ครึ่งบน · ไม่มีซับ'),
        blank('S06w · ระวัง ๔ เรื่อง', 'S06b', 'S06w', 'การ์ด 4 ข้อ ครึ่งบน · ไม่มีซับ'), blank('S06L · โชคลาภ ๔ เรื่อง', 'S06c', 'S06L', 'การ์ด 4 ข้อ ครึ่งบน · ไม่มีซับ'),
        blank('S07 · เลขนำโชค', 'S06c', 'S07', 'การ์ดเลข dream-card: ชื่อฝัน / สองตัว 3 ชุด / สามตัว 3 ชุด (จากบท) + เพื่อความบันเทิง · ไม่มีซับ'),
        blank('S08 · ปิดท้าย', 'S08', 'S08', '“ใครฝันแบบไหน ถามในเว็บได้เลย / ลิงก์ใต้คอมเมนต์” + เพื่อความบันเทิง · ไม่มีซับ (โลโก้หวยเจ๊ไฝเป็นตัวอักษรไม้แกะบนป้ายในภาพ)')]}
    json.dump(sb, open(os.path.join(D, 'storyboard.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'✓ {D}\n  สคริปต์จาก {src} · {old_tag} → {tag} · {old_dream} → {dream} · Draft {old_slug} → {slug}')
    print('  ต่อไป: gen.py CHAR_REFS → prompts/ refs.json → narration.json → storyboard.json → gen.py chars/board → approvals.py request')


if __name__ == '__main__':
    main()
