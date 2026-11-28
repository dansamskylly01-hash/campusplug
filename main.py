import os, logging, random, re, threading
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    print("ERROR: BOT_TOKEN is missing in Render Environment Variables")
logging.basicConfig(level=logging.INFO)

QUIZZES = [
    {"q": "What is the capital of Nigeria?", "options": ["Lagos", "Abuja", "Kano", "Ibadan"], "answer": 1},
    {"q": "What is 12 x 8?", "options": ["96", "88", "108", "84"], "answer": 0},
    {"q": "Chemical symbol for Gold?", "options": ["Ag", "Fe", "Au", "Pb"], "answer": 2},
    {"q": "Who wrote Things Fall Apart?", "options": ["Wole Soyinka", "Chinua Achebe", "Adichie", "Ngugi"], "answer": 1},
    {"q": "What is H2O?", "options": ["Salt", "Water", "Oxygen", "Acid"], "answer": 1},
    {"q": "Nigeria gained independence in?", "options": ["1960", "1963", "1970", "1959"], "answer": 0},
]

PAST = {
    "waec_maths": "📐 WAEC Maths: 1. 3x+5=20, x=5 | 2. Area circle r=7 is 154cm2 | 3. x2-9=(x+3)(x-3) | 4. Mean 2,4,6,8=5 | 5. SI on N10k at 5% for 2yrs=N1,000",
    "waec_english": "📖 WAEC English: 1. She goes to school | 2. Plural of child is children | 3. Past of write is wrote | 4. Neither John nor Mary is here",
    "jamb": "🎓 JAMB: 1. Abandon = desert | 2. Ancient opposite = modern | 3. Each of the boys was present | 4. Solve 3x-2=10, x=4",
    "biology": "🧪 Biology: Cell=unit of life | Photosynthesis: 6CO2+6H2O->C6H12O6+6O2 | Heart has 4 chambers | Malaria by Plasmodium",
    "chemistry": "⚗️ Chemistry: Na=Sodium | pH neutral=7 | H2SO4=Sulphuric acid | Mole=Mass/Molar mass",
    "physics": "⚡ Physics: Force=Newton | Speed=Distance/Time | V=IR | F=ma | Power=Watt",
    "economics": "💰 Economics: Demand: Price up Demand down | Supply: Price up Supply up | Inflation=Rise in prices",
    "government": "🏛️ Government: Democracy=Govt of people | Constitution=Supreme law | Senate=109, Reps=360 | Independence 1 Oct 1960",
}

def get_topic(text):
    m = re.search(r"(?:of|on|about)\s+(.+)", text, re.I)
    if m:
        topic = re.sub(r"[^a-zA-Z0-9 ]", "", m.group(1).strip())
        return topic.strip().title() if topic else "This Topic"
    words = re.sub(r"[^a-zA-Z0-9 ]", "", text).split()
    if len(words) > 2:
        return " ".join(words[-2:]).title()
    return "This Topic"

def advantages_text(topic):
    return (
        f"📝 *10 Advantages and 10 Disadvantages of {topic}*\n\n"
        f"*10 ADVANTAGES of {topic}*\n"
        f"1. It makes life easier and faster\n2. It saves time and energy\n3. It helps people learn and get information\n4. It connects people around the world\n5. It creates jobs and business opportunities\n6. It improves communication\n7. It helps education and research\n8. It reduces stress when used well\n9. It helps development of society\n10. It brings new ideas and innovation\n\n"
        f"*10 DISADVANTAGES of {topic}*\n"
        f"1. It can be expensive to maintain\n2. It can waste time if misused\n3. It can cause addiction\n4. It can cause health problems like eye pain or stress\n5. It can lead to laziness\n6. It can cause distraction from studies\n7. It can be misused for fraud or bad behaviour\n8. It can cause unemployment in some areas\n9. It can harm the environment\n10. It can cause loss of privacy\n\n"
        f"*CONCLUSION:* {topic} is useful, but we must use it wisely.\n\nTap /start to go back"
    )

def assignment_text(topic):
    return (
        f"📝 *Assignment on {topic}*\n\n"
        f"*1. INTRODUCTION:*\n{topic} is an important topic in our daily life and in education.\n\n"
        f"*2. DEFINITION:*\n{topic} can be defined as an idea, process or system that plays a major role in how people live, learn and work.\n\n"
        f"*3. TYPES:*\n1. Traditional type\n2. Modern type\n3. Local type\n4. International type\n\n"
        f"*4. CAUSES:*\n1. Increase in knowledge\n2. Technology and development\n3. Change in society\n4. Human needs\n\n"
        f"*5. IMPORTANCE:*\n1. It helps education\n2. It helps economy\n3. It improves communication\n4. It brings development\n\n"
        f"*6. PROBLEMS:*\n1. Misuse\n2. High cost\n3. Lack of awareness\n\n"
        f"*7. SOLUTIONS:*\n1. Proper education\n2. Government support\n3. Responsible use\n\n"
        f"*8. CONCLUSION:*\nIn conclusion, {topic} is very important. If we use it well, it will help us and our society.\n\nTap /start to go back"
    )

