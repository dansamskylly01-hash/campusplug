import os
import re
import random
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
    return t.replace("*", "").replace("_", "").replace("`", "").replace("[", "").replace("]", "")

# ---------- REAL QUIZ BANK - NO REPEAT ----------
# Format: (Question, [A,B,C,D], Correct Answer)
QUIZ_BANK = {
    "maths": [
        ("What is 5 + 7?", ["10","12","11","13"], "12"),
        ("If 3x = 15, x = ?", ["3","5","15","45"], "5"),
        ("What is 20% of 200?", ["20","40","60","100"], "40"),
        ("What is 7 x 8?", ["54","56","48","64"], "56"),
        ("Simplify: 2^3", ["6","8","9","16"], "8"),
        ("Mean of 2, 4, 6 is?", ["4","6","3","12"], "4"),
        ("What is square root of 144?", ["11","12","14","16"], "12"),
        ("Triangle angles 90, 30, third?", ["60","50","70","90"], "60"),
        ("Convert 0.5 to fraction", ["1/2","1/4","3/4","2/3"], "1/2"),
        ("What is 15 - 3 x 2?", ["9","24","30","6"], "9"),
        ("Solve: x + 5 = 12", ["5","7","12","17"], "7"),
        ("What is 10% of 500?", ["5","50","100","25"], "50"),
        ("Area of rectangle 5 by 4?", ["9","20","18","10"], "20"),
        ("What is 9 squared?", ["18","81","27","99"], "81"),
        ("Factorize x^2 - 9", ["(x+3)(x-3)","(x+9)(x-1)","(x-3)(x-3)","(x+3)(x+3)"], "(x+3)(x-3)"),
        ("What is 100 / 4?", ["20","25","30","40"], "25"),
        ("If 2x - 3 = 7, x = ?", ["5","2","10","4"], "5"),
        ("LCM of 4 and 6?", ["12","6","24","8"], "12"),
        ("What is 3/4 + 1/4?", ["1","4/4","1/2","3/4"], "1"),
        ("Perimeter of square side 6cm?", ["12cm","24cm","36cm","18cm"], "24cm"),
        ("What is 12 x 5?", ["50","60","70","55"], "60"),
        ("What is 81 / 9?", ["7","8","9","11"], "9"),
        ("What is 25% of 80?", ["10","20","25","40"], "20"),
        ("Solve: 2x + 4 = 10", ["2","3","4","6"], "3"),
        ("What is 3^2 + 4^2?", ["12","25","20","9"], "25"),
        ("What is HCF of 12 and 18?", ["3","6","12","9"], "6"),
        ("What is 0.75 as fraction?", ["3/4","1/2","7/5","3/5"], "3/4"),
        ("Mean of 2,4,6,8,10?", ["6","5","7","4"], "6"),
        ("Solve x^2 - 5x + 6 = 0", ["x=2,3","x=1,6","x=-2,-3","x=5,1"], "x=2,3"),
        ("What is 2^3 x 2^2?", ["16","32","10","8"], "32"),
        ("What is 15% of 200?", ["15","30","25","45"], "30"),
        ("What is 7! (factorial) first step?", ["7x6","7+6","7-6","7/6"], "7x6"),
        ("What is angle in a straight line?", ["90","180","360","45"], "180"),
        ("What is sum of angles in triangle?", ["90","180","270","360"], "180"),
        ("What is 1/2 + 1/3?", ["5/6","2/5","1/6","2/3"], "5/6"),
        ("What is 50 - 25?", ["15","25","35","20"], "25"),
        ("What is 8 x 9?", ["72","81","64","70"], "72"),
        ("What is 1000 / 10?", ["10","100","1000","1"], "100"),
        ("If y = 2x and x=3, y=?", ["5","6","8","9"], "6"),
        ("What is 4^2?", ["8","12","16","20"], "16"),
    ],
    "biology": [
        ("Powerhouse of the cell?", ["Nucleus","Mitochondria","Ribosome","Vacuole"], "Mitochondria"),
        ("Plants use what gas for photosynthesis?", ["Oxygen","Carbon dioxide","Nitrogen","Hydrogen"], "Carbon dioxide"),
        ("DNA full meaning?", ["Deoxyribonucleic Acid","Diribonucleic Acid","Deoxyribose Acid","None"], "Deoxyribonucleic Acid"),
        ("Where does photosynthesis happen?", ["Mitochondria","Chloroplast","Nucleus","Vacuole"], "Chloroplast"),
        ("Green pigment in plants?", ["Haemoglobin","Chlorophyll","Melanin","Carotene"], "Chlorophyll"),
        ("Chambers in human heart?", ["2","3","4","5"], "4"),
        ("What carries oxygen in blood?", ["White cells","Platelets","Red cells","Plasma"], "Red cells"),
        ("Smallest unit of life?", ["Tissue","Cell","Organ","System"], "Cell"),
        ("Which organ pumps blood?", ["Liver","Lung","Heart","Kidney"], "Heart"),
        ("What do plants produce in photosynthesis?", ["Carbon dioxide","Oxygen","Nitrogen","Water"], "Oxygen"),
        ("Function of roots?", ["Make food","Absorb water","Make flowers","Produce seeds"], "Absorb water"),
        ("Vitamin from sunlight?", ["Vitamin A","Vitamin C","Vitamin D","Vitamin B"], "Vitamin D"),
        ("What is respiration?", ["Making food","Breaking food for energy","Sleeping","Eating"], "Breaking food for energy"),
        ("Legs of an insect?", ["4","6","8","10"], "6"),
        ("Largest organ in human body?", ["Heart","Liver","Skin","Lung"], "Skin"),
        ("What is the control centre of cell?", ["Nucleus","Mitochondria","Ribosome","Cytoplasm"], "Nucleus"),
        ("What is ecology?", ["Study of rocks","Study of living things and environment","Study of stars","Study of chemicals"], "Study of living things and environment"),
        ("Which blood cells fight disease?", ["Red cells","White cells","Platelets","Plasma"], "White cells"),
        ("What do bees produce?", ["Milk","Honey","Silk","Wax only"], "Honey"),
        ("How many bones in adult human?", ["106","206","306","2060"], "206"),
    ],
    "chemistry": [
        ("Symbol for Gold?", ["Ag","Au","Gd","Go"], "Au"),
        ("Symbol for Sodium?", ["So","Na","S","N"], "Na"),
        ("pH of neutral solution?", ["0","7","14","1"], "7"),
        ("What is H2O?", ["Salt","Water","Acid","Oxygen"], "Water"),
        ("What is the atomic number of Carbon?", ["4","6","8","12"], "6"),
        ("Which gas is used for breathing?", ["Carbon dioxide","Oxygen","Nitrogen","Helium"], "Oxygen"),
        ("What is NaCl?", ["Sugar","Salt","Water","Acid"], "Salt"),
        ("Which is an acid?", ["Soap","Lemon juice","Water","Baking soda"], "Lemon juice"),
        ("What is the chemical symbol for Iron?", ["Ir","Fe","In","I"], "Fe"),
        ("What is the main gas in air?", ["Oxygen","Nitrogen","Carbon dioxide","Hydrogen"], "Nitrogen"),
    ],
    "physics": [
        ("Unit of Force?", ["Joule","Newton","Watt","Volt"], "Newton"),
        ("Unit of Energy?", ["Newton","Joule","Ampere","Ohm"], "Joule"),
        ("Speed = ?", ["Distance / Time","Time / Distance","Mass x Time","Force x Time"], "Distance / Time"),
        ("What is gravity?", ["Force pulling to Earth","Light","Sound","Magnet"], "Force pulling to Earth"),
        ("Unit of electric current?", ["Volt","Ampere","Ohm","Watt"], "Ampere"),
        ("Which travels fastest?", ["Sound","Light","Water","Air"], "Light"),
        ("What is the SI unit of mass?", ["Gram","Kilogram","Pound","Newton"], "Kilogram"),
        ("What is friction?", ["Force opposing motion","Force helping motion","Light","Heat"], "Force opposing motion"),
        ("What do we call a push or pull?", ["Energy","Force","Work","Power"], "Force"),
        ("What is the speed of light?", ["300,000 km/s","150,000 km/s","30,000 km/s","3,000 km/s"], "300,000 km/s"),
    ],
    "english": [
        ("She ___ to school everyday.", ["go","goes","gone","going"], "goes"),
        ("Plural of CHILD?", ["Childs","Children","Childes","Childrens"], "Children"),
        ("Synonym of HAPPY?", ["Sad","Joyful","Angry","Tired"], "Joyful"),
        ("Antonym of BRAVE?", ["Bold","Coward","Strong","Fearless"], "Coward"),
        ("Past tense of WRITE?", ["Writed","Wrote","Written","Writen"], "Wrote"),
        ("He is good ___ Maths.", ["in","at","on","for"], "at"),
        ("Correct spelling?", ["Accomodation","Accommodation","Acommodation","Accomodationn"], "Accommodation"),
        ("The boy ___ ball is lost is crying.", ["whose","who's","whom","which"], "whose"),
        ("She ___ here since 2020.", ["lives","has lived","live","living"], "has lived"),
        ("'To bite the dust' means?", ["To eat sand","To be defeated","To run fast","To be hungry"], "To be defeated"),
        ("Plural of MAN?", ["Mans","Men","Manses","Manes"], "Men"),
        ("Opposite of EARLY?", ["Late","Soon","Quick","Before"], "Late"),
        ("What is a noun?", ["Action word","Naming word","Describing word","Joining word"], "Naming word"),
        ("What is a verb?", ["Naming word","Action word","Describing word","Joining word"], "Action word"),
        ("Past tense of GO?", ["Goed","Went","Gone to","Goes"], "Went"),
    ],
    "government": [
        ("Capital of Nigeria?", ["Lagos","Abuja","Kano","Enugu"], "Abuja"),
        ("First President of Nigeria?", ["Buhari","Azikiwe","Balewa","Obasanjo"], "Azikiwe"),
        ("What is democracy?", ["Rule by one","Rule by people","Rule by army","Rule by king"], "Rule by people"),
        ("How many years is one term in Nigeria?", ["2","4","5","8"], "4"),
        ("What is the Nigerian legislature called?", ["Senate only","National Assembly","Parliament","Congress"], "National Assembly"),
        ("What is federalism?", ["Power shared between central and states","Power in one person","No government","Rule by army"], "Power shared between central and states"),
        ("Who wrote Nigerian Constitution?", ["One person","Constituent Assembly","Army only","King"], "Constituent Assembly"),
        ("What is a political party?", ["Group seeking power","Football team","School","Church"], "Group seeking power"),
    ],
    "general": [
        ("Who wrote Things Fall Apart?", ["Wole Soyinka","Chinua Achebe","Chimamanda","Ngugi"], "Chinua Achebe"),
        ("Largest ocean?", ["Atlantic","Indian","Pacific","Arctic"], "Pacific"),
        ("Planet closest to sun?", ["Venus","Earth","Mercury","Mars"], "Mercury"),
        ("Sin 90 = ?", ["0","1","0.5","-1"], "1"),
        ("2 + 2 x 3 = ?", ["12","8","10","6"], "8"),
        ("Largest country in Africa by population?", ["Ghana","Nigeria","Egypt","Kenya"], "Nigeria"),
        ("What is the capital of Ghana?", ["Lagos","Accra","Abuja","Abidjan"], "Accra"),
        ("How many continents are there?", ["5","6","7","8"], "7"),
    ],
}

