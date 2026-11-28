import os
import re
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")

# ---------- KEYBOARDS ----------
def main_menu_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📚 Past Questions", callback_data="past")],
        [InlineKeyboardButton("✍️ Assignment Help", callback_data="assignment")],
        [InlineKeyboardButton("📝 Quiz Me", callback_data="quiz")],
        [InlineKeyboardButton("💡 Explain Any Topic", callback_data="explain")],
        [InlineKeyboardButton("🧮 Solve Maths", callback_data="solve")],
    ])

def past_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📐 WAEC Maths", callback_data="past_maths")],
        [InlineKeyboardButton("📚 WAEC English", callback_data="past_english")],
        [InlineKeyboardButton("🎓 JAMB", callback_data="past_jamb")],
        [InlineKeyboardButton("⬅️ Back to Menu", callback_data="menu")],
    ])

def back_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("⬅️ Back to Menu", callback_data="menu")],
        [InlineKeyboardButton("📚 Past Questions", callback_data="past")],
    ])

# ---------- REAL KNOWLEDGE ----------
def get_real_explanation(topic):
    try:
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{topic.replace(' ', '_')}"
        r = requests.get(url, timeout=6, headers={"User-Agent": "CampusPlugBot"})
        data = r.json()
        if "extract" in data and data["extract"]:
            s = data["extract"]
            if len(s) > 900:
                s = s[:900] + "..."
            return s
    except:
        pass
    return None

def clean_markdown(t):
    # Wikipedia text can break Telegram Markdown - remove * _ ` [ ]
    return t.replace("*", "").replace("_", "").replace("`", "").replace("[", "").replace("]", "")

SUBJECTS = {
    "maths": "📐 *MATHS*\n\nTopics:\n- Word Problem\n- Quadratic Equation\n- Indices\n- Logarithms\n- Trigonometry\n- Geometry\n- Simultaneous Equation\n\nType any one, e.g. `Quadratic Equation`",
    "mathematics": "📐 *MATHS*\n\nTopics:\n- Word Problem\n- Quadratic Equation\n- Indices\n- Trigonometry\n\nType any one.",
    "biology": "🧬 *BIOLOGY*\n\nTopics:\n- Photosynthesis\n- DNA\n- Cell\n- Respiration\n- Digestion\n- Ecology\n- Reproduction\n\nType any one, e.g. `Photosynthesis`",
    "chemistry": "🧪 *CHEMISTRY*\n\nTopics:\n- Acids and Bases\n- Periodic Table\n- Chemical Bonding\n- Electrolysis\n- Organic Chemistry\n\nType any one.",
    "physics": "⚡ *PHYSICS*\n\nTopics:\n- Motion\n- Force\n- Electricity\n- Light\n- Waves\n- Energy\n\nType any one.",
    "english": "📚 *ENGLISH*\n\nTopics:\n- Nouns\n- Verbs\n- Tenses\n- Comprehension\n- Essay Writing\n\nType any one.",
    "government": "🏛️ *GOVERNMENT*\n\nTopics:\n- Democracy\n- Federalism\n- Constitution\n- Political Parties\n\nType any one.",
    "economics": "💰 *ECONOMICS*\n\nTopics:\n- Demand and Supply\n- Inflation\n- Money\n- Market\n\nType any one.",
    "literature": "📖 *LITERATURE*\n\nTopics:\n- Things Fall Apart\n- African Literature\n- Poetry\n- Drama\n\nType any one.",
}

