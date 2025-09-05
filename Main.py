from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
import logging

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)

# === BOT SETTINGS ===
BOT_TOKEN = "8022177802:AAEzhfDegCX8anD71Qg_UgQhU-CtdefhhBw"
GROUP_LINK = "https://t.me/+zW71qqPTjbc2ZGRk"
ADMIN_ID = 7827592028
REFERRAL_AMOUNT = 50
MIN_WITHDRAW = 1000

# === USER DATA STORAGE (simple dictionary) ===
users = {}

# === START COMMAND ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id

    # Register user if not in dict
    if user_id not in users:
        users[user_id] = {"balance": 0, "referrals": 0, "account": None}

    # Handle referrals
    if context.args:
        ref_id = int(context.args[0])
        if ref_id != user_id and ref_id in users:
            users[ref_id]["referrals"] += 1
            users[ref_id]["balance"] += REFERRAL_AMOUNT

    keyboard = [[InlineKeyboardButton("✅ Join Group", url=GROUP_LINK)],
                [InlineKeyboardButton("➡️ Confirm", callback_data="confirm_join")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        f"👋 Welcome, {user.first_name}!\n\n💰 Earn ₦{REFERRAL_AMOUNT} per referral!\n\n"
        f"📌 Minimum withdrawal: ₦{MIN_WITHDRAW}\n"
        "👉 Join our group to unlock your dashboard.",
        reply_markup=reply_markup,
    )

# === CONFIRM GROUP JOIN ===
async def confirm_join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id

    keyboard = [
        [InlineKeyboardButton("🔗 Invite Friends", callback_data="invite")],
        [InlineKeyboardButton("📊 Dashboard", callback_data="dashboard")],
        [InlineKeyboardButton("💵 Withdraw", callback_data="withdraw")],
        [InlineKeyboardButton("📝 Submit Account Details", callback_data="submit_account")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.answer()
    await query.edit_message_text("✅ You have unlocked your dashboard!", reply_markup=reply_markup)

# === INVITE FRIENDS ===
async def invite(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.callback_query.from_user.id
    ref_link = f"https://t.me/{context.bot.username}?start={user_id}"
    await update.callback_query.answer()
    await update.callback_query.edit_message_text(
        f"🎉 Share this link with your friends to earn ₦{REFERRAL_AMOUNT} each:\n\n{ref_link}"
    )

# === DASHBOARD ===
async def dashboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.callback_query.from_user.id
    data = users.get(user_id, {"balance": 0, "referrals": 0})

    text = (
        f"📊 Your Dashboard:\n\n"
        f"- Total Referrals: {data['referrals']}\n"
        f"- Balance: ₦{data['balance']}"
    )
    await update.callback_query.answer()
    await update.callback_query.edit_message_text(text)

# === WITHDRAW ===
async def withdraw(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.callback_query.from_user.id
    data = users.get(user_id, {"balance": 0, "account": None})

    if data["balance"] >= MIN_WITHDRAW:
        if data["account"]:
            await update.callback_query.answer()
            await update.callback_query.edit_message_text(
                f"💰 Withdrawal request submitted!\n\n"
                f"Amount: ₦{data['balance']}\nAccount: {data['account']}\n\n"
                "✅ Admin will process shortly."
            )
            # Reset balance after withdrawal
            data["balance"] = 0
        else:
            await update.callback_query.edit_message_text(
                "⚠️ Please submit your account details first using the menu."
            )
    else:
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(
            f"❌ You need at least ₦{MIN_WITHDRAW} to withdraw.\nKeep referring friends!"
        )

# === SUBMIT ACCOUNT DETAILS ===
async def submit_account(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    await update.callback_query.edit_message_text(
        "📝 Send me your account details in this format:\n\n"
        "`Bank Name - Account Name - Account Number`\n\n"
        "Example:\nAccess Bank - Ola Yinka - 0123456789",
        parse_mode="Markdown",
    )
    context.user_data["awaiting_account"] = True

async def save_account(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("awaiting_account"):
        users[update.message.from_user.id]["account"] = update.message.text
        context.user_data["awaiting_account"] = False
        await update.message.reply_text("✅ Account details saved successfully!")

# === ADMIN COMMAND: CHECK USERS ===
async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id == ADMIN_ID:
        total_users = len(users)
        await update.message.reply_text(f"👑 Admin Panel:\nTotal Users: {total_users}")
    else:
        await update.message.reply_text("❌ You are not authorized.")

# === BUTTON HANDLER ===
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data

    if data == "confirm_join":
        await confirm_join(update, context)
    elif data == "invite":
        await invite(update, context)
    elif data == "dashboard":
        await dashboard(update, context)
    elif data == "withdraw":
        await withdraw(update, context)
    elif data == "submit_account":
        await submit_account(update, context)

# === MAIN FUNCTION ===
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, save_account))

    print("✅ Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