def get_quiz_questions(topic, used_ids, count=5):
    t = topic.lower()
    if "math" in t:
        bank, key = QUIZ_BANK["maths"], "maths"
    elif "bio" in t:
        bank, key = QUIZ_BANK["biology"], "biology"
    elif "chem" in t:
        bank, key = QUIZ_BANK["chemistry"], "chemistry"
    elif "phys" in t:
        bank, key = QUIZ_BANK["physics"], "physics"
    elif "english" in t:
        bank, key = QUIZ_BANK["english"], "english"
    elif "gov" in t:
        bank, key = QUIZ_BANK["government"], "government"
    else:
        bank, key = QUIZ_BANK["general"], "general"
    available = [(i, q) for i, q in enumerate(bank) if f"{key}_{i}" not in used_ids]
    if not available:
        return [], key, True
    random.shuffle(available)
    return available[:count], key, False

def format_quiz(topic, picked):
    msg = f"📝 *QUIZ ON {topic.upper()}*\n\n"
    for n, (idx, (q, opts, ans)) in enumerate(picked, 1):
        msg += f"*Q{n}.* {q}\nA) {opts[0]}  B) {opts[1]}  C) {opts[2]}  D) {opts[3]}\n\n"
    msg += "Type *Answers* to see answers\nType *Next* for 5 NEW questions - no repeat!"
    return msg

