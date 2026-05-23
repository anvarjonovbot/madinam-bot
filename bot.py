import os
import random
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, filters, ContextTypes
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ─────────────────────────────────────────
#  TOKEN — shu yerga o'z tokeningizni yozing
# ─────────────────────────────────────────
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "8830984869:AAHcQ0IBUNRVJBcEoCuV5n4nLBqpNAlsFxg")
WEBHOOK_URL = os.environ.get("WEBHOOK_URL", "")
PORT = int(os.environ.get("PORT", 8443))

# ─────────────────────────────────────────
#  O'YIN MA'LUMOTLARI
# ─────────────────────────────────────────
VIKTORINA = [
    {"s": "O'zbekistonning poytaxti?", "v": ["Toshkent","Samarqand","Buxoro","Namangan"], "t": 0},
    {"s": "Quyosh sistemasidagi eng katta sayyora?", "v": ["Yupiter","Saturn","Uran","Mars"], "t": 0},
    {"s": "Suv necha darajada qaynaydi?", "v": ["100°C","90°C","80°C","120°C"], "t": 0},
    {"s": "Dunyodagi eng baland tog'?", "v": ["Everest","K2","Kangchenjunga","Lhotse"], "t": 0},
    {"s": "O'zbekiston mustaqillikni qaysi yilda oldi?", "v": ["1991","1990","1992","1989"], "t": 0},
    {"s": "Insonning normal tana harorati?", "v": ["36.6°C","37.5°C","35°C","38°C"], "t": 0},
    {"s": "Bir yilda necha kun bor?", "v": ["365","360","366","364"], "t": 0},
    {"s": "Eng katta okean?", "v": ["Tinch okean","Atlantika","Hind okeani","Arktika"], "t": 0},
    {"s": "Python qaysi turdagi dasturlash tili?", "v": ["Yuqori darajali","Past darajali","Yig'uvchi","Mashina tili"], "t": 0},
    {"s": "1 kilobayt necha bayt?", "v": ["1024","1000","512","2048"], "t": 0},
    {"s": "Odamda nechta suyak bor?", "v": ["206","208","212","200"], "t": 0},
]

TOPISHMOQLAR = [
    {"s": "Eshigi yo'q, darchalari yo'q, ichida oltin xazina — bu nima?", "j": "tuxum"},
    {"s": "Qancha ko'p olsang, shuncha ko'p qoladi — bu nima?", "j": "do'stlar"},
    {"s": "Kechasi yuradi, kunduz turadi — bu nima?", "j": "yulduz"},
    {"s": "Suv ichida yashar, suv ichmaydi — bu nima?", "j": "baliq"},
    {"s": "Tili bor, lekin gapirmaydi; bet bor, lekin ko'rmaydi — bu nima?", "j": "kitob"},
    {"s": "Oyoq bor, lekin yuralmaydi; stol ham emas — bu nima?", "j": "tog'"},
    {"s": "Qancha ko'p tozasang, shuncha kichrayadi — bu nima?", "j": "sovun"},
    {"s": "Har doim tepada, hech qachon tushib kelmaydi — bu nima?", "j": "osmon"},
]

MATEMATIKA = [
    (12,'+',8),(25,'-',13),(6,'*',7),(48,'/',6),
    (33,'+',47),(100,'-',37),(9,'*',9),(72,'/',8),
    (15,'+',28),(64,'-',29),(7,'*',8),(56,'/',7),
    (19,'+',36),(80,'-',45),(4,'*',12),(90,'/',9),
]

ANAGRAMLAR = [
    {"so'z": "KITOB",  "asl": "KITOB",  "hint": "O'qiladigan narsa"},
    {"so'z": "AMTKE",  "asl": "METKA",  "hint": "Belgi"},
    {"so'z": "HVAOM",  "asl": "MOVAH",  "hint": "Rangli narsa"},
    {"so'z": "LOMSAK", "asl": "MAKSOL", "hint": "Maqsad"},
    {"so'z": "TABRIS", "asl": "SARBAT", "hint": "Ichimlik"},
    {"so'z": "NALQOP", "asl": "POLQAN", "hint": "Eshikni yopadi"},
]

