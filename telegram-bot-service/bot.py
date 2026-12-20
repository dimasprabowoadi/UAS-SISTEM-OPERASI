import os, threading
import httpx, uvicorn
from fastapi import FastAPI
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

BACKEND_URL = os.getenv('BACKEND_URL', 'http://backend-service:8000')
TOKEN = os.environ['TELEGRAM_BOT_TOKEN']

health_app = FastAPI()

@health_app.get('/health')
def health():
    return {'status': 'ok'}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('Halo! Saya TanyaTA UNESA. Tanyakan aturan Pedoman Tugas Akhir UNESA 2024 dengan bahasa sehari-hari.')

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('Ketik pertanyaanmu, misalnya: Bagaimana cara lulus tanpa skripsi? Jawaban dibatasi pada isi pedoman.')

async def answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.chat.send_action('typing')
    try:
        async with httpx.AsyncClient(timeout=180) as client:
            r = await client.post(BACKEND_URL + '/ask', json={'question': update.message.text})
            r.raise_for_status()
            data = r.json()
        pages = ', '.join(str(s['page']) for s in data['sources'])
        text = data['answer'] + '\n\nSumber: halaman PDF ' + pages
    except Exception:
        text = 'Maaf, layanan sedang sibuk. Coba lagi sebentar.'
    await update.message.reply_text(text)

if __name__ == '__main__':
    threading.Thread(target=lambda: uvicorn.run(health_app, host='0.0.0.0', port=8080), daemon=True).start()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('help', help_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, answer))
    app.run_polling()
