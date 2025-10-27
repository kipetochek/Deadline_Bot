from telegram import Update
from telegram.ext import ContextTypes
import logging
from database import db

logger = logging.getLogger(__name__)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    user_id = update.message.from_user.id
    expired_count = db.cleanup_expired_deadlines(user_id)
    cleanup_message = f"\nУдалено просроченных дедлайнов: {expired_count}" if expired_count > 0 else ""
    
    await update.message.reply_text(
        f"Привет, {user.first_name}! 👋\n"
        "Я бот для отслеживания учебных дедлайнов.\n\n"
        "Основные команды:\n"
        "/start - начать работу\n"
        "/help - помощь\n"
        "/add - добавить дедлайн\n"
        "/list - показать дедлайны\n"
        "/hw - показать только задания\n"
        "/upcoming - ближайшие дедлайны\n"
        "/search - поиск дедлайнов\n"
        "/stats - статистика\n\n"
        "Управление:\n"
        "/delete - удалить дедлайн\n"
        "/cleanup - очистить просроченные\n"
        "/clear - удалить все дедлайны\n\n"
        f"{cleanup_message}"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Помощь по командам:\n\n"
        "Основные:\n"
        "/start - начать работу\n"
        "/help - эта справка\n"
        "/add [предмет] [дата] [задание] [описание] - добавить дедлайн\n"
        "/list - показать все дедлайны\n"
        "/hw - показать только задания\n"
        "/upcoming [дни] - дедлайны на ближайшие дни\n"
        "/search [текст] - поиск дедлайнов\n"
        "/stats - статистика\n\n"
        "Удаление:\n"
        "/delete [номер] - удалить конкретный дедлайн\n"
        "/cleanup - автоматически удалить просроченные\n"
        "/clear - удалить ВСЕ дедлайны\n\n"
        "Примеры:\n"
        '/add "Математика" 2025-10-25 "Решить задачи" "Из учебника"\n'
        "/upcoming 5\n"
        "/search 'математика'\n"
        "/delete 1"
    )

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    stats = db.get_user_stats(user_id)
    
    if not stats:
        await update.message.reply_text(
            "Статистика недоступна\n\n"
            "Добавь первый дедлайн командой /add"
        )
        return
    
    response = "Статистика ваших дедлайнов:\n\n"
    response += f"Всего дедлайнов: {stats['total']}\n"
    response += f"Активных: {stats['active']}\n"
    response += f"Просроченных: {stats['expired']}\n\n"
    
    if stats['nearest_deadline'] and stats['nearest_deadline']['subject']:
        nearest = stats['nearest_deadline']
        response += f"Ближайший дедлайн:\n"
        response += f"   {nearest['subject']}\n"
        response += f"   {nearest['date']}\n"
        response += f"   {nearest['homework']}\n\n"
    
    if stats['popular_subject'] and stats['popular_subject']['subject']:
        popular = stats['popular_subject']
        response += f"Самый частый предмет:\n"
        response += f"   {popular['subject']} ({popular['count']} дедлайнов)"
    
    await update.message.reply_text(response)
