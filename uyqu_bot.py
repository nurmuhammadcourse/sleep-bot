# Uyqu yordamchi Telegram bot
# Uyqu fazasi: 90 daqiqa. Foydalanuvchi qaysi vaqtda uxlamoqchi bo'lsa,
# bot 3 ta optimal uyg'onish vaqtini taklif qiladi.

import os
import telebot
from telebot import types
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("BOT_TOKEN muhit o'zgaruvchisi o'rnatilmagan!")

bot = telebot.TeleBot(TOKEN, parse_mode="HTML")

UYQU_FAZASI = 90              # bitta uyqu fazasi (daqiqa)
UXLAB_QOLISH_VAQTI = 15       # uyquga ketishga ketadigan vaqt (daqiqa)
TOSHKENT = ZoneInfo("Asia/Tashkent")


# ============== YORDAMCHI FUNKSIYALAR ==============
def hozirgi_vaqt():
    """Toshkent vaqtidagi hozirgi datetime."""
    return datetime.now(TOSHKENT).replace(tzinfo=None)


def vaqtni_oqish(matn):
    """'23:30', '0:00', '7.15', '7 15' kabi formatlarni soat va daqiqaga ajratadi."""
    matn = matn.strip().replace(".", ":").replace(" ", ":").replace("-", ":")
    try:
        qismlar = matn.split(":")
        soat = int(qismlar[0])
        daqiqa = int(qismlar[1]) if len(qismlar) > 1 and qismlar[1] else 0
        if 0 <= soat <= 23 and 0 <= daqiqa <= 59:
            return soat, daqiqa
    except (ValueError, IndexError):
        pass
    return None


def fazalarni_hisoblash(uxlash_vaqti):
    """uxlash_vaqti — datetime. 3 ta uyg'onish variantini qaytaradi."""
    uyqu_boshlanishi = uxlash_vaqti + timedelta(minutes=UXLAB_QOLISH_VAQTI)
    natijalar = []
    for fazalar_soni in [4, 5, 6]:
        uygonish = uyqu_boshlanishi + timedelta(minutes=UYQU_FAZASI * fazalar_soni)
        soat_jami = (UYQU_FAZASI * fazalar_soni) / 60
        natijalar.append({
            "fazalar": fazalar_soni,
            "vaqt": uygonish,
            "soat": soat_jami,
        })
    return natijalar


def javobni_tayyorlash(uxlash_vaqti, sarlavha):
    """Foydalanuvchiga yuboriladigan formatlangan matnni qaytaradi."""
    natijalar = fazalarni_hisoblash(uxlash_vaqti)

    matn = f"🌙 <b>{sarlavha}</b> da uxlamoqchisiz\n"
    matn += f"<i>(uyquga ketishga ~{UXLAB_QOLISH_VAQTI} daqiqa ketadi)</i>\n\n"
    matn += f"Uyqu fazalari 90 daqiqalik bo'lib, faza tugashida uyg'onsangiz "
    matn += f"o'zingizni tetik his qilasiz.\n\n"
    matn += f"<b>Tavsiya etilgan uyg'onish vaqtlari:</b>\n\n"

    tavsiya_index = 1  # 5 faza (7.5 soat) — eng optimal
    baholar = [
        ("💤", "Minimal", "Ishga ulgurish uchun yetadi"),
        ("✨", "Optimal", "Eng yaxshi tanlov"),
        ("🌟", "To'liq", "Yetarli dam olish"),
    ]

    for i, n in enumerate(natijalar):
        vaqt = n["vaqt"].strftime("%H:%M")
        emoji, nom, izoh = baholar[i]
        if i == tavsiya_index:
            matn += f"⭐ <b>{vaqt}</b>  —  {n['soat']:.1f} soat ({n['fazalar']} faza)\n"
            matn += f"    {emoji} <b>{nom}</b> — <i>{izoh}</i>  ✅ TAVSIYA\n\n"
        else:
            matn += f"🕐 <b>{vaqt}</b>  —  {n['soat']:.1f} soat ({n['fazalar']} faza)\n"
            matn += f"    {emoji} {nom} — <i>{izoh}</i>\n\n"

    matn += "━━━━━━━━━━━━━━━\n"
    matn += "Yangi vaqt yuborsangiz, qayta hisoblayman.\n"
    matn += "/hozir — hozir uxlamoqchi bo'lsangiz."
    return matn