def smart_brain(text):
    t = text.lower().strip()
    if "good morning" in t:
        return "Good morning! ☀️ Welcome to CampusPlug 🎓\n\nHow are you today? What do you want to learn? You can ask about WAEC, JAMB, NECO, Past Questions, Assignments."
    if "good afternoon" in t:
        return "Good afternoon! 🌤️ Welcome to CampusPlug 🎓\n\nHow is your day going? What do you need help with? WAEC, JAMB, Assignment, Past Questions?"
    if "good evening" in t:
        return "Good evening! 🌙 Welcome to CampusPlug 🎓\n\nHope your day was good. What do you want to study tonight?"
    if "good night" in t:
        return "Good night! 🌙 Rest well. Revise a little before you sleep. Come back tomorrow, I will be here. 🎓"
    if "good day" in t:
        return "Good day! 😊 Welcome to CampusPlug 🎓\n\nWhat can I help you with today? WAEC, JAMB, Assignment, Past Questions?"
    if t in ["hi", "hello", "hey", "yo", "hi there", "hello there"] or t.startswith("hi ") or t.startswith("hello ") or t.startswith("hey "):
        return "Hello! 👋 Welcome to CampusPlug 🎓\n\nI am here for you. Try:\n- Good morning\n- List 10 advantages of social media\n- Write assignment on pollution\n- How do I pass WAEC?\n\nOr tap /start"
    if ("advantage" in t and "disadvantage" in t) or ("merit" in t and "demerit" in t) or "advantages" in t or "merits" in t or ("disadvantage" in t and "of" in t):
        return advantages_text(get_topic(text))
    if "assignment" in t:
        return assignment_text(get_topic(text))
    if t.startswith("define ") or t.startswith("explain ") or t.startswith("what is ") or t.startswith("meaning of ") or t.startswith("what are "):
        topic = re.sub(r"^(define|explain|what is|what are|meaning of)\s+", "", t, flags=re.I).strip().title()
        if len(topic) < 2:
            topic = "This Topic"
        return f"📖 *{topic} - Definition & Explanation*\n\n*Definition:* {topic} is an important concept that helps us understand how things work in life, school and society.\n\n*Explanation:* It involves ideas, processes and examples that we see every day. Teachers teach it because it helps students to think, solve problems and prepare for WAEC, NECO and JAMB.\n\n*Examples:* We see {topic} in our homes, schools, markets and communities.\n\n*Importance:* It helps education, development and daily life.\n\nWant full assignment? Type: Write assignment on {topic}"
    if "waec" in t: return "📚 WAEC 2026/2027: PROPOSED 11 May - 18 June 2027. NEW RULE: All SS students must write WAEC/NECO/NABTEB. Practice past questions daily. Tap /start > Past Questions"
    if "neco" in t: return "📖 NECO 2026/2027: PROPOSED 1 April - 14 May 2027. Same syllabus as WAEC. Practice past questions."
    if "jamb" in t: return "🎓 JAMB 2026/2027: PROPOSED 15-25 March 2027. Registration NOT started. Minimum 2026/2027: University 150, Poly/College 100. Each school sets higher for Medicine/Law."
    if "nysc" in t: return "🎓 NYSC Nov 2026: Allowance still N77,000/month. Batch A 2027 NOT yet out. Pack white clothes, documents, power bank."
    if "polytechnic" in t or "poly" in t: return "🏫 Polytechnic: ND 2yrs + HND 2yrs = 4yrs. NYSC after HND. JAMB Minimum 100. Top: Yaba Tech, Kaduna Poly, Ibadan Poly."
    if "college" in t: return "🏫 College of Education: NCE 3yrs to become teacher. Then Degree via Direct Entry. JAMB Minimum 100."
    if "university" in t: return "🏫 University: Federal, State, Private. JAMB + Post-UTME + 5 O-Level credits. 100 Level GPA decides final class."
    if "cgpa" in t or "gpa" in t: return "📊 CGPA: Send like `3.5, 4.0, 3.2`. First Class 4.5-5.0, 2:1 3.5-4.49, 2:2 2.5-3.49"
    if "past question" in t: return "📚 Past Questions: Tap /start > Past Questions. Choose WAEC Maths, English, JAMB, Biology, Chemistry, Physics, Economics, Government."
    if "broke" in t or "money" in t or "hustle" in t: return "💡 Make Money: 1. Sell Data 2. Design Flyers 3. Tutor JAMB/WAEC 4. Content Creation 5. Sell Thrift"
    if "tired" in t or "sad" in t or "motivat" in t: return "🔥 Motivation: You are one consistent month away from changing your life. Don't give up. 1 hour daily = 365 hours a year."
    if "thank" in t: return "You are welcome! 😊 Tap /start to continue."
    if "help" in t or "what can you do" in t or "who are you" in t: return "I am CampusPlug 🎓 I help with Greetings, WAEC, NECO, JAMB, University, Poly, College, NYSC, Past Questions, Handouts, Assignments, Advantages/Disadvantages, CGPA, Hustle, Motivation, Pictures. Just type your question."
    return None

