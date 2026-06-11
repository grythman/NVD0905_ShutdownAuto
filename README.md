# Dahua NVD0905 4K Видео Хана — Автоматжуулалт

## Асуудал

Серверийн хэт халалтыг бууруулахын тулд ажлын цаг дуусахад (17:00) Dahua NVD0905 төхөөрөмжийг автоматаар унтраах.

## Туршсан аргууд

| Арга | Үр дүн |
|---|---|
| RS232 кабель | Биет кабель + нэмэлт тоног төхөөрөмж шаардлагатай |
| Dahua RPC2 HTTP API | Session ID / Object ID динамик тул тогтворгүй |
| Playwright веб автоматжуулалт | Iframe бүтэц, нуугдмал цэс, `tvwallable` CSS классаас болж гацсан → **шийдлийг боловсронгуй болгов*
## Өдөр тутмын хуваарь

| Цаг | Үйлдэл | Скрипт | Арга |
|---|---|---|---|
| **08:00** | Төхөөрөмж асаах | `wall_wakeup.py` | Wake-on-LAN (magic packet) |
| **17:00** | Төхөөрөмж унтраах | `wall_shutdown.py` | Playwright веб → Shutdown |

**Төхөөрөмжийн MAC хаяг:** `F8-CE-07-9B-15-23` (ARP-аас олсон)

> ⚠️ Скриптүүд видео ханатай холбогдсон **тусдаа компьютер** дээр ажилладаг. Доорх Task Scheduler тохиргоог **тэр машин дээр** хийнэ.

## Скриптүүд

| Файл | Төлөв | Зорилго | Цэс / Арга |
|---|---|---|---|
| `wall_auto_off.py` | ✅ Туршсан | Дэлгэцийн дүрсийг зогсоох (OFF) | Setup → Display Management → Video Wall Setup |
| `wall_shutdown.py` | ✅ Туршсан | Төхөөрөмжийг бүрэн унтраах | Setup → System Config → Auto Maintenance → Shutdown |
| `wall_wakeup.py` | ⚠️ Туршаагүй | Төхөөрөмжийг асаах | Wake-on-LAN magic packet |

**Shutdown-ийн гол:**
- `click_shutdown_button`: `get_by_text("Shutdown", exact=True)` — HTML tag ялгахгүй, харагдаж буй элементийг дарна
- `accept_confirm_dialog`: layui modal болон `get_by_text("OK", exact=True)` — олон OK байвал хамгийн сүүлийн (popup) OK-г дарна

## Wake-on-LAN урьдчилсан нөхцөл (ЗААВАЛ шалгах)

WoL ажиллахын тулд дараах нөхцөлүүд хангагдсан байх ёстой:

1. **Төхөөрөмжийн тохиргоо:** Dahua веб → Network → дэвшилтэт тохиргоонд WoL/"Wake on LAN" сонголт байвал идэвхжүүлэх.
2. **Унтарсан үед NIC тэжээлтэй байх:** Зарим Dahua NVR бүрэн Shutdown үед сүлжээний картаа унтрааж, WoL дохиог хүлээж авахгүй. Энэ тохиолдолд WoL ажиллахгүй.
3. **Ижил дэд сүлжээ:** Илгээгч машин болон төхөөрөмж нэг сегментэд (192.168.12.x) байх ёстой (broadcast .255 ашигладаг).

### WoL-ийг хэрхэн зөв туршигх

1. 17:00-д (эсвэл гараар) `wall_shutdown.py` ажиллуулж төхөөрөмжийг **бүрэн унтраа**.
2. Унтарсныг батал: `ping 192.168.12.17` → "Request timed out" болсон байх.
3. `python wall_wakeup.py` ажиллуул.
4. Скрипт "✅ Төхөөрөмж асаж, сүлжээнд гарч ирлээ" гэвэл WoL **ажиллаж байна**.
5. "⚠️ 120с дотор хариу өгсөнгүй" гэвэл WoL дэмжихгүй → **ухаалаг залгуур (smart plug)** хэрэглэх хэрэгтэй.

## Суулгах

```powershell
pip install playwright
playwright install msedge
```

## Гараар ажиллуулах

```powershell
python wall_shutdown.py    # унтраах
python wall_wakeup.py      # асаах (WoL)
python wall_auto_off.py    # зөвхөн Video Wall OFF
```

## Task Scheduler тохируулах (видео ханатай машин дээр)

PowerShell-ийг **Administrator** эрхээр нээж, `python.exe`-ийн бодит замаа `<PYTHON>` хэсэгт тавьж ажиллуул
(замаа олох: `where.exe python`):

```powershell
# 08:00 — асаах (Wake-on-LAN)
schtasks /create /tn "NVD0905 WakeUp 0800" `
  /tr "<PYTHON> C:\Users\Administrator\automation\wall_wakeup.py" `
  /sc daily /st 08:00 /ru SYSTEM /f

# 17:00 — унтраах (Playwright Shutdown)
schtasks /create /tn "NVD0905 Shutdown 1700" `
  /tr "<PYTHON> C:\Users\Administrator\automation\wall_shutdown.py" `
  /sc daily /st 17:00 /ru Administrator /rl HIGHEST /f
```

> Тэмдэглэл: `wall_shutdown.py` нь хөтөч (Edge) нээдэг тул тухайн хэрэглэгч **нэвтэрсэн (interactive session)** байх шаардлагатай. SYSTEM эрхээр headless биш хөтөч нээгдэхгүй байж болзошгүй — тиймээс Shutdown task-ийг нэвтэрсэн хэрэглэгчийн эрхээр ажиллуулна.

## Файлын бүтэц

```
automation/
├── wall_auto_off.py   # Video Wall OFF (Playwright)
├── wall_shutdown.py   # Бүрэн Shutdown (Playwright)  — 17:00
├── wall_wakeup.py     # Wake-on-LAN асаах            — 08:00
└── README.md
```