EMOJI_TOPISH = [
    {"emoji": "🍎🌳", "javob": "olma daraxti", "hint": "Meva daraxti"},
    {"emoji": "🐟💧", "javob": "baliq",        "hint": "Suv hayvoni"},
    {"emoji": "🌞🌧️", "javob": "kamalak",      "hint": "Ranglar"},
    {"emoji": "📚✏️", "javob": "maktab",        "hint": "Ta'lim joyi"},
    {"emoji": "🚀⭐", "javob": "kosmik kema",  "hint": "Uchuvchi narsa"},
    {"emoji": "🎵🎤", "javob": "qo'shiq",      "hint": "Musiqa"},
    {"emoji": "🍕🇮🇹", "javob": "italyan taomi","hint": "Pizza vatani"},
    {"emoji": "🌊🏄", "javob": "serfing",       "hint": "Sport"},
]

HARF_SO_ZLAR = [
    "KOMPYUTER","DASTURLASH","TELEGRAM","INTERNET",
    "MATEMATIK","GEOGRAFIYA","TARIX","BIOLOGIYA",
    "FIZIKA","KIMYO","MUZIKA","RASM",
]

SOROQ_JAVOB = [
    {"s": "Dunyodagi eng uzun daryo?",              "j": "nil"},
    {"s": "Qaysi shahar 'Abadiy shahar' deb ataladi?", "j": "rim"},
    {"s": "Qaysi mamlakat eng katta?",              "j": "rossiya"},
    {"s": "HTML nima degan so'z?",                  "j": "hypertext markup language"},
    {"s": "Futbolda o'yinchilar soni?",             "j": "11"},
    {"s": "Olimpiya o'yinlari necha yilda bir bo'ladi?", "j": "4"},
]

SANOQ_SAVOLLAR = [
    "Menga 5 ta meva nomi ayting",
    "Menga 5 ta davlat nomi ayting",
    "Menga 5 ta hayvon nomi ayting",
    "Menga 5 ta rang ayting",
    "Menga 5 ta sport turi ayting",
    "Menga 5 ta mashina markasi ayting",
]

# ─────────────────────────────────────────
#  HOLAT
# ─────────────────────────────────────────
user_state: dict[int, dict] = {}

def get_state(uid):
    if uid not in user_state:
        user_state[uid] = {"game": None, "data": {}, "score": 0, "total": 0}
    return user_state[uid]