SUBJECTS = {
    "maths": "📐 *MATHS*\n\nTopics:\n- Word Problem\n- Quadratic Equation\n- Indices\n- Logarithms\n- Trigonometry\n- Geometry\n\nType any one, e.g. `Quadratic Equation`",
    "mathematics": "📐 *MATHS*\n\nTopics:\n- Word Problem\n- Quadratic Equation\n- Indices\n- Trigonometry\n\nType any one.",
    "biology": "🧬 *BIOLOGY*\n\nTopics:\n- Photosynthesis\n- DNA\n- Cell\n- Respiration\n- Digestion\n- Ecology\n\nType any one, e.g. `Photosynthesis`",
    "chemistry": "🧪 *CHEMISTRY*\n\nTopics:\n- Acids and Bases\n- Periodic Table\n- Chemical Bonding\n- Electrolysis\n\nType any one.",
    "physics": "⚡ *PHYSICS*\n\nTopics:\n- Motion\n- Force\n- Electricity\n- Light\n- Waves\n- Energy\n\nType any one.",
    "english": "📚 *ENGLISH*\n\nTopics:\n- Nouns\n- Verbs\n- Tenses\n- Comprehension\n- Essay Writing\n\nType any one.",
    "government": "🏛️ *GOVERNMENT*\n\nTopics:\n- Democracy\n- Federalism\n- Constitution\n- Political Parties\n\nType any one.",
    "economics": "💰 *ECONOMICS*\n\nTopics:\n- Demand and Supply\n- Inflation\n- Money\n- Market\n\nType any one.",
    "literature": "📖 *LITERATURE*\n\nTopics:\n- Things Fall Apart\n- African Literature\n- Poetry\n- Drama\n\nType any one.",
}

