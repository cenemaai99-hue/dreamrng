"""ยืนยันสตอรี่บอร์ด → ผลิตวิดีโอ ของซีรีส์ "ฝันนี้มีเลข" (ผู้ใช้สั่ง 15 ธ.ค.)

flow: ผู้ใช้สั่งทำสตอรี่บอร์ดเอง → request (ส่งภาพ + ปุ่ม ✅ ผ่าน / ✏️ แก้ ให้ snoy, Jam) + ถามในแชท Claude
      → ยืนยันทางไหนก่อนใช้ทางนั้น (approve ในแชท หรือกดปุ่มใน Telegram → poll)
      → claim (ใครจองได้ก่อนคนนั้นผลิต ไม่ผลิตซ้ำ) → ผลิต → done (ส่งวิดีโอถึง snoy, Jam ทางแชทส่วนตัว)

python approvals.py request <EP> --dir <โฟลเดอร์ตอน> --title "<ชื่อตอน>"   # หลังสตอรี่บอร์ดเสร็จ
python approvals.py poll                         # อ่านการกดปุ่มใน Telegram
python approvals.py approve <EP> [--by chat]     # ผู้ใช้ตอบ "ผ่าน" ในแชท Claude
python approvals.py fix <EP> ["สิ่งที่ต้องแก้"]   # ผู้ใช้ขอแก้สตอรี่บอร์ด
python approvals.py claim <EP>                   # จองผลิต (exit 1 ถ้าจองไม่ได้)
python approvals.py claim-next                   # จองตอนที่ผ่านแล้วตอนแรก · พิมพ์ "EP<TAB>dir" หรือ "ไม่มีงาน"
python approvals.py done <EP> --video <mp4>      # ผลิตเสร็จ ส่งวิดีโอ
python approvals.py failed <EP> "<สาเหตุ>"        # ผลิตไม่สำเร็จ แจ้ง snoy, Jam
python approvals.py status
"""
import json, os, sys, time
from datetime import datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import telegram_notify as tg

STATE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'production', 'approvals.json')
LOCK = STATE + '.lock'
# ผู้ใช้ยกเลิกการส่งสตอรี่บอร์ดเข้า Telegram (15 ธ.ค.) · ยืนยันในแชท Claude เท่านั้น · ตั้ง True เมื่อผู้ใช้สั่งเปิดอีก
TELEGRAM_STORYBOARD = False
now = lambda: datetime.now().strftime('%Y-%m-%d %H:%M')


class locked:
    def __enter__(self):
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        for _ in range(100):
            try:
                self.fd = os.open(LOCK, os.O_CREAT | os.O_EXCL); return self
            except FileExistsError:
                if time.time() - os.path.getmtime(LOCK) > 120:
                    os.remove(LOCK)
                time.sleep(0.2)
        sys.exit('! approvals.json ถูกล็อกอยู่')

    def __exit__(self, *a):
        os.close(self.fd); os.remove(LOCK)


def load():
    return json.load(open(STATE, encoding='utf-8')) if os.path.exists(STATE) else {'eps': {}, 'seen': []}


