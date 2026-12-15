# Dream Content — ฝันนี้มีเลข

เครื่องมือผลิตคลิปซีรีส์ทำนายฝัน "ฝันนี้มีเลข" (แนวตั้ง 9:16 แอนิเมชัน 3D ยุคอยุธยา) สำหรับ TikTok / Facebook

## โครงสร้าง

| ที่อยู่ | ใช้ทำอะไร |
|---|---|
| `gen.py`, `vid.py`, `voice.py`, `edit.py` | เจนภาพ / วิดีโอ / เสียงพากย์ / ตัดต่อ Draft |
| `cards.py`, `cards_modern.py`, `thai_frames.py`, `kit/` | การ์ดคัมภีร์ กรอบ ฟอนต์ |
| `prompts/`, `prompts_video/` | prompt ภาพและวิดีโอรายช็อต |
| `Script/` | บทรายตอน |
| `<วดป>_<ชื่อเรื่อง>/` | งานแต่ละตอน (เช่น `151269_ฝันเห็นคนเสียชีวิต/`) |
| `tools/` | storyboard, approvals, แจ้งเตือน Telegram |
| `Asset/`, `Edit/`, `Ref/`, `เสียง/` | โลโก้ การ์ด ฟอนต์ ภาพอ้างอิง เสียง |
| `.claude/skills/` | skill `dream-script` (เขียนบท) และ `Dreamvdo` (ผลิตวิดีโอ) |
| `Agent.md` | สรุปงานและมาตรฐานทั้งหมด (อ่านก่อนเริ่ม) |

## ข้อกำหนดก่อนรัน

- สคริปต์เรียกเครื่องมือของ VDE (`fal_image.py`, `xai_video.py`, `elevenlabs.py`, ledger, คลัง sfx) ผ่าน env `VDE_ROOT`
- API key (fal / xAI / ElevenLabs / Telegram) เก็บแบบ DPAPI ใน `~/.claude/secrets/` — **ไม่อยู่ใน repo**
- `ArcReel/` เป็นโปรเจกต์แยก (clone จาก github.com/ArcReel/ArcReel) จึงไม่รวมใน repo นี้ · `เปิด_ArcReel.bat` ใช้เปิดเมื่อ clone ไว้ที่ `ArcReel/`

## สิ่งที่ไม่ได้ขึ้น GitHub (ดู `.gitignore`)

วิดีโอ (`*.mp4`) ไฟล์ชั่วคราว log และฟอนต์ Leelawadee (ลิขสิทธิ์ Microsoft แจกต่อไม่ได้) — เก็บไว้ในเครื่อง/OneDrive เท่านั้น