# ─────────────────────────────────────────
#  MENYU
# ─────────────────────────────────────────
GAMES_MENU = [
    [InlineKeyboardButton("🧠 Viktorina",      callback_data="game_viktorina"),
     InlineKeyboardButton("🔤 Topishmoq",      callback_data="game_topishmoq")],
    [InlineKeyboardButton("➗ Matematika",      callback_data="game_math"),
     InlineKeyboardButton("🔀 Anagram",        callback_data="game_anagram")],
    [InlineKeyboardButton("😀 Emoji Topish",   callback_data="game_emoji"),
     InlineKeyboardButton("🔡 Harf Topish",    callback_data="game_harf")],
    [InlineKeyboardButton("❓ Savol-Javob",    callback_data="game_soroq"),
     InlineKeyboardButton("⚡ Tez Hisob",      callback_data="game_tez")],
    [InlineKeyboardButton("🎯 Raqam Topish",   callback_data="game_raqam"),
     InlineKeyboardButton("📋 Sanoq O'yini",   callback_data="game_sanoq")],
    [InlineKeyboardButton("🏆 Natijam",        callback_data="my_score")],
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    name = update.effective_user.first_name
    get_state(uid)["game"] = None
    await update.message.reply_text(
        f"🎮 Salom, *{name}*! O'yinlar botiga xush kelibsiz!\n\n10 ta o'yindan birini tanlang:",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(GAMES_MENU)
    )

async def menu_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    get_state(update.effective_user.id)["game"] = None
    await update.message.reply_text(
        "🎮 O'yin tanlang:",
        reply_markup=InlineKeyboardMarkup(GAMES_MENU)
    )

# ─────────────────────────────────────────
#  CALLBACK
# ─────────────────────────────────────────
async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    data = q.data
    st = get_state(uid)

    if data == "menu":
        st["game"] = None
        await q.edit_message_text("🎮 O'yin tanlang:", reply_markup=InlineKeyboardMarkup(GAMES_MENU))
        return

    if data == "my_score":
        foiz = int(st['score'] / st['total'] * 100) if st['total'] else 0
        await q.edit_message_text(
            f"🏆 *Sizning natijangiz:*\n\n✅ To'g'ri: *{st['score']}*\n📊 Jami: *{st['total']}*\n⭐ Foiz: *{foiz}%*",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Menyu", callback_data="menu")]])
        )
        return

    if data == "game_viktorina":   await start_viktorina(q, st)
    elif data.startswith("vikt_"): await check_viktorina(q, st, data)
    elif data == "game_math":      await start_math(q, st)
    elif data.startswith("math_"): await check_math(q, st, data)
    elif data == "game_tez":       await start_tez(q, st)
    elif data == "game_raqam":     await start_raqam(q, st)
    elif data.startswith("raqam_"):await check_raqam(q, st, data)
    elif data == "game_topishmoq": await start_topishmoq(q, st)
    elif data == "topishmoq_hint": await q.answer(f"💡 Birinchi harf: '{st['data']['javob'][0]}'", show_alert=True)
    elif data == "topishmoq_skip": await start_topishmoq(q, st)
    elif data == "game_anagram":   await start_anagram(q, st)
    elif data == "anagram_hint":   await q.answer(f"💡 {st['data']['hint']}", show_alert=True)
    elif data == "anagram_skip":   await start_anagram(q, st)
    elif data == "game_emoji":     await start_emoji(q, st)
    elif data == "emoji_hint":     await q.answer(f"💡 {st['data']['hint']}", show_alert=True)
    elif data == "emoji_skip":     await start_emoji(q, st)
    elif data == "game_harf":      await start_harf(q, st)
    elif data == "harf_hint":      await q.answer(f"💡 Boshlanishi: '{st['data']['soz'][0]}', {len(st['data']['soz'])} harf", show_alert=True)
    elif data == "harf_skip":      await start_harf(q, st)
    elif data == "game_soroq":     await start_soroq(q, st)
    elif data == "soroq_hint":     await q.answer(f"💡 {len(st['data']['javob'])} ta belgi", show_alert=True)
    elif data == "soroq_skip":     await start_soroq(q, st)
    elif data == "game_sanoq":     await start_sanoq(q, st)

# ─────────────────────────────────────────
#  O'YINLAR
# ─────────────────────────────────────────
async def start_viktorina(q, st):
    s = random.choice(VIKTORINA)
    st["game"] = "viktorina"
    st["data"] = {"javob": s["t"], "variantlar": s["v"]}
    btns = [[InlineKeyboardButton(f"{['A','B','C','D'][i]}) {v}", callback_data=f"vikt_{i}")] for i,v in enumerate(s["v"])]
    btns.append([InlineKeyboardButton("🔙 Menyu", callback_data="menu")])
    await q.edit_message_text(f"🧠 *Viktorina*\n\n❓ {s['s']}", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(btns))

async def check_viktorina(q, st, data):
    idx = int(data.split("_")[1])
    st["total"] += 1
    v = st["data"]["variantlar"]
    t = st["data"]["javob"]
    if idx == t:
        st["score"] += 1; msg = f"✅ *To'g'ri!* Javob: *{v[t]}*"
    else:
        msg = f"❌ *Noto'g'ri!* To'g'ri javob: *{v[t]}*"
    await q.edit_message_text(msg, parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("▶️ Davom", callback_data="game_viktorina")],[InlineKeyboardButton("🔙 Menyu", callback_data="menu")]]))