# ============== KLAVIATURA ==============
def asosiy_klaviatura():
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    keyboard.add(
        types.KeyboardButton("🌙 Hozir uxlayman"),
        types.KeyboardButton("ℹ️ Yordam"),
    )
    return keyboard


# ============== BOT HANDLERLAR ==============
@bot.message_handler(commands=["start"])
def start_handler(message):
    matn = (
        f"Assalomu alaykum, <b>{message.from_user.first_name}</b>! 🌙✨\n\n"
        f"Men <b>Uyqu yordamchi</b> botman.\n\n"
        f"Inson uyqusi <b>90 daqiqalik fazalar</b>dan iborat. "
        f"Agar faza o'rtasida uyg'onsangiz — o'zingizni charchagan his qilasiz. "
        f"Lekin faza oxirida uyg'onsangiz — tetik va g'ayratli bo'lasiz.\n\n"
        f"<b>Qanday foydalanish kerak:</b>\n"
        f"• Uxlamoqchi bo'lgan vaqtingizni yozing: <code>23:30</code>\n"
        f"• Yoki /hozir buyrug'ini bering\n\n"
        f"Men sizga 3 ta uyg'onish vaqtini taklif qilaman va "
        f"eng yaxshisini ⭐ bilan belgilab beraman."
    )
    bot.send_message(message.chat.id, matn, reply_markup=asosiy_klaviatura())


@bot.message_handler(commands=["help", "yordam"])
def help_handler(message):
    matn = (
        "<b>Buyruqlar ro'yxati:</b>\n\n"
        "/start — botni boshlash\n"
        "/hozir — hozir uxlamoqchiman\n"
        "/help — yordam\n\n"
        "<b>Misol:</b>\n"
        "<code>23:30</code> — soat 23:30 da uxlamoqchiman\n"
        "<code>0:00</code> — yarim tunda uxlamoqchiman\n"
        "<code>7:15</code> — soat 7:15 da uxlamoqchiman\n\n"
        "<i>Vaqt formati: SS:DD (24 soatlik)</i>"
    )
    bot.send_message(message.chat.id, matn)


@bot.message_handler(commands=["hozir"])
def hozir_handler(message):
    hozir = hozirgi_vaqt()
    sarlavha = hozir.strftime("Hozir (%H:%M)")
    bot.send_message(message.chat.id, javobni_tayyorlash(hozir, sarlavha))


@bot.message_handler(func=lambda m: True, content_types=["text"])
def matn_handler(message):
    matn = message.text.strip()

    # Tugmalardan kelgan
    if "hozir" in matn.lower():
        hozir_handler(message)
        return
    if "yordam" in matn.lower() or "help" in matn.lower():
        help_handler(message)
        return

    # Vaqtni o'qishga urinish
    vaqt = vaqtni_oqish(matn)
    if not vaqt:
        bot.send_message(
            message.chat.id,
            "❌ Vaqtni tushunmadim.\n\n"
            "<b>To'g'ri formatlar:</b>\n"
            "<code>23:30</code>, <code>0:00</code>, <code>7:15</code>\n\n"
            "Yoki /hozir tugmasini bosing.",
        )
        return

    soat, daqiqa = vaqt
    hozir = hozirgi_vaqt()
    uxlash = hozir.replace(hour=soat, minute=daqiqa, second=0, microsecond=0)

    # Agar bu vaqt bugun o'tib ketgan bo'lsa, ertaga deb hisoblaymiz
    if uxlash <= hozir:
        uxlash += timedelta(days=1)

    sarlavha = f"{soat:02d}:{daqiqa:02d}"
    bot.send_message(message.chat.id, javobni_tayyorlash(uxlash, sarlavha))


# ============== ISHGA TUSHIRISH ==============
if __name__ == "__main__":
    print("Uyqu bot ishga tushdi...")
    bot.infinity_polling()
