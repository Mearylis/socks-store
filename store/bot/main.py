import os
import django
import logging

# Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'socks_bot.settings')
django.setup()

import telebot
from store.bot.core.config import BotSettings
from store.bot.handlers.auth_handlers import setup_auth_handlers
from store.bot.handlers.user_handlers import setup_user_handlers
from store.bot.handlers.admin_handlers import setup_admin_handlers

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


class SocksStoreBot:
    def __init__(self, token):
        self.bot = telebot.TeleBot(token)
        self.logger = logger
        self.setup_handlers()

    def setup_handlers(self):
        """Настройка всех обработчиков бота"""
        setup_auth_handlers(self.bot)
        setup_user_handlers(self.bot)
        setup_admin_handlers(self.bot)

        # Обработчик неизвестных команд
        @self.bot.message_handler(func=lambda message: True)
        def handle_unknown_message(message):
            self.bot.send_message(
                message.chat.id,
                "🤔 Я не понял вашу команду. Пожалуйста, используйте кнопки меню."
            )

    def run(self):
        """Запуск бота"""
        self.logger.info("Бот магазина носков запущен...")

        try:
            self.bot.polling(none_stop=True, interval=0)
        except Exception as e:
            self.logger.error(f"Ошибка при работе бота: {e}")
            self.logger.info("Перезапуск бота через 5 секунд...")
            import time
            time.sleep(5)
            self.run()


def create_bot():
    """Создание и настройка экземпляра бота"""
    token = BotSettings.BOT_TOKEN

    if token == "YOUR_BOT_TOKEN_HERE":
        raise ValueError(
            "Пожалуйста, установите действительный BOT_TOKEN в settings.py"
        )

    return SocksStoreBot(token)


if __name__ == '__main__':
    bot = create_bot()
    bot.run()