async def start_math(q, st):
    a,op,b = random.choice(MATEMATIKA)
    javob = a+b if op=='+' else a-b if op=='-' else a*b if op=='*' else a//b
    st["game"] = "math"
    vr = list({javob})
    while len(vr) < 4:
        x = javob + random.randint(-15,15)
        if x not in vr: vr.append(x)
    random.shuffle(vr)
    st["data"] = {"javob": javob, "vr": vr}
    btns = [
        [InlineKeyboardButton(str(vr[0]), callback_data="math_0"), InlineKeyboardButton(str(vr[1]), callback_data="math_1")],
        [InlineKeyboardButton(str(vr[2]), callback_data="math_2"), InlineKeyboardButton(str(vr[3]), callback_data="math_3")],
        [InlineKeyboardButton("🔙 Menyu", callback_data="menu")],
    ]
    await q.edit_message_text(f"➗ *Matematika*\n\n🔢 `{a} {op} {b} = ?`", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(btns))

async def check_math(q, st, data):
    idx = int(data.split("_")[1])
    st["total"] += 1
    javob = st["data"]["javob"]
    if st["data"]["vr"][idx] == javob:
        st["score"] += 1; msg = f"✅ *To'g'ri!* Javob: *{javob}*"
    else:
        msg = f"❌ *Noto'g'ri!* To'g'ri javob: *{javob}*"
    await q.edit_message_text(msg, parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("▶️ Davom", callback_data="game_math")],[InlineKeyboardButton("🔙 Menyu", callback_data="menu")]]))

