from telegram import Update
from telegram.ext import ContextTypes
import logging
from datetime import datetime, timedelta
from database import db

logger = logging.getLogger(__name__)

async def add_deadline(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    expired_count = db.cleanup_expired_deadlines(user_id)
    cleanup_message = f"\nУдалено просроченных дедлайнов: {expired_count}" if expired_count > 0 else ""
    
    if not context.args or len(context.args) < 4:
        await update.message.reply_text(
            "Формат команды:\n"
            "/add [предмет] [дата ГГГГ-ММ-ДД] [задание] [описание]\n\n"
            "Пример:\n"
            '/add "Математика" 2025-10-25 "Решить задачи" "Из учебника"'
        )
        return
    
    try:
        subject = context.args[0]
        date = context.args[1]
        homework = context.args[2]
        description = " ".join(context.args[3:])
        
        datetime.strptime(date, '%Y-%m-%d')
        
        today = datetime.now().strftime('%Y-%m-%d')
        if date < today:
            await update.message.reply_text(
                "Нельзя добавить дедлайн с прошедшей датой!\n"
                f"Сегодня: {today}"
            )
            return
        
        deadline_id = db.add_deadline(user_id, subject, date, homework, description)
        
        if deadline_id != -1:
            await update.message.reply_text(
                f"Дедлайн добавлен!{cleanup_message}\n\n"
                f"Предмет: {subject}\n"
                f"Дата: {date}\n"
                f"Задание: {homework}\n"
                f"Описание: {description if description else 'Нет описания'}\n\n"
                f"Используй /list чтобы посмотреть все дедлайны\n"
                f"Используй /delete [номер] чтобы удалить"
            )
        else:
            await update.message.reply_text("Ошибка при добавлении дедлайна в базу данных!")
        
    except ValueError:
        await update.message.reply_text(
            "Неправильный формат даты!\n"
            "Используй формат: ГГГГ-ММ-ДД\n"
            "Пример: 2024-12-25"
        )

async def list_deadlines(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    expired_count = db.cleanup_expired_deadlines(user_id)
    cleanup_message = f"\nУдалено просроченных: {expired_count}" if expired_count > 0 else ""
    
    deadlines = db.get_active_deadlines(user_id)
    
    if not deadlines:
        await update.message.reply_text(
            "Список дедлайнов пуст!\n\n"
            "Добавь первый дедлайн командой /add"
        )
        return
    
    response = f"Ваши дедлайны:{cleanup_message}\n\n"
    
    for deadline in deadlines:
        response += (
            f"#{deadline['id']} - {deadline['subject']}\n"
            f"   {deadline['date']}\n"
            f"   {deadline['homework']}\n"
        )
        
        if deadline['description']:
            response += f"   {deadline['description']}\n"
            
        response += f"   ────────────────────\n"
    
    response += "\nДля удаления используй: /delete [номер]"
    
    await update.message.reply_text(response)

async def show_homework(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    deadlines = db.get_active_deadlines(user_id)
    
    if not deadlines:
        await update.message.reply_text(
            "Нет активных заданий!\n\n"
            "Добавь первое задание командой /add"
        )
        return
    
    response = "Активные задания:\n\n"
    
    for deadline in deadlines:
        response += (
            f"{deadline['subject']} (до {deadline['date']})\n"
            f"   {deadline['homework']}\n"
            f"   ────────────────────\n"
        )
    
    await update.message.reply_text(response)

async def upcoming_deadlines(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    
    days = 7
    if context.args:
        try:
            days = int(context.args[0])
            if days <= 0:
                await update.message.reply_text("Количество дней должно быть положительным числом!")
                return
            if days > 30:
                await update.message.reply_text("Показываю дедлайны только на ближайшие 30 дней")
                days = 30
        except ValueError:
            await update.message.reply_text("Неправильный формат числа дней!")
            return
    
    deadlines = db.get_upcoming_deadlines(user_id, days)
    
    if not deadlines:
        await update.message.reply_text(
            f"Нет дедлайнов на ближайшие {days} дней!\n\n"
            "Добавь новый дедлайн командой /add"
        )
        return
    
    response = f"Дедлайны на ближайшие {days} дней:\n\n"
    
    for deadline in deadlines:
        response += (
            f"{deadline['subject']}\n"
            f"   {deadline['date']}\n"
            f"   {deadline['homework']}\n"
        )
        
        if deadline['description']:
            response += f"   {deadline['description']}\n"
            
        response += f"   ────────────────────\n"
    
    await update.message.reply_text(response)

async def search_deadlines(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    
    if not context.args:
        await update.message.reply_text(
            "Формат команды:\n"
            "/search [текст для поиска]\n\n"
            "Пример:\n"
            "/search математика\n"
            "/search 'лабораторная работа'"
        )
        return
    
    search_term = " ".join(context.args)
    deadlines = db.search_deadlines(user_id, search_term)
    
    if not deadlines:
        await update.message.reply_text(
            f"По запросу '{search_term}' ничего не найдено\n\n"
            "Попробуй другие ключевые слова"
        )
        return
    
    response = f"Результаты поиска '{search_term}':\n\n"
    
    for deadline in deadlines:
        response += (
            f"#{deadline['id']} - {deadline['subject']}\n"
            f"   {deadline['date']}\n"
            f"   {deadline['homework']}\n"
        )
        
        if deadline['description']:
            response += f"   {deadline['description']}\n"
            
        response += f"   ────────────────────\n"
    
    await update.message.reply_text(response)

async def delete_deadline(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "Укажи номер дедлайна для удаления!\n\n"
            "Формат:\n"
            "/delete [номер]\n\n"
            "Пример:\n"
            "/delete 1\n\n"
            "Сначала посмотри номера дедлайнов командой /list"
        )
        return
    
    try:
        deadline_id = int(context.args[0])
        user_id = update.message.from_user.id
        
        deadline = db.get_deadline_by_id(deadline_id, user_id)
        
        if deadline:
            if db.delete_deadline(deadline_id, user_id):
                await update.message.reply_text(
                    f"Дедлайн удален!\n\n"
                    f"Предмет: {deadline['subject']}\n"
                    f"Дата: {deadline['date']}\n"
                    f"Задание: {deadline['homework']}\n"
                    f"Описание: {deadline['description'] if deadline['description'] else 'Нет описания'}"
                )
            else:
                await update.message.reply_text("Ошибка при удалении дедлайна!")
        else:
            await update.message.reply_text(
                f"Дедлайн с номером #{deadline_id} не найден!\n\n"
                "Используй /list чтобы посмотреть доступные дедлайны"
            )
            
    except ValueError:
        await update.message.reply_text(
            "Неправильный формат номера!\n"
            "Номер должен быть целым числом.\n"
            "Пример: /delete 1"
        )

async def clear_deadlines(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    
    deadlines = db.get_user_deadlines(user_id)
    count = len(deadlines)
    
    if count == 0:
        await update.message.reply_text("Список дедлайнов и так пуст!")
        return
    
    deleted_count = db.delete_all_user_deadlines(user_id)
    
    await update.message.reply_text(
        f"Удалены все дедлайны! ({deleted_count} шт.)\n\n"
        "Список очищен полностью."
    )

async def cleanup_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    
    expired_count = db.cleanup_expired_deadlines(user_id)
    active_count = len(db.get_active_deadlines(user_id))
    
    if expired_count > 0:
        await update.message.reply_text(
            f"Удалено просроченных дедлайнов: {expired_count}\n\n"
            f"Осталось активных: {active_count}"
        )
    else:
        await update.message.reply_text(
            "Нет просроченных дедлайнов для удаления!\n\n"
            f"Активных дедлайнов: {active_count}"
        )