SMALL_TALK = {
    "wait": "Please wait a moment, I am here. Take your time. Type a subject like Biology or a topic like Photosynthesis when you are ready.",
    "wait o": "Please wait a moment, I am here. Take your time.",
    "ok": "Okay. What would you like to do next? Type a subject like Biology or Past Questions.",
    "okay": "Okay. What would you like to do next?",
    "thanks": "You are welcome! Good luck with your studies. Type another topic at any time.",
    "thank you": "You are welcome! Type another topic at any time.",
    "thank u": "You are welcome!",
    "yes": "Yes? What topic would you like? Type e.g. Photosynthesis.",
    "no": "No problem. What would you like to do? Type Past Questions or a subject like Biology.",
    "lol": "That is funny. Let us return to studying. Type a topic.",
    "hmm": "Take your time. Type a topic like Photosynthesis when you are ready.",
    "how are you": "I am fine, thank you! I am ready to help you study. What topic would you like today?",
    "good morning": "Good morning! Are you ready to study? Type a topic or tap Past Questions.",
    "good afternoon": "Good afternoon! Are you ready to study? Type a topic.",
    "good evening": "Good evening! Are you ready to study? Type a topic.",
}

PAST = {
    "past_maths": """📐 *WAEC MATHS - PAST QUESTIONS*\n\n*Q1.* If 3x + 5 = 20, find x\nA) 3  B) 5  C) 15  D) 20\n*Answer: B) 5*\n\n*Q2.* Area of circle radius 7cm\nA) 154cm²  B) 44cm²  C) 22cm²  D) 77cm²\n*Answer: A) 154cm²*\n\n*Q3.* Factorize x² - 9\nA) (x+3)(x-3)  B) (x+9)(x-1)  C) (x-3)(x-3)  D) (x+3)(x+3)\n*Answer: A) (x+3)(x-3)*\n\n*Q4.* If 2x - 3 = 7, x = ?\nA) 5  B) 2  C) 10  D) 4\n*Answer: A) 5*\n\n*Q5.* Simplify 2^3 x 2^2\nA) 16  B) 32  C) 10  D) 8\n*Answer: B) 32*\n\n*Q6.* What is 20% of 500?\nA) 50  B) 100  C) 200  D) 20\n*Answer: B) 100*\n\n*Q7.* Mean of 2, 4, 6, 8, 10?\nA) 6  B) 5  C) 7  D) 4\n*Answer: A) 6*\n\n*Q8.* Solve x² - 5x + 6 = 0\nA) x=2,3  B) x=1,6  C) x=-2,-3  D) x=5,1\n*Answer: A) x=2,3*\n\n*Q9.* Triangle angles 90°, 45°, third?\nA) 45°  B) 90°  C) 60°  D) 30°\n*Answer: A) 45°*\n\n*Q10.* Convert 0.75 to fraction\nA) 3/4  B) 1/2  C) 7/5  D) 3/5\n*Answer: A) 3/4*""",
    "past_english": """📚 *WAEC ENGLISH - PAST QUESTIONS*\n\n*Q1.* She ___ to school everyday.\nA) go  B) goes  C) gone  D) going\n*Answer: B) goes*\n\n*Q2.* Synonym of HAPPY?\nA) Sad  B) Joyful  C) Angry  D) Tired\n*Answer: B) Joyful*\n\n*Q3.* Antonym of BRAVE?\nA) Bold  B) Coward  C) Strong  D) Fearless\n*Answer: B) Coward*\n\n*Q4.* He is good ___ Maths.\nA) in  B) at  C) on  D) for\n*Answer: B) at*\n\n*Q5.* Plural of CHILD?\nA) Childs  B) Children  C) Childes  D) Childrens\n*Answer: B) Children*\n\n*Q6.* She ___ here since 2020.\nA) lives  B) has lived  C) live  D) living\n*Answer: B) has lived*\n\n*Q7.* Correct spelling?\nA) Accomodation  B) Accommodation  C) Acommodation  D) Accomodationn\n*Answer: B) Accommodation*\n\n*Q8.* The boy ___ ball is lost is crying.\nA) whose  B) who's  C) whom  D) which\n*Answer: A) whose*\n\n*Q9.* Past tense of WRITE?\nA) Writed  B) Wrote  C) Written  D) Writen\n*Answer: B) Wrote*\n\n*Q10.* 'To bite the dust' means?\nA) To eat sand  B) To be defeated  C) To run fast  D) To be hungry\n*Answer: B) To be defeated*""",
    "past_jamb": """🎓 *JAMB - PAST QUESTIONS*\n\n*Q1.* Capital of Nigeria?\nA) Lagos  B) Abuja  C) Kano  D) Enugu\n*Answer: B) Abuja*\n\n*Q2.* Symbol for Gold?\nA) Ag  B) Au  C) Gd  D) Go\n*Answer: B) Au*\n\n*Q3.* Who wrote Things Fall Apart?\nA) Wole Soyinka  B) Chinua Achebe  C) Chimamanda  D) Ngugi\n*Answer: B) Chinua Achebe*\n\n*Q4.* First President of Nigeria?\nA) Buhari  B) Azikiwe  C) Balewa  D) Obasanjo\n*Answer: B) Azikiwe*\n\n*Q5.* Powerhouse of the cell?\nA) Nucleus  B) Mitochondria  C) Ribosome  D) Vacuole\n*Answer: B) Mitochondria*\n\n*Q6.* 2 + 2 x 3 = ?\nA) 12  B) 8  C) 10  D) 6\n*Answer: B) 8*\n\n*Q7.* Planet closest to sun?\nA) Venus  B) Earth  C) Mercury  D) Mars\n*Answer: C) Mercury*\n\n*Q8.* Largest ocean?\nA) Atlantic  B) Indian  C) Pacific  D) Arctic\n*Answer: C) Pacific*\n\n*Q9.* Sin 90° = ?\nA) 0  B) 1  C) 0.5  D) -1\n*Answer: B) 1*\n\n*Q10.* Gas plants use for photosynthesis?\nA) Oxygen  B) Nitrogen  C) Carbon dioxide  D) Hydrogen\n*Answer: C) Carbon dioxide*""",
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to CampusPlug! 🎓\n\nYour smart study assistant for WAEC, JAMB and School.\n\nType any SUBJECT like Biology, Maths, Chemistry\nOr any TOPIC like Photosynthesis, DNA\nOr tap a button below:",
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
        await query.message.reply_text("📝 *Quiz Me*\n\nType: `Quiz me on Maths` or `Quiz me on Biology`", parse_mode="Markdown")
    elif data == "solve":
        await query.message.reply_text("🧮 *Solve Maths*\n\nType: `Solve 3x + 5 = 20`", parse_mode="Markdown")
    elif data == "explain":
        await query.message.reply_text("💡 *Explain Any Topic*\n\nJust type any topic, e.g.:\n`Photosynthesis`\n`Quadratic Equation`\n`DNA`", parse_mode="Markdown")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    low = text.lower()

    if low in ["hi", "hello", "hey", "menu", "/start", "start"]:
        await update.message.reply_text("Welcome back! 🎓 Please type a subject like Biology, or a topic like Photosynthesis", reply_markup=main_menu_keyboard())
        return

    if low in SMALL_TALK:
        await update.message.reply_text(SMALL_TALK[low], reply_markup=back_keyboard())
        return

    if "past question" in low:
        await update.message.reply_text("Choose a subject 👇", reply_markup=past_keyboard())
        return

    if low in SUBJECTS:
        await update.message.reply_text(SUBJECTS[low], parse_mode="Markdown", reply_markup=back_keyboard())
        return

    # NEXT / ANSWERS - must come BEFORE quiz check
    if low == "next":
        topic = context.user_data.get("quiz_topic", "General")
        used = context.user_data.get("quiz_used", [])
        picked, key, finished = get_quiz_questions(topic, used, 5)
        if finished or not picked:
            await update.message.reply_text(f"🎉 You have finished all questions for {topic.title()}. Well done! Type `Quiz me on [new topic]` to start a new subject.", reply_markup=back_keyboard())
            return
        for idx, _ in picked:
            used.append(f"{key}_{idx}")
        context.user_data["quiz_used"] = used
        context.user_data["quiz_answers"] = [p[1][2] for p in picked]
        await update.message.reply_text(format_quiz(topic, picked), parse_mode="Markdown", reply_markup=back_keyboard())
        return

    if low == "answers":
        ans = context.user_data.get("quiz_answers", [])
        if not ans:
            await update.message.reply_text("Please start a quiz first. Type `Quiz me on Maths`")
            return
        msg = "✅ *ANSWERS:*\n\n"
        for i, a in enumerate(ans, 1):
            msg += f"Q{i}: *{a}*\n"
        msg += "\nType `Next` for new questions!"
        await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=back_keyboard())
        return

    if low.startswith("solve"):
        expr = text[5:].strip()
        if not expr:
            await update.message.reply_text("Please type e.g. `Solve 3x + 5 = 20` or `Solve 2 + 2 x 3`")
            return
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
            await update.message.reply_text(f"I could not solve `{expr}` yet. Please try `Solve 3x + 5 = 20`", parse_mode="Markdown")
        return

    if low.startswith("assignment"):
        topic = text[10:].strip()
        topic = topic[3:].strip() if topic.lower().startswith("on ") else topic
        if not topic:
            topic = "Photosynthesis"
        real = get_real_explanation(topic)
        real = clean_markdown(real) if real else f"{topic.title()} is an important topic for WAEC and JAMB."
        await update.message.reply_text(
            f"✍️ *ASSIGNMENT: {topic.title()}*\n\n*Introduction:*\n{real}\n\n*Main Points to Write:*\n1. Definition of {topic.title()}\n2. Types / Causes\n3. Importance / Effects\n4. Examples in Nigeria\n5. Conclusion\n\n*Tip:* Please write the above in your own words and add 2 examples.",
            parse_mode="Markdown", reply_markup=back_keyboard()
        )
        return

    # QUIZ - REAL, NO REPEAT
    if low.startswith("quiz"):
        topic = text.lower().replace("quiz me on", "").replace("quiz on", "").replace("quiz", "").strip() or "General"
        context.user_data["quiz_topic"] = topic
        context.user_data["quiz_used"] = []
        picked, key, finished = get_quiz_questions(topic, [], 5)
        if not picked:
            await update.message.reply_text("No quiz for this topic yet. Please try `Quiz me on Maths` or `Quiz me on Biology`")
            return
        used = []
        for idx, _ in picked:
            used.append(f"{key}_{idx}")
        context.user_data["quiz_used"] = used
        context.user_data["quiz_answers"] = [p[1][2] for p in picked]
        await update.message.reply_text(format_quiz(topic, picked), parse_mode="Markdown", reply_markup=back_keyboard())
        return

    topic = text
    if low.startswith("explain"):
        topic = text[7:].strip() or topic
    if low.startswith("what is"):
        topic = text[7:].strip().replace("?", "") or topic

    if len(topic.split()) <= 1 and len(topic) < 4:
        await update.message.reply_text(f"You typed *'{text}'*. Did you mean a study topic?\n\nPlease type a subject like `Biology` or a topic like `Photosynthesis`", parse_mode="Markdown", reply_markup=back_keyboard())
        return

    real = get_real_explanation(topic)
    if real:
        real = clean_markdown(real)
        await update.message.reply_text(
            f"💡 *{topic.title()} - EXPLAINED*\n\n{real}\n\n*Exam Tip:* Please learn the definition above and 2 examples.\n\nWould you like more? Type:\n`Assignment on {topic}`\n`Quiz me on {topic}`",
            parse_mode="Markdown", reply_markup=back_keyboard()
        )
        return

    await update.message.reply_text(
        f"I could not find *'{text}'*.\n\nPlease try a subject:\n`Biology`, `Maths`, `Chemistry`, `Physics`, `Government`\n\nOr a topic:\n`Photosynthesis`, `DNA`, `Quadratic Equation`",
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
