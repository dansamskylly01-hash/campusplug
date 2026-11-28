import os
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
        "Welcome to CampusPlug! 🎓\n\nYour smart study assistant for WAEC, JAMB & School.\n\nWhat do you want today?",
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
        await query.message.reply_text("✍️ *Assignment Help*\n\nType: `Assignment on Photosynthesis`\n\nReplace Photosynthesis with your topic.", parse_mode="Markdown")
    elif data == "quiz":
        await query.message.reply_text("📝 *Quiz Me*\n\nType: `Quiz me on Maths`\n\nReplace Maths with your topic.", parse_mode="Markdown")
    elif data == "explain":
        await query.message.reply_text("💡 *Explain Any Topic*\n\nJust type any topic, e.g.:\n`Photosynthesis`\n`Quadratic Equation`\n`DNA`\n\nI will explain it for you.", parse_mode="Markdown")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    low = text.lower()

    if low in ["hi", "hello", "hey", "menu", "/start", "start"]:
        await update.message.reply_text("Welcome back! 🎓 What do you want today?", reply_markup=main_menu_keyboard())
        return

    if "past question" in low:
        await update.message.reply_text("Choose a subject 👇", reply_markup=past_keyboard())
        return

    if low.startswith("assignment"):
        topic = text[10:].strip()
        if not topic or topic.lower() in ["on", "on "]:
            topic = "Your Topic"
        else:
            topic = topic.replace("on ", "", 1).strip() if topic.lower().startswith("on ") else topic
        await update.message.reply_text(
            f"✍️ *ASSIGNMENT: {topic.title()}*\n\n"
            f"*Introduction:*\n{topic.title()} is an important topic.\n\n"
            f"*Main Points:*\n"
            f"1. Meaning and definition of {topic.title()}\n"
            f"2. Types / Causes of {topic.title()}\n"
            f"3. Importance / Effects of {topic.title()}\n"
            f"4. Examples in real life in Nigeria\n"
            f"5. Conclusion\n\n"
            f"*Tip:* Write in your own words and add 2 examples.\n\n"
            f"Type another assignment or any topic.",
            parse_mode="Markdown", reply_markup=back_keyboard()
        )
        return

    if low.startswith("quiz"):
        topic = text.lower().replace("quiz me on", "").replace("quiz on", "").replace("quiz", "").strip() or "General"
        await update.message.reply_text(
            f"📝 *QUIZ ON {topic.upper()}*\n\n"
            f"*Q1.* What is the main meaning of {topic.title()}?\n"
            f"A) A type of food  B) An academic concept  C) A place  D) A sport\n*Answer: B*\n\n"
            f"*Q2.* Why is {topic.title()} important?\n"
            f"A) It helps us understand the world  B) It is not important  C) Only for exams  D) None\n*Answer: A*\n\n"
            f"*Q3.* Which is an example of {topic.title()}?\n"
            f"A) Example 1  B) Example 2  C) Both  D) None\n*Answer: C*\n\n"
            f"Type: *Quiz me on [another topic]* for more.",
            parse_mode="Markdown", reply_markup=back_keyboard()
        )
        return

    # SMART TOPIC - ANY TOPIC
    await update.message.reply_text(
        f"💡 *{text.title()} - EXPLAINED*\n\n"
        f"*What is {text.title()}?*\n"
        f"{text.title()} is a topic commonly asked in WAEC, JAMB and school exams.\n\n"
        f"*Key Points:*\n"
        f"1. *Definition:* The clear meaning of {text.title()}\n"
        f"2. *Types / Causes:* Different kinds or reasons\n"
        f"3. *Examples:* Real life examples in Nigeria\n"
        f"4. *Importance:* Why it matters\n"
        f"5. *Exam Tip:* Learn 1 definition + 3 examples = you will pass any question on {text.title()}\n\n"
        f"*Practice:*\nQ: What is {text.title()}?\nA: Write a 3-line definition in your own words.\n\n"
        f"Want more? Type:\n`Assignment on {text}`\n`Quiz me on {text}`",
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
