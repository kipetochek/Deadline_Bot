import logging
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from config import BOT_TOKEN
from database import db
from handlers.start_handlers import start, help_command, stats_command
from handlers.deadline_handlers import (
    add_deadline, list_deadlines, delete_deadline, 
    clear_deadlines, cleanup_command, show_homework,
    search_deadlines, upcoming_deadlines
)
from handlers.echo_handlers import echo

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def setup_handlers(application):
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("stats", stats_command))
    application.add_handler(CommandHandler("add", add_deadline))
    application.add_handler(CommandHandler("list", list_deadlines))
    application.add_handler(CommandHandler("hw", show_homework))
    application.add_handler(CommandHandler("upcoming", upcoming_deadlines))
    application.add_handler(CommandHandler("search", search_deadlines))
    application.add_handler(CommandHandler("delete", delete_deadline))
    application.add_handler(CommandHandler("clear", clear_deadlines))
    application.add_handler(CommandHandler("cleanup", cleanup_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
    
    logger.info("Все обработчики зарегистрированы")

def main():
    logger.info("Запускаем бота...")
    
    try:
        from database import db
        logger.info("База данных готова к работе")
    except Exception as e:
        logger.error(f"Ошибка инициализации базы данных: {e}")
        return
    
    application = Application.builder().token(BOT_TOKEN).build()
    setup_handlers(application)
    
    logger.info("Бот запущен и готов к работе!")
    application.run_polling()

if __name__ == '__main__':
    main()