async def start_tez(q, st):
    a,b = random.randint(1,50), random.randint(1,50)
    op = random.choice(['+','-','*'])
    javob = a+b if op=='+' else a-b if op=='-' else a*b
    st["game"] = "tez"
    st["data"] = {"javob": str(javob)}
    await q.edit_message_text(f"⚡ *Tez Hisob!*\n\n🔢 `{a} {op} {b} = ?`\n\n✍️ Javobni yozing:", parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Menyu", callback_data="menu")]]))

async def start_raqam(q, st):
    st["game"] = "raqam"
    st["data"] = {"javob": random.randint(1,20), "urinish": 0}
    btns = [
        [InlineKeyboardButton(str(i), callback_data=f"raqam_{i}") for i in range(1,6)],
        [InlineKeyboardButton(str(i), callback_data=f"raqam_{i}") for i in range(6,11)],
        [InlineKeyboardButton(str(i), callback_data=f"raqam_{i}") for i in range(11,16)],
        [InlineKeyboardButton(str(i), callback_data=f"raqam_{i}") for i in range(16,21)],
        [InlineKeyboardButton("🔙 Menyu", callback_data="menu")],
    ]
    await q.edit_message_text("🎯 *Raqam Topish!*\n\n1 dan 20 gacha raqam o'yladim.\n3 ta urinish bor:", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(btns))

async def check_raqam(q, st, data):
    t = int(data.split("_")[1])
    javob = st["data"]["javob"]
    st["data"]["urinish"] += 1
    ur = st["data"]["urinish"]
    st["total"] += 1
    if t == javob:
        st["score"] += 1
        await q.edit_message_text(f"🎉 *Barakalla!* {ur}-urinishda topdingiz! Javob: *{javob}*", parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔄 Qayta", callback_data="game_raqam")],[InlineKeyboardButton("🔙 Menyu", callback_data="menu")]]))
    elif ur >= 3:
        await q.edit_message_text(f"😔 Urinishlar tugadi! Javob: *{javob}*", parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔄 Qayta", callback_data="game_raqam")],[InlineKeyboardButton("🔙 Menyu", callback_data="menu")]]))
    else:
        hint = "⬆️ Kattaroq" if t < javob else "⬇️ Kichikroq"
        btns = [
            [InlineKeyboardButton(str(i), callback_data=f"raqam_{i}") for i in range(1,6)],
            [InlineKeyboardButton(str(i), callback_data=f"raqam_{i}") for i in range(6,11)],
            [InlineKeyboardButton(str(i), callback_data=f"raqam_{i}") for i in range(11,16)],
            [InlineKeyboardButton(str(i), callback_data=f"raqam_{i}") for i in range(16,21)],
            [InlineKeyboardButton("🔙 Menyu", callback_data="menu")],
        ]
        await q.edit_message_text(f"❌ Noto'g'ri! {hint}\nQolgan urinish: *{3-ur}*", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(btns))

async def start_topishmoq(q, st):
    t = random.choice(TOPISHMOQLAR)
    st["game"] = "topishmoq"
    st["data"] = {"savol": t["s"], "javob": t["j"]}
    btns = [[InlineKeyboardButton("💡 Maslahat", callback_data="topishmoq_hint"), InlineKeyboardButton("⏭ O'tkazish", callback_data="topishmoq_skip")],[InlineKeyboardButton("🔙 Menyu", callback_data="menu")]]
    await q.edit_message_text(f"🔤 *Topishmoq*\n\n❓ {t['s']}\n\n✍️ Javobni yozing:", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(btns))

async def start_anagram(q, st):
    a = random.choice(ANAGRAMLAR)
    aralash = list(a["so'z"]); random.shuffle(aralash)
    st["game"] = "anagram"
    st["data"] = {"asl": a["asl"], "hint": a["hint"]}
    btns = [[InlineKeyboardButton("💡 Maslahat", callback_data="anagram_hint"), InlineKeyboardButton("⏭ O'tkazish", callback_data="anagram_skip")],[InlineKeyboardButton("🔙 Menyu", callback_data="menu")]]
    await q.edit_message_text(f"🔀 *Anagram*\n\nHarflardan so'z tuzing:\n\n*{'  '.join(aralash)}*\n\n✍️ Javobni yozing:", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(btns))

async def start_emoji(q, st):
    e = random.choice(EMOJI_TOPISH)
    st["game"] = "emoji"
    st["data"] = {"javob": e["javob"], "hint": e["hint"]}
    btns = [[InlineKeyboardButton("💡 Maslahat", callback_data="emoji_hint"), InlineKeyboardButton("⏭ O'tkazish", callback_data="emoji_skip")],[InlineKeyboardButton("🔙 Menyu", callback_data="menu")]]
    await q.edit_message_text(f"😀 *Emoji Topish*\n\nBu nima anglatadi?\n\n*{e['emoji']}*\n\n✍️ Javobni yozing:", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(btns))

async def start_harf(q, st):
    soz = random.choice(HARF_SO_ZLAR)
    yashirin = list(soz)
    for p in random.sample(range(len(soz)), len(soz)//2):
        yashirin[p] = "_"
    st["game"] = "harf"
    st["data"] = {"soz": soz, "ko'rinish": "".join(yashirin)}
    btns = [[InlineKeyboardButton("💡 Maslahat", callback_data="harf_hint"), InlineKeyboardButton("⏭ O'tkazish", callback_data="harf_skip")],[InlineKeyboardButton("🔙 Menyu", callback_data="menu")]]
    await q.edit_message_text(f"🔡 *Harf Topish*\n\nBo'sh joylarni to'ldiring:\n\n`{'  '.join(yashirin)}`\n\n✍️ To'liq so'zni yozing:", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(btns))

async def start_soroq(q, st):
    s = random.choice(SOROQ_JAVOB)
    st["game"] = "soroq"
    st["data"] = {"savol": s["s"], "javob": s["j"]}
    btns = [[InlineKeyboardButton("💡 Maslahat", callback_data="soroq_hint"), InlineKeyboardButton("⏭ O'tkazish", callback_data="soroq_skip")],[InlineKeyboardButton("🔙 Menyu", callback_data="menu")]]
    await q.edit_message_text(f"❓ *Savol-Javob*\n\n{s['s']}\n\n✍️ Javobni yozing:", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(btns))

async def start_sanoq(q, st):
    savol = random.choice(SANOQ_SAVOLLAR)
    st["game"] = "sanoq"
    st["data"] = {"savol": savol}
    await q.edit_message_text(
        f"📋 *Sanoq O'yini*\n\n❓ {savol}\n\n✍️ Vergul bilan ajratib yozing:\n_(masalan: olma, nok, shaftoli, gilos, o'rik)_",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Menyu", callback_data="menu")]]))

# ─────────────────────────────────────────
#  MATN JAVOBLAR
# ─────────────────────────────────────────
def davom_btn(callback):
    return InlineKeyboardMarkup([[InlineKeyboardButton("▶️ Davom", callback_data=callback)],[InlineKeyboardButton("🔙 Menyu", callback_data="menu")]])

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    st = get_state(uid)
    text = update.message.text.strip().lower()
    game = st.get("game")

    if not game:
        await update.message.reply_text("🎮 O'yin tanlang:", reply_markup=InlineKeyboardMarkup(GAMES_MENU))
        return

    st["total"] += 1

    if game == "tez":
        if text == st["data"]["javob"]:
            st["score"] += 1; msg = "✅ *To'g'ri!* Ajoyib!"
        else:
            msg = f"❌ *Noto'g'ri!* To'g'ri javob: *{st['data']['javob']}*"
        await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=davom_btn("game_tez"))

    elif game == "topishmoq":
        j = st["data"]["javob"].lower()
        if text == j or j in text:
            st["score"] += 1; msg = f"✅ *To'g'ri!* Javob: *{st['data']['javob']}*"
        else:
            msg = f"❌ *Noto'g'ri!* To'g'ri javob: *{st['data']['javob']}*"
        await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=davom_btn("game_topishmoq"))

    elif game == "anagram":
        if text.upper() == st["data"]["asl"].upper():
            st["score"] += 1; msg = f"✅ *To'g'ri!* Javob: *{st['data']['asl']}*"
        else:
            msg = f"❌ *Noto'g'ri!* To'g'ri javob: *{st['data']['asl']}*"
        await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=davom_btn("game_anagram"))

    elif game == "emoji":
        j = st["data"]["javob"].lower()
        if j in text or text in j:
            st["score"] += 1; msg = f"✅ *To'g'ri!* Javob: *{st['data']['javob']}*"
        else:
            msg = f"❌ *Noto'g'ri!* To'g'ri javob: *{st['data']['javob']}*"
        await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=davom_btn("game_emoji"))

    elif game == "harf":
        if text.upper() == st["data"]["soz"].upper():
            st["score"] += 1; msg = f"✅ *To'g'ri!* So'z: *{st['data']['soz']}*"
        else:
            msg = f"❌ *Noto'g'ri!* To'g'ri so'z: *{st['data']['soz']}*"
        await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=davom_btn("game_harf"))

    elif game == "soroq":
        j = st["data"]["javob"].lower()
        if j in text or text in j:
            st["score"] += 1; msg = "✅ *To'g'ri!*"
        else:
            msg = f"❌ *Noto'g'ri!* To'g'ri javob: *{st['data']['javob']}*"
        await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=davom_btn("game_soroq"))

    elif game == "sanoq":
        javoblar = [x.strip() for x in text.replace(",", " ").split() if x.strip()]
        if len(javoblar) >= 5:
            st["score"] += 1; msg = f"✅ *Barakalla!* {len(javoblar)} ta nom aytdingiz!"
        else:
            msg = f"❌ Faqat {len(javoblar)} ta aytdingiz, 5 ta kerak edi."
        await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=davom_btn("game_sanoq"))

    else:
        await update.message.reply_text("🎮 O'yin tanlang:", reply_markup=InlineKeyboardMarkup(GAMES_MENU))
        return

    st["game"] = None

# ─────────────────────────────────────────
#  MAIN — Python 3.14 uchun asyncio tuzatildi
# ─────────────────────────────────────────
import asyncio

async def main():
    if not TELEGRAM_TOKEN or TELEGRAM_TOKEN == "BU_YERGA_TOKENINGIZNI_YOZING":
        raise ValueError("❌ TELEGRAM_TOKEN ni kiriting! bot.py faylida yoki muhit o'zgaruvchisida.")

    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu_command))
    app.add_handler(CallbackQueryHandler(callback_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    if WEBHOOK_URL:
        logger.info(f"Webhook rejimi: {WEBHOOK_URL}")
        app.run_webhook(
            listen="0.0.0.0",
            port=PORT,
            webhook_url=f"{WEBHOOK_URL}/webhook",
            url_path="/webhook",
            secret_token=os.environ.get("WEBHOOK_SECRET", ""),
        )
    else:
        logger.info("✅ Bot ishga tushdi! (Polling rejimi)")
        async with app:
            await app.initialize()
            await app.start()
            await app.updater.start_polling(allowed_updates=Update.ALL_TYPES)
            logger.info("🎮 Bot tayyor! Telegramda /start yuboring.")
            await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())