def save(d):
    json.dump(d, open(STATE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def board_sheet(ep_dir):
    """แผ่นสตอรี่บอร์ด: มี storyboard.json → แผ่นรายช็อตพร้อม Action + บทพากย์ (tools/storyboard.py)
    ไม่มี → รวมภาพ out/S*.png เป็นแผ่นเดียว 5 คอลัมน์ (แบบเก่า)"""
    if os.path.exists(os.path.join(ep_dir, 'storyboard.json')):
        import storyboard
        return storyboard.build(ep_dir)
    from PIL import Image, ImageDraw
    out = os.path.join(ep_dir, 'out')
    names = sorted(n for n in os.listdir(out) if n.endswith('.png') and (n.startswith('S') or n.startswith('ปก')))
    if not names:
        sys.exit(f'! ไม่พบภาพสตอรี่บอร์ดใน {out}')
    W, H, cols = 216, 384, 5
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * W, rows * (H + 26)), (21, 17, 43))
    d = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        im = Image.open(os.path.join(out, n)).convert('RGB'); im.thumbnail((W, H))
        x, y = (i % cols) * W, (i // cols) * (H + 26)
        sheet.paste(im, (x + (W - im.width) // 2, y))
        d.text((x + 6, y + H + 6), n[:-4], fill=(245, 238, 221))
    p = os.path.join(ep_dir, 'storyboard_sheet.jpg'); sheet.save(p, quality=88)
    return p, len(names)


def notify_private(text, **kw):
    return tg.send(text, private_only=True, **kw)


def cmd_request(ep, ep_dir, title):
    sheet, n = board_sheet(ep_dir)
    with locked():
        d = load(); d['eps'][ep] = {'status': 'storyboard_ready', 'dir': os.path.abspath(ep_dir), 'title': title,
                                    'at': now(), 'log': [f'{now()} สตอรี่บอร์ดเสร็จ {n} ภาพ']}; save(d)
    if TELEGRAM_STORYBOARD:
        notify_private(f'🎬 สตอรี่บอร์ดเสร็จ: {ep} {title}\n{n} ภาพ · กด ✅ ผ่าน = เริ่มทำเสียงและวิดีโอ (~$3)\n'
                       f'หรือตอบในแชท Claude ก็ได้ · ทางไหนตอบก่อนใช้ทางนั้น',
                       photo=sheet, buttons=[[('✅ ผ่าน ผลิตวิดีโอ', f'ok:{ep}'), ('✏️ แก้', f'fix:{ep}')]])
    print(f'แผ่นสตอรี่บอร์ด: {sheet}')


def set_status(ep, status, by, note=''):
    with locked():
        d = load(); e = d['eps'].get(ep)
        if not e:
            sys.exit(f'! ไม่รู้จัก {ep} — ต้อง request ก่อน')
        if status in ('approved', 'fix') and e['status'] != 'storyboard_ready':
            print(f'{ep} สถานะ {e["status"]} อยู่แล้ว ไม่เปลี่ยน'); return None
        e['status'] = status; e['by'] = by; e['note'] = note
        e['log'].append(f'{now()} {status} โดย {by} {note}'.strip()); save(d)
        return e


def cmd_poll():
    tok = tg.token()
    subs = tg.subscribers(tok)
    allowed = {k for k in subs if not k.startswith('-')}
    with locked():
        d = load(); seen = set(d.get('seen', [])); todo = []
        for u in tg.api(tok, 'getUpdates').get('result', []):
            q = u.get('callback_query')
            if not q or u['update_id'] in seen:
                continue
            seen.add(u['update_id']); todo.append(q)
        d['seen'] = sorted(seen)[-500:]; save(d)
    for q in todo:
        who = str(q['from']['id']); name = q['from'].get('first_name', who)
        act, _, ep = (q.get('data') or '').partition(':')
        if ep not in load()['eps']:
            tg.api(tok, 'answerCallbackQuery', {'callback_query_id': q['id'], 'text': 'ไม่พบงานนี้'}); continue
        if who not in allowed:
            tg.api(tok, 'answerCallbackQuery', {'callback_query_id': q['id'], 'text': 'ไม่มีสิทธิ์ยืนยัน'}); continue
        e = set_status(ep, 'approved' if act == 'ok' else 'fix', f'Telegram:{name}')
        msg = ('รับแล้ว ✅ จะเริ่มผลิตภายใน ~15 นาที' if act == 'ok' else 'รับแล้ว ✏️ สั่งแก้ในแชท Claude ได้เลย') if e \
            else 'ตอนนี้ตัดสินไปแล้ว'
        tg.api(tok, 'answerCallbackQuery', {'callback_query_id': q['id'], 'text': msg})
        if e:
            notify_private(f'{"✅" if act == "ok" else "✏️"} {name} {"กดผ่าน" if act == "ok" else "ขอแก้"} {ep} {e["title"]}'
                           + (' · เริ่มผลิตวิดีโอรอบตรวจถัดไป' if act == 'ok' else ' · รอสั่งแก้ในแชท Claude'))
            print(f'{ep}: {e["status"]} โดย {name}')
    if not todo:
        print('ไม่มีการกดปุ่มใหม่')


def cmd_claim(ep=None):
    with locked():
        d = load()
        cands = [ep] if ep else [k for k, v in sorted(d['eps'].items(), key=lambda x: x[1]['at']) if v['status'] == 'approved']
        for k in cands:
            e = d['eps'].get(k)
            if e and e['status'] == 'approved':
                e['status'] = 'producing'; e['log'].append(f'{now()} เริ่มผลิต'); save(d)
                print(f'{k}\t{e["dir"]}'); return k
    if ep:
        print(f'! จอง {ep} ไม่ได้ (สถานะ: {d["eps"].get(ep, {}).get("status", "ไม่มี")})'); sys.exit(1)
    print('ไม่มีงาน')


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    a = sys.argv[1:]
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    cmd = a[0] if a else 'status'
    if cmd == 'request':
        cmd_request(a[1], opt('--dir'), opt('--title') or '')
    elif cmd == 'poll':
        cmd_poll()
    elif cmd == 'approve':
        e = set_status(a[1], 'approved', opt('--by') or 'chat')
        if e and TELEGRAM_STORYBOARD:
            notify_private(f'✅ ยืนยันในแชท Claude แล้ว: {a[1]} {e["title"]} · เริ่มผลิตวิดีโอ')
    elif cmd == 'fix':
        set_status(a[1], 'fix', 'chat', ' '.join(a[2:]))
    elif cmd == 'claim':
        cmd_claim(a[1])
    elif cmd == 'claim-next':
        cmd_claim()
    elif cmd == 'done':
        e = set_status(a[1], 'done', 'producer')
        notify_private(f'🎉 วิดีโอเสร็จแล้ว: {a[1]} {e["title"]}', video=opt('--video'))
    elif cmd == 'failed':
        e = set_status(a[1], 'failed', 'producer', ' '.join(a[2:]))
        notify_private(f'⚠️ ผลิตไม่สำเร็จ: {a[1]} {e["title"]}\n{" ".join(a[2:])}')
    else:
        for k, v in load()['eps'].items():
            print(f'{k}\t{v["status"]}\t{v["title"]}\t{v["log"][-1]}')


if __name__ == '__main__':
    main()
