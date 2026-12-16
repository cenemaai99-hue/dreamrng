"""แจ้งเตือนผ่าน Telegram bot @Dreamnft258bot

python telegram_notify.py --test                          # ทดสอบส่งข้อความ (ถึงทุกคนที่รับแจ้งเตือน)
python telegram_notify.py --list                          # ดูรายชื่อคนที่รับแจ้งเตือน
python telegram_notify.py "ข้อความ" [--file <ไฟล์>] [--photo <png>] [--video <mp4>] [--private]
    # --private = ส่งเฉพาะแชทส่วนตัว (snoy, Jam) ไม่ส่งเข้ากลุ่ม/Topic

token: env TELEGRAM_BOT_TOKEN หรือ ~/.claude/secrets/telegram_token.dpapi (ตั้งด้วย set-telegram-key.ps1) · ไม่พิมพ์ token ออกจอ
ผู้รับ: ทุกแชทส่วนตัวที่ทักบอท + ห้อง/Topic ในกลุ่มที่มีคนพิมพ์ /start@Dreamnft258bot ในห้องนั้น · /stop = เลิกรับ (พิมพ์ในห้องนั้น) · รายชื่อใน ~/.claude/secrets/telegram_subscribers.json · env TELEGRAM_CHAT_ID = ส่งถึงแชทเดียว
"""
import json, mimetypes, os, subprocess, sys, urllib.request, uuid

SEC = os.path.join(os.path.expanduser('~'), '.claude', 'secrets')
TOKEN_FILE, CHAT_FILE = os.path.join(SEC, 'telegram_token.dpapi'), os.path.join(SEC, 'telegram_chat_id.txt')


def token():
    t = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip()
    if t:
        return t
    if not os.path.exists(TOKEN_FILE):
        sys.exit(f'! ไม่พบ Telegram token — ให้ผู้ใช้รัน pwsh -File "{os.path.join(SEC, "set-telegram-key.ps1")}"')
    r = subprocess.run(['pwsh', '-NoProfile', '-Command',
                        f"ConvertTo-SecureString (Get-Content '{TOKEN_FILE}' -Raw) | ConvertFrom-SecureString -AsPlainText"],
                       capture_output=True, text=True)
    if r.returncode or not r.stdout.strip():
        sys.exit('! ถอดรหัส telegram_token.dpapi ไม่ได้ — ตั้งใหม่ด้วย set-telegram-key.ps1')
    return r.stdout.strip()


def api(tok, method, data=None, files=None):
    url = f'https://api.telegram.org/bot{tok}/{method}'
    if files:
        b = uuid.uuid4().hex; body = b''
        for k, v in (data or {}).items():
            body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        for k, path in files.items():
            name = os.path.basename(path)
            body += (f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{name}"\r\n'
                     f'Content-Type: {mimetypes.guess_type(name)[0] or "application/octet-stream"}\r\n\r\n').encode()
            body += open(path, 'rb').read() + b'\r\n'
        body += f'--{b}--\r\n'.encode()
        req = urllib.request.Request(url, body, {'Content-Type': f'multipart/form-data; boundary={b}'})
    else:
        req = urllib.request.Request(url, json.dumps(data or {}).encode(), {'Content-Type': 'application/json'})
    try:
        return json.load(urllib.request.urlopen(req, timeout=600 if files else 60))   # อัปโหลดวิดีโอใหญ่ต้องใช้เวลานาน
    except urllib.error.HTTPError as e:
        sys.exit(f'! Telegram {method} ล้มเหลว HTTP {e.code}: {e.read().decode(errors="replace")[:300]}')