SMALL_TALK = {
    "wait": "No wahala, I'm here 😊 Take your time. Type a subject like `Biology` or a topic like `Photosynthesis` when you are ready.",
    "wait o": "No wahala, I'm here 😊 Take your time.",
    "ok": "Okay 👍 What do you want next? Type a subject like `Biology` or `Past Questions`",
    "okay": "Okay 👍 What do you want next?",
    "thanks": "You are welcome! 🎓 Good luck. Type another topic anytime.",
    "thank you": "You are welcome! 🎓 Type another topic anytime.",
    "thank u": "You are welcome! 🎓",
    "yes": "Yes? 😊 What topic do you want? Type e.g. `Photosynthesis`",
    "no": "No problem. What do you want to do? Type `Past Questions` or a subject like `Biology`",
    "lol": "😂 No wahala. Back to study? Type a topic.",
    "hmm": "Take your time 😊 Type a topic like `Photosynthesis` when you are ready.",
    "how are you": "I'm fine, thank you! Ready to help you study. What topic today? Type e.g. `Biology`",
    "good morning": "Good morning! ☀️ Ready to study? Type a topic or tap Past Questions.",
    "good afternoon": "Good afternoon! ☀️ Ready to study? Type a topic.",
    "good evening": "Good evening! 🌙 Ready to study? Type a topic.",
}

# ---------- DATA ----------
PAST = {
    "past_maths": """📐 *WAEC MATHS - PAST QUESTIONS*

*Q1.* If 3x + 5 = 20, find x
A) 3  B) 5  C) 15  D) 20
*Answer: B) 5*

*Q2.* Area of circle radius 7cm (π = 22/7)
A) 154cm²  B) 44cm²  C) 22cm²  D) 77cm²
*Answer: A) 154cm²*

*Q3.* Factorize x² - 9
A) (x+3)(x-3)  B) (x+9)(x-1)  C) (x-3)(x-3)  D) (x+3)(x+3)
*Answer: A) (x+3)(x-3)*

*Q4.* If 2x - 3 = 7, x = ?
A) 5  B) 2  C) 10  D) 4
*Answer: A) 5*

*Q5.* Simplify 2^3 x 2^2
A) 16  B) 32  C) 10  D) 8
*Answer: B) 32*

*Q6.* What is 20% of 500?
A) 50  B) 100  C) 200  D) 20
*Answer: B) 100*

*Q7.* Mean of 2, 4, 6, 8, 10 is?
A) 6  B) 5  C) 7  D) 4
*Answer: A) 6*

*Q8.* Solve x² - 5x + 6 = 0
A) x=2,3  B) x=1,6  C) x=-2,-3  D) x=5,1
*Answer: A) x=2,3*

*Q9.* Triangle angles 90°, 45°, third is?
A) 45°  B) 90°  C) 60°  D) 30°
*Answer: A) 45°*

*Q10.* Convert 0.75 to fraction
A) 3/4  B) 1/2  C) 7/5  D) 3/5
*Answer: A) 3/4*""",
    "past_english": """📚 *WAEC ENGLISH - PAST QUESTIONS*

*Q1.* She ___ to school everyday.
A) go  B) goes  C) gone  D) going
*Answer: B) goes*

*Q2.* Synonym of HAPPY is:
A) Sad  B) Joyful  C) Angry  D) Tired
*Answer: B) Joyful*

*Q3.* Antonym of BRAVE is:
A) Bold  B) Coward  C) Strong  D) Fearless
*Answer: B) Coward*

*Q4.* He is good ___ Maths.
A) in  B) at  C) on  D) for
*Answer: B) at*

*Q5.* Plural of CHILD is:
A) Childs  B) Children  C) Childes  D) Childrens
*Answer: B) Children*

*Q6.* She ___ here since 2020.
A) lives  B) has lived  C) live  D) living
*Answer: B) has lived*

*Q7.* Correct spelling:
A) Accomodation  B) Accommodation  C) Acommodation  D) Accomodationn
*Answer: B) Accommodation*

*Q8.* The boy ___ ball is lost is crying.
A) whose  B) who's  C) whom  D) which
*Answer: A) whose*

*Q9.* Past tense of WRITE is:
A) Writed  B) Wrote  C) Written  D) Writen
*Answer: B) Wrote*

*Q10.* "To bite the dust" means:
A) To eat sand  B) To be defeated  C) To run fast  D) To be hungry
*Answer: B) To be defeated*""",
    "past_jamb": """🎓 *JAMB - PAST QUESTIONS*

*Q1.* Capital of Nigeria?
A) Lagos  B) Abuja  C) Kano  D) Enugu
*Answer: B) Abuja*

*Q2.* Symbol for Gold is:
A) Ag  B) Au  C) Gd  D) Go
*Answer: B) Au*

*Q3.* Who wrote Things Fall Apart?
A) Wole Soyinka  B) Chinua Achebe  C) Chimamanda  D) Ngugi
*Answer: B) Chinua Achebe*

*Q4.* First President of Nigeria was:
A) Buhari  B) Azikiwe  C) Balewa  D) Obasanjo
*Answer: B) Azikiwe*

*Q5.* Powerhouse of the cell is:
A) Nucleus  B) Mitochondria  C) Ribosome  D) Vacuole
*Answer: B) Mitochondria*

*Q6.* 2 + 2 x 3 = ?
A) 12  B) 8  C) 10  D) 6
*Answer: B) 8*

*Q7.* Planet closest to sun?
A) Venus  B) Earth  C) Mercury  D) Mars
*Answer: C) Mercury*

*Q8.* Largest ocean is:
A) Atlantic  B) Indian  C) Pacific  D) Arctic
*Answer: C) Pacific*

*Q9.* Sin 90° = ?
A) 0  B) 1  C) 0.5  D) -1
*Answer: B) 1*

*Q10.* Gas plants use for photosynthesis?
A) Oxygen  B) Nitrogen  C) Carbon dioxide  D) Hydrogen
*Answer: C) Carbon dioxide*""",
}

