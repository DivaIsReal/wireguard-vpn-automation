import subprocess
import logging
from telegram import Update
from telegram.ext import (
    ApplicationBuilder, CommandHandler,
    ContextTypes, ConversationHandler, MessageHandler, filters
)

# =============================================
# CONFIGURATION — ganti dengan nilai asli kamu
# =============================================
TOKEN = "YOUR_BOT_TOKEN"
SERVER_PUBKEY = "YOUR_SERVER_PUBLIC_KEY"
SERVER_ENDPOINT = "YOUR_SERVER_IP:51820"
VALID_PASSWORD = "YOUR_PASSWORD"

# =============================================

authenticated_users = set()
ASK_PASSWORD = 1

logging.basicConfig(level=logging.INFO)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Halo! Ketik /getconfig untuk mendapat config VPN kamu."
    )


async def getconfig(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if user_id in authenticated_users:
        await generate_config(update)
        return ConversationHandler.END

    await update.message.reply_text("Masukkan password untuk melanjutkan:")
    return ASK_PASSWORD


async def check_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if update.message.text == VALID_PASSWORD:
        authenticated_users.add(user_id)
        await update.message.reply_text("Password benar! Sedang generate config VPN...")
        await generate_config(update)
    else:
        await update.message.reply_text("Password salah! Coba lagi dengan /getconfig")
    return ConversationHandler.END


async def generate_config(update: Update):
    result = subprocess.run(
        ["/usr/local/bin/vpn-add-user.sh"],
        capture_output=True, text=True
    )
    output = result.stdout.split("---")
    private_key = output[0].strip()
    client_ip = output[2].strip()

    config = f"""[Interface]
PrivateKey = {private_key}
Address = {client_ip}/24
DNS = 8.8.8.8

[Peer]
PublicKey = {SERVER_PUBKEY}
Endpoint = {SERVER_ENDPOINT}
AllowedIPs = 10.10.0.0/24
PersistentKeepalive = 25"""

    await update.message.reply_text(
        f"Config VPN kamu:\n\n<pre>{config}</pre>",
        parse_mode="HTML"
    )


app = ApplicationBuilder().token(TOKEN).build()

conv_handler = ConversationHandler(
    entry_points=[CommandHandler("getconfig", getconfig)],
    states={
        ASK_PASSWORD: [MessageHandler(filters.TEXT & ~filters.COMMAND, check_password)]
    },
    fallbacks=[]
)

app.add_handler(CommandHandler("start", start))
app.add_handler(conv_handler)

print("Bot berjalan...")
app.run_polling()
