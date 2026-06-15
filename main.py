import os
import uuid
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from supabase import create_client

BOT_TOKEN = os.getenv("BOT_TOKEN")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Assalomu alaykum!\nIsmingizni yuboring:"
    )
    context.user_data["step"] = "name"

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    step = context.user_data.get("step")

    if step == "name":
        context.user_data["name"] = text
        context.user_data["step"] = "phone"
        await update.message.reply_text("Telefon raqamingizni yuboring:")
        return

    if step == "phone":
        context.user_data["phone"] = text
        context.user_data["step"] = "message"
        await update.message.reply_text("Murojaatingizni yozing:")
        return

    if step == "message":
        name = context.user_data.get("name")
        phone = context.user_data.get("phone")

        code = "MM-" + str(uuid.uuid4())[:8]

        supabase.table("appeals").insert({
            "appeal_code": code,
            "message": text,
            "status": "new",
            "priority": "normal"
        }).execute()

        await update.message.reply_text(f"✅ Murojaat qabul qilindi!\nID: {code}")

        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"""🔔 YANGI MUROJAAT

ID: {code}

👤 {name}
📞 {phone}

📝 {text}"""
        )

app = Application.builder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))

app.run_polling()
