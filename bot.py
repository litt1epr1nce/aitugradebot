import telebot
from telebot import types

TOKEN = "8051732653:AAHjGcRHOVw_X1CVjOWXHJOHA1ev-Y10X4M"
bot = telebot.TeleBot(TOKEN)

def calc_regterm(regmid, regend):
    return (regmid + regend) / 2

def calc_total(regterm, final):
    return 0.6 * regterm + 0.4 * final

def needed_final_for(target, regterm):
    return (target - 0.6 * regterm) / 0.4

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("📊 Calculate Final Requirements"))
    bot.send_message(
        message.chat.id,
        "👋 Hi! I’m your Grade Calculator Bot.\n\n"
        "Press the button below to find out how much you need on the final 👇",
        reply_markup=markup
    )

@bot.message_handler(func=lambda msg: msg.text == "📊 Calculate Final Requirements")
def ask_scores(message):
    bot.send_message(
        message.chat.id,
        "Please send your scores in this format:\n\n"
        "`RegisterMidterm RegisterEndterm [Final (optional)]`\n\n"
        "Examples:\n• `80 85`\n• `80 85 90`\n\n"
        "If you include your final score, I’ll show your current total and status 🎯",
        parse_mode="Markdown"
    )
    bot.register_next_step_handler(message, process_scores)

def process_scores(message):
    try:
        parts = list(map(float, message.text.split()))
        if len(parts) not in [2, 3]:
            raise ValueError

        regmid, regend = parts[0], parts[1]
        regterm = calc_regterm(regmid, regend)

        # requirements
        need_pass = max(50, needed_final_for(50, regterm))  # финал не может быть ниже 50
        need_scholar = max(50, needed_final_for(70, regterm))
        need_high_scholar = max(50, needed_final_for(90, regterm))

        line = "━━━━━━━━━━━━━━━━━━━"
        text = (
            f"📘 *Register Midterm:* {regmid:.1f}%\n"
            f"📗 *Register Endterm:* {regend:.1f}%\n"
            f"📙 *Regular Term:* {regterm:.2f}%\n\n"
            f"{line}\n"
            f"🧮 *Required Final Scores (min 50% rule):*\n"
            f"🧠 To pass (50+ total): {min(100, need_pass):.1f}%\n"
            f"🎓 For scholarship (70+ total): {min(100, need_scholar):.1f}%\n"
            f"🏆 For increased scholarship (90+ total): {min(100, need_high_scholar):.1f}%\n"
            f"{line}\n"
        )

        # если введён финал
        if len(parts) == 3:
            final = parts[2]
            total = calc_total(regterm, final)

            text += (
                f"📕 *Your Final:* {final:.1f}%\n"
                f"⭐ *Your Total:* {total:.2f}%\n\n"
            )

            # статус
            if final < 50:
                text += "🚫 *Status:* Final below 50% → Course not passed."
            elif total >= 90:
                text += "🏆 *Status:* Increased scholarship achieved!"
            elif total >= 70:
                text += "🎓 *Status:* Scholarship maintained!"
            elif total >= 50:
                text += "✅ *Status:* Passed (no retake)."
            else:
                text += "❌ *Status:* Retake required."

        bot.send_message(message.chat.id, text, parse_mode="Markdown")

    except:
        bot.send_message(
            message.chat.id,
            "⚠️ Please send numbers correctly.\nExample: `82 90` or `82 90 87`",
            parse_mode="Markdown"
        )

bot.polling()