def main_menu():
    kb = [
        [InlineKeyboardButton("📚 Past Questions", callback_data='past'), InlineKeyboardButton("📝 Assignment", callback_data='assign')],
        [InlineKeyboardButton("📚 WAEC", callback_data='waec'), InlineKeyboardButton("🎓 JAMB", callback_data='jamb')],
        [InlineKeyboardButton("📖 NECO", callback_data='neco'), InlineKeyboardButton("🏫 University", callback_data='uni')],
        [InlineKeyboardButton("🏫 Polytechnic", callback_data='poly'), InlineKeyboardButton("🏫 College", callback_data='college')],
        [InlineKeyboardButton("🎓 NYSC", callback_data='nysc'), InlineKeyboardButton("🧠 Quiz", callback_data='quiz')],
        [InlineKeyboardButton("📰 News", callback_data='news'), InlineKeyboardButton("💡 Hustle", callback_data='hustle')],
        [InlineKeyboardButton("📊 CGPA", callback_data='cgpa'), InlineKeyboardButton("🔥 Motivation", callback_data='motivation')],
    ]
    return InlineKeyboardMarkup(kb)

def past_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("WAEC Maths", callback_data='pq_waec_maths'), InlineKeyboardButton("WAEC English", callback_data='pq_waec_english')],
        [InlineKeyboardButton("JAMB", callback_data='pq_jamb'), InlineKeyboardButton("Biology", callback_data='pq_biology')],
        [InlineKeyboardButton("Chemistry", callback_data='pq_chemistry'), InlineKeyboardButton("Physics", callback_data='pq_physics')],
        [InlineKeyboardButton("Economics", callback_data='pq_economics'), InlineKeyboardButton("Government", callback_data='pq_government')],
        [InlineKeyboardButton("⬅️ Back", callback_data='home')],
    ])