def video_meta(video):
    """กว้าง สูง ความยาว + ภาพปก 9:16 ให้ Telegram แสดงคลิปแนวตั้งเต็มกรอบ (ไม่ส่งค่าพวกนี้ = Telegram ครอปพรีวิวเป็นสี่เหลี่ยม)"""
    meta = {}
    try:
        r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                            'stream=width,height:format=duration', '-of', 'json', video], capture_output=True, text=True)
        j = json.loads(r.stdout)
        st = j['streams'][0]
        meta = {'width': st['width'], 'height': st['height'], 'duration': int(float(j['format']['duration']) + 0.5)}
        thumb = os.path.splitext(video)[0] + '_thumb.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '1.5', '-i', video, '-frames:v', '1',
                        '-vf', 'scale=180:320', '-q:v', '4', thumb], capture_output=True)
        if os.path.exists(thumb):
            meta['_thumb'], meta['_thumbpath'] = True, thumb
    except Exception:
        pass
    return meta


def tg_copy(video, limit_mb=15):
    """ไฟล์สำหรับส่ง Telegram เท่านั้น: ถ้าใหญ่เกิน limit_mb บีบเป็นสำเนาเล็ก (~1 Mbps) ใน temp · ต้นฉบับไม่ถูกแตะ
    (ผู้ใช้สั่ง 16 ธ.ค. เพราะอัปโหลด 30–45 MB ช้ามาก) · บีบไม่ได้ = ส่งต้นฉบับ"""
    if os.path.getsize(video) <= limit_mb * 1024 * 1024:
        return video
    import tempfile
    out = os.path.join(tempfile.gettempdir(), 'tg_' + uuid.uuid4().hex[:8] + '_' + os.path.basename(video))
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-c:v', 'libx264', '-preset', 'veryfast',
                        '-crf', '26', '-maxrate', '1100k', '-bufsize', '2200k', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', out], capture_output=True)
    if r.returncode or not os.path.exists(out) or os.path.getsize(out) >= os.path.getsize(video):
        return video
    return out


SUBS_FILE = os.path.join(SEC, 'telegram_subscribers.json')