# ---------- HANDLERS ----------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to CampusPlug! 🎓\n\nYour smart study assistant for WAEC, JAMB & School.\n\nType any SUBJECT like Biology, Maths, Chemistry\nOr any TOPIC like Photosynthesis, DNA\nOr tap a button below:",
        reply_markup=main_menu_keyboard()
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    if data == "menu":
        await query.message.reply_text("Main Menu 👇", reply_markup=main_menu_keyboard())
    elif data == "past":
        await query.message.reply_text("Choose a subject for Past Questions 👇", reply_markup=past_keyboard())
    elif data in PAST:
        await query.message.reply_text(PAST[data], parse_mode="Markdown", reply_markup=back_keyboard())
    elif data == "assignment":
        await query.message.reply_text("✍️ *Assignment Help*\n\nType: `Assignment on Photosynthesis`", parse_mode="Markdown")
    elif data == "quiz":
        await query.message.reply_text("📝 *Quiz Me*\n\nType: `Quiz me on Photosynthesis`", parse_mode="Markdown")
    elif data == "solve":
        await query.message.reply_text("🧮 *Solve Maths*\n\nType: `Solve 3x + 5 = 20`\nOr: `Solve 2 + 2 x 3`", parse_mode="Markdown")
    elif data == "explain":
        await query.message.reply_text("💡 *Explain Any Topic*\n\nJust type any topic, e.g.:\n`Photosynthesis`\n`Quadratic Equation`\n`DNA`", parse_mode="Markdown")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    low = text.lower()

    # Greetings / Menu
    if low in ["hi", "hello", "hey", "menu", "/start", "start"]:
        await update.message.reply_text("Welcome back! 🎓 Type a subject like Biology, or a topic like Photosynthesis", reply_markup=main_menu_keyboard())
        return

    # Small talk - NEVER explain as topic
    if low in SMALL_TALK:
        await update.message.reply_text(SMALL_TALK[low], reply_markup=back_keyboard())
        return

    if "past question" in low:
        await update.message.reply_text("Choose a subject 👇", reply_markup=past_keyboard())
        return

    # SUBJECTS
    if low in SUBJECTS:
        await update.message.reply_text(SUBJECTS[low], parse_mode="Markdown", reply_markup=back_keyboard())
        return

    # SOLVE MATHS - e.g. Solve 3x + 5 = 20, Solve 2+2*3
    if low.startswith("solve"):
        expr = text[5:].strip()
        if not expr:
            await update.message.reply_text("Type e.g. `Solve 3x + 5 = 20` or `Solve 2 + 2 x 3`")
            return
        # Simple linear: ax + b = c
        m = re.match(r"(\d*)x\s*([+-])\s*(\d+)\s*=\s*(\d+)", expr.replace(" ", ""))
        if m:
            a = int(m.group(1)) if m.group(1) else 1
            sign = m.group(2)
            b = int(m.group(3))
            c = int(m.group(4))
            if sign == "-":
                b = -b
            x = (c - b) / a
            await update.message.reply_text(f"🧮 *SOLUTION: {expr}*\n\nStep 1: {a}x + {b} = {c}\nStep 2: {a}x = {c} - ({b}) = {c-b}\nStep 3: x = {c-b} / {a} = *{x}*\n\n✅ Answer: x = {x}", parse_mode="Markdown", reply_markup=back_keyboard())
            return
        try:
            safe = expr.replace("x", "*").replace("÷", "/").replace("×", "*")
            ans = eval(safe)
            await update.message.reply_text(f"🧮 *SOLUTION: {expr}*\n\nAnswer = *{ans}*", parse_mode="Markdown", reply_markup=back_keyboard())
        except:
            await update.message.reply_text(f"I could not solve `{expr}` yet. Try `Solve 3x + 5 = 20`", parse_mode="Markdown")
        return

    # ASSIGNMENT - now uses REAL explanation
    if low.startswith("assignment"):
        topic = text[10:].strip()
        topic = topic[3:].strip() if topic.lower().startswith("on ") else topic
        if not topic:
            topic = "Photosynthesis"
        real = get_real_explanation(topic)
        real = clean_markdown(real) if real else f"{topic.title()} is an important topic for WAEC and JAMB."
        await update.message.reply_text(
            f"✍️ *ASSIGNMENT: {topic.title()}*\n\n*Introduction:*\n{real}\n\n*Main Points to Write:*\n1. Definition of {topic.title()}\n2. Types / Causes\n3. Importance / Effects\n4. Examples in Nigeria\n5. Conclusion\n\n*Tip:* Write the above in your own words, add 2 examples.",
            parse_mode="Markdown", reply_markup=back_keyboard()
        )
        return

    # QUIZ
    if low.startswith("quiz"):
        topic = text.lower().replace("quiz me on", "").replace("quiz on", "").replace("quiz", "").strip() or "General"
        real = get_real_explanation(topic)
        real = clean_markdown(real)[:300] if real else ""
        await update.message.reply_text(
            f"📝 *QUIZ ON {topic.upper()}*\n\n{real}\n\n*Q1.* What is {topic.title()} mainly about?\nThink and write your answer.\n\n*Q2.* Give 2 examples of {topic.title()}.\n\n*Q3.* Why is {topic.title()} important for exams?\n\nType: `Explain {topic}` for the full answer.",
            parse_mode="Markdown", reply_markup=back_keyboard()
        )
        return

    # EXPLAIN - "explain photosynthesis" or just "photosynthesis"
    topic = text
    if low.startswith("explain"):
        topic = text[7:].strip() or topic
    if low.startswith("what is"):
        topic = text[7:].strip().replace("?", "") or topic

    # Short random words = ask for clarification, don't fake explain
    if len(topic.split()) <= 1 and len(topic) < 4:
        await update.message.reply_text(f"You typed *'{text}'*. Did you mean a study topic?\n\nType a subject like `Biology` or a topic like `Photosynthesis`", parse_mode="Markdown", reply_markup=back_keyboard())
        return

    real = get_real_explanation(topic)
    if real:
        real = clean_markdown(real)
        await update.message.reply_text(
            f"💡 *{topic.title()} - EXPLAINED*\n\n{real}\n\n*Exam Tip:* Learn the definition above + 2 examples.\n\nWant more? Type:\n`Assignment on {topic}`\n`Quiz me on {topic}`\n`Solve 3x + 5 = 20` for Maths",
            parse_mode="Markdown", reply_markup=back_keyboard()
        )
        return

    await update.message.reply_text(
        f"I could not find *'{text}'*.\n\nTry a subject:\n`Biology`, `Maths`, `Chemistry`, `Physics`, `Government`\n\nOr a topic:\n`Photosynthesis`, `DNA`, `Quadratic Equation`",
        parse_mode="Markdown", reply_markup=back_keyboard()
    )

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
