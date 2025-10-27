from telegram import Update
from telegram.ext import ContextTypes
import logging

logger = logging.getLogger(__name__)

async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    
    if any(word in user_text.lower() for word in ['привет', 'hello', 'hi']):
        await update.message.reply_text("Привет! 👋 Напиши /help для списка команд")
    elif any(word in user_text.lower() for word in ['спасибо', 'thanks']):
        await update.message.reply_text("Пожалуйста! 😊")
    else:
        await update.message.reply_text(
            f"Вы сказали: {user_text}\n\n"
            "Используй /help чтобы узнать что я умею"
        )