def subscribers(tok):
    """ทุกคน/กลุ่มที่ทักบอท (เช่น /start) ได้รับแจ้งเตือน · พิมพ์ /stop หาบอท = เลิกรับ
    รายชื่อเก็บใน telegram_subscribers.json (Telegram เก็บข้อความเข้าบอทไว้แค่ 24 ชม. จึงต้องจดไว้เอง)"""
    if os.environ.get('TELEGRAM_CHAT_ID', '').strip():
        return {os.environ['TELEGRAM_CHAT_ID'].strip(): 'env'}
    subs = json.load(open(SUBS_FILE, encoding='utf-8')) if os.path.exists(SUBS_FILE) else {}
    if not subs and os.path.exists(CHAT_FILE):
        subs[open(CHAT_FILE).read().strip()] = 'เจ้าของบอท'
    for u in api(tok, 'getUpdates').get('result', []):
        m = u.get('message') or u.get('channel_post') or {}
        mem = u.get('my_chat_member') or {}
        c = m.get('chat') or mem.get('chat') or {}
        if not c.get('id'):
            continue
        text = (m.get('text') or '').strip().lower()
        thread = m.get('message_thread_id') if m.get('is_topic_message') else None
        cid = f"{c['id']}:{thread}" if thread else str(c['id'])
        topic = ((m.get('reply_to_message') or {}).get('forum_topic_created') or {}).get('name')
        name = (c.get('title') or c.get('first_name') or c.get('username') or '') + (f' › {topic or thread}' if thread else '')
        if mem.get('new_chat_member', {}).get('status') in ('kicked', 'left'):   # ถูกเอาออกจากแชท/กลุ่ม
            for k in [k for k in subs if k.split(':')[0] == str(c['id'])]:
                subs.pop(k)
        elif text.startswith('/stop'):
            subs.pop(cid, None)
        elif c.get('type') == 'private' or text.startswith('/start'):
            # กลุ่ม: สมัครเฉพาะห้อง/Topic ที่มีคนพิมพ์ /start (ไม่ส่งลง General เอง)
            subs[cid] = name
    json.dump(subs, open(SUBS_FILE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if not subs:
        sys.exit('! ยังไม่มีใครทักบอท — ให้ผู้ใช้ส่ง /start หา @Dreamnft258bot ใน Telegram ก่อน แล้วรันใหม่')
    return subs


def send(text, file=None, photo=None, video=None, buttons=None, private_only=False, tok=None):
    """ส่งถึงผู้รับทุกคน (private_only = เฉพาะแชทส่วนตัว ไม่ส่งเข้ากลุ่ม/Topic)
    buttons = [[(ข้อความปุ่ม, callback_data), ...], ...] แนบกับข้อความ (หรือภาพ ถ้ามี photo)"""
    tok = tok or token()
    ok, bad = [], []
    markup = json.dumps({'inline_keyboard': [[{'text': t, 'callback_data': d} for t, d in row] for row in buttons]},
                        ensure_ascii=False) if buttons else None
    send_video = tg_copy(video) if video else None
    video_id = None   # อัปโหลดครั้งแรกแล้วใช้ file_id ส่งต่อคนอื่น ไม่อัปโหลดซ้ำ
    for cid, name in subscribers(tok).items():
        if private_only and cid.startswith('-'):
            continue
        try:
            dest = {'chat_id': cid.split(':')[0]}
            if ':' in cid:
                dest['message_thread_id'] = cid.split(':')[1]   # Topic ในกลุ่ม
            mk = {'reply_markup': markup} if markup else {}
            if photo:
                api(tok, 'sendPhoto', {**dest, 'caption': text[:1000], **mk}, {'photo': photo})
            else:
                api(tok, 'sendMessage', {**dest, 'text': text[:4000], **mk})
            if video:
                if video_id:
                    api(tok, 'sendVideo', {**dest, 'video': video_id, 'supports_streaming': True})
                elif os.path.getsize(send_video) < 49 * 1024 * 1024:   # bot ส่งได้ไม่เกิน 50 MB
                    meta, files = video_meta(send_video), {'video': send_video}
                    if meta.pop('_thumb', None):
                        files['thumbnail'] = meta['_thumbpath'] if '_thumbpath' in meta else None
                    meta.pop('_thumbpath', None)
                    files = {k: v for k, v in files.items() if v}
                    r = api(tok, 'sendVideo', {**dest, 'supports_streaming': 'true', **meta}, files)
                    video_id = ((r or {}).get('result') or {}).get('video', {}).get('file_id')
                else:
                    api(tok, 'sendMessage', {**dest, 'text': f'! วิดีโอใหญ่เกิน 50 MB ส่งทาง bot ไม่ได้: {video}'})
            if file:
                api(tok, 'sendDocument', dest, {'document': file})
            ok.append(name or cid)
        except SystemExit as e:   # คนที่บล็อกบอท ไม่ให้ทำให้คนอื่นไม่ได้รับ
            bad.append(f'{name or cid} ({str(e)[:80]})')
    if send_video and send_video != video:   # ลบสำเนาบีบใน temp
        for p in (send_video, os.path.splitext(send_video)[0] + '_thumb.jpg'):
            try:
                os.remove(p)
            except OSError:
                pass
    print(f'✓ ส่ง Telegram ถึง {len(ok)} ที่: ' + ', '.join(ok))
    if bad:
        print('! ส่งไม่ถึง: ' + '; '.join(bad))
    return ok


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    a = sys.argv[1:]
    opt = {}
    for k in ('--file', '--photo', '--video'):
        if k in a:
            i = a.index(k); opt[k[2:]] = a[i + 1]; del a[i:i + 2]
    text = 'ทดสอบแจ้งเตือนจาก Claude ✅' if '--test' in a else ' '.join(x for x in a if not x.startswith('--'))
    if '--list' in a:
        for cid, name in subscribers(token()).items():
            print(cid, name)
        return
    send(text, private_only='--private' in a, **opt)


if __name__ == '__main__':
    main()
