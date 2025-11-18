from telebot import types
from django.contrib.auth import authenticate
from store.models import User
from store.bot.core.session_manager import session_manager
from store.bot.core.config import BotSettings
from store.utils.keyboards import create_main_menu, create_login_keyboard


def setup_auth_handlers(bot):
    @bot.message_handler(commands=['start'])
    def handle_start_command(message):
        user_id = message.from_user.id
        username = message.from_user.username or "Пользователь"

        try:
            user = User.objects.get(telegram_id=user_id)
            welcome_message = f"С возвращением, {user.username}! 👋"
            menu_keyboard = create_main_menu(user.role)

            bot.send_message(
                message.chat.id,
                welcome_message,
                reply_markup=menu_keyboard
            )

        except User.DoesNotExist:
            welcome_message = BotSettings.Messages.WELCOME
            login_keyboard = create_login_keyboard()

            bot.send_message(
                message.chat.id,
                welcome_message,
                reply_markup=login_keyboard
            )

    @bot.message_handler(func=lambda message: message.text == "🔐 Войти в систему")
    def handle_login_request(message):
        session = session_manager.get_or_create_session(message.from_user.id)

        bot.send_message(
            message.chat.id,
            BotSettings.Messages.LOGIN_PROMPT
        )

        session.current_state = 'awaiting_login'

    @bot.message_handler(func=lambda message:
    session_manager.get_session(message.from_user.id) and
    session_manager.get_session(message.from_user.id).current_state == 'awaiting_login')
    def process_login_input(message):
        session = session_manager.get_session(message.from_user.id)
        session.set_login(message.text.strip())

        bot.send_message(
            message.chat.id,
            BotSettings.Messages.PASSWORD_PROMPT
        )

    @bot.message_handler(func=lambda message:
    session_manager.get_session(message.from_user.id) and
    session_manager.get_session(message.from_user.id).current_state == 'awaiting_password')
    def process_password_input(message):
        user_id = message.from_user.id
        session = session_manager.get_session(user_id)
        session.set_password(message.text.strip())

        credentials = session.get_credentials()
        user = authenticate(
            username=credentials['login'],
            password=credentials['password']
        )

        if user is not None:
            user.telegram_id = user_id
            user.save()

            success_message = BotSettings.Messages.LOGIN_SUCCESS.format(
                username=user.username
            )
            menu_keyboard = create_main_menu(user.role)

            bot.send_message(
                message.chat.id,
                success_message,
                reply_markup=menu_keyboard
            )

            session_manager.clear_session(user_id)

        else:
            bot.send_message(
                message.chat.id,
                BotSettings.Messages.LOGIN_FAILED
            )

            session_manager.clear_session(user_id)

            login_keyboard = create_login_keyboard()
            bot.send_message(
                message.chat.id,
                "Хотите попробовать еще раз?",
                reply_markup=login_keyboard
            )