def back_menu():
    return InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back to Menu", callback_data='home')]])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    text = "Welcome to *CampusPlug* 🎓\n\nSay Hi, send a picture, or ask me anything.\nTry: Good morning, List 10 advantages of internet, Write assignment on pollution, How do I pass WAEC?"
    if update.message:
        await update.message.reply_text(text, parse_mode='Markdown', reply_markup=main_menu())
    else:
        await update.callback_query.edit_message_text(text, parse_mode='Markdown', reply_markup=main_menu())

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    if data == 'home':
        await start(update, context); return
    if data == 'past':
        await query.edit_message_text("📚 *Past Questions* - Choose:", parse_mode='Markdown', reply_markup=past_menu()); return
    if data.startswith('pq_'):
        key = data[3:]
        await query.edit_message_text(PAST.get(key, "Coming soon"), parse_mode='Markdown', reply_markup=back_menu()); return
    if data == 'assign':
        await query.edit_message_text("📝 *Assignment Help*\n\nType like:\n- Write assignment on pollution\n- List 10 advantages and disadvantages of social media\n- Define photosynthesis", parse_mode='Markdown', reply_markup=back_menu()); return
    if data == 'waec':
        await query.edit_message_text("📚 WAEC: PROPOSED 11 May-18 June 2027. Practice past questions.", parse_mode='Markdown', reply_markup=back_menu())
    elif data == 'jamb':
        await query.edit_message_text("🎓 JAMB: PROPOSED 15-25 March 2027. Min: Uni 150, Poly 100.", parse_mode='Markdown', reply_markup=back_menu())
    elif data == 'neco':
        await query.edit_message_text("📖 NECO: PROPOSED 1 April-14 May 2027.", parse_mode='Markdown', reply_markup=back_menu())
    elif data == 'uni':
        await query.edit_message_text("🏫 University: JAMB + Post-UTME + 5 credits. 100 Level GPA decides class.", parse_mode='Markdown', reply_markup=back_menu())
    elif data == 'poly':
        await query.edit_message_text("🏫 Polytechnic: ND+HND=4yrs. NYSC after HND. JAMB Min 100.", parse_mode='Markdown', reply_markup=back_menu())
    elif data == 'college':
        await query.edit_message_text("🏫 College: NCE 3yrs. Then Degree via Direct Entry.", parse_mode='Markdown', reply_markup=back_menu())
    elif data == 'nysc':
        await query.edit_message_text("🎓 NYSC: Allowance N77,000/month. Batch A 2027 not yet out.", parse_mode='Markdown', reply_markup=back_menu())
    elif data == 'news':
        await query.edit_message_text("📰 News Nov 2026: JAMB 15-25 Mar 2027 proposed, NECO 1 Apr-14 May, WAEC 11 May-18 June. JAMB Min Uni 150, Poly 100. NYSC N77,000.", parse_mode='Markdown', reply_markup=back_menu())
    elif data == 'hustle':
        await query.edit_message_text("💡 Hustle: Sell Data, Design Flyers, Tutor, Content, Thrift.", parse_mode='Markdown', reply_markup=back_menu())
    elif data == 'motivation':
        await query.edit_message_text("🔥 You are one month away from changing your life. Don't give up.", parse_mode='Markdown', reply_markup=back_menu())
    elif data == 'cgpa':
        context.user_data['waiting_cgpa'] = True
        await query.edit_message_text("📊 Send GPAs like: `3.5, 4.0, 3.2`", parse_mode='Markdown', reply_markup=back_menu())
    elif data == 'quiz':
        q = random.choice(QUIZZES); context.user_data['current_quiz'] = q
        kb = [[InlineKeyboardButton(o, callback_data=f'quiz_answer_{i}')] for i, o in enumerate(q["options"])]
        kb.append([InlineKeyboardButton("⬅️ Back", callback_data='home')])
        await query.edit_message_text(f"🧠 *Quiz*\n\n{q['q']}", parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(kb))
    elif data.startswith('quiz_answer_'):
        idx = int(data.split('_')[-1]); q = context.user_data.get('current_quiz')
        if not q:
            await query.edit_message_text("Tap /start", reply_markup=back_menu()); return
        res = f"✅ Correct! {q['options'][q['answer']]}" if idx == q["answer"] else f"❌ Wrong! Correct: {q['options'][q['answer']]}"
        await query.edit_message_text(res, parse_mode='Markdown', reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🧠 Next", callback_data='quiz')], [InlineKeyboardButton("⬅️ Back", callback_data='home')]]))

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get('waiting_cgpa'):
        try:
            parts = [float(x.strip()) for x in update.message.text.split(',') if x.strip() != '']
            cgpa = sum(parts)/len(parts)
            grade = "First Class" if cgpa>=4.5 else "2:1" if cgpa>=3.5 else "2:2" if cgpa>=2.5 else "Third Class" if cgpa>=1.5 else "Pass"
            context.user_data['waiting_cgpa'] = False
            await update.message.reply_text(f"📊 CGPA: *{cgpa:.2f}* Class: *{grade}*", parse_mode='Markdown', reply_markup=back_menu()); return
        except:
            await update.message.reply_text("Send like: `3.5, 4.0, 3.2`", parse_mode='Markdown'); return
    ans = smart_brain(update.message.text)
    if ans:
        await update.message.reply_text(ans, parse_mode='Markdown', reply_markup=back_menu())
    else:
        await update.message.reply_text("Hello! 👋 I understand. Try:\n- Good morning\n- List 10 advantages of social media\n- Write assignment on pollution\n- Define photosynthesis\n- How do I pass WAEC?\n\nOr tap /start", parse_mode='Markdown', reply_markup=back_menu())

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    caption = (update.message.caption or "").strip()
    await update.message.reply_text("📸 I received your picture. Thank you!")
    if caption:
        ans = smart_brain(caption)
        if ans:
            await update.message.reply_text(ans, parse_mode='Markdown', reply_markup=back_menu())
        else:
            await update.message.reply_text(f"📸 You wrote: \"{caption}\"\n\nI will help with this picture. Please also type the question clearly, e.g. 'Solve this' or 'Explain this picture', and I will answer.", parse_mode='Markdown', reply_markup=back_menu())
    else:
        await update.message.reply_text("📸 I see your picture.\n\nPlease type the question with it, like:\n- Solve this\n- Explain this\n- What is this?\n- Write assignment on this\n\nSend the picture again with that caption, and I will answer immediately.", parse_mode='Markdown', reply_markup=back_menu())

# --- FREE WEB SERVICE - Fake website to keep Render alive ---
web = Flask(__name__)
@web.route('/')
def home():
    return "CampusPlug is running!"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    web.run(host="0.0.0.0", port=port)

threading.Thread(target=run_web, daemon=True).start()

if __name__ == '__main__':
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    print("CampusPlug is running...")
    app.run_polling()
