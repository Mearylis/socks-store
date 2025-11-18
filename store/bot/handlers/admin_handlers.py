from telebot import types
from store.models import User, Category, SocksProduct, CustomerOrder  # Добавлен CustomerOrder
from store.bot.core.session_manager import session_manager
from store.bot.core.config import BotSettings, ProductSettings
from store.utils.keyboards import create_categories_keyboard


def setup_admin_handlers(bot):
    @bot.message_handler(func=lambda message: message.text == "📦 Добавить товар")
    def handle_add_product(message):
        try:
            user = User.objects.get(telegram_id=message.from_user.id)
            if not user.is_admin():
                bot.send_message(
                    message.chat.id,
                    "❌ У вас нет прав для добавления товаров"
                )
                return

            session = session_manager.get_or_create_session(message.from_user.id)
            session.current_state = 'awaiting_product_name'
            session.temp_data = {}

            bot.send_message(
                message.chat.id,
                "📝 Введите название нового товара:"
            )

        except User.DoesNotExist:
            bot.send_message(
                message.chat.id,
                "❌ Пользователь не найден"
            )

    @bot.message_handler(func=lambda message:
    session_manager.get_session(message.from_user.id) and
    session_manager.get_session(message.from_user.id).current_state == 'awaiting_product_name')
    def process_product_name(message):
        session = session_manager.get_session(message.from_user.id)
        session.temp_data['name'] = message.text
        session.current_state = 'awaiting_product_description'

        bot.send_message(
            message.chat.id,
            "📄 Введите описание товара:"
        )

    @bot.message_handler(func=lambda message:
    session_manager.get_session(message.from_user.id) and
    session_manager.get_session(message.from_user.id).current_state == 'awaiting_product_description')
    def process_product_description(message):
        session = session_manager.get_session(message.from_user.id)
        session.temp_data['description'] = message.text
        session.current_state = 'awaiting_product_price'

        bot.send_message(
            message.chat.id,
            "💰 Введите цену товара (только число):"
        )

    @bot.message_handler(func=lambda message:
    session_manager.get_session(message.from_user.id) and
    session_manager.get_session(message.from_user.id).current_state == 'awaiting_product_price')
    def process_product_price(message):
        try:
            price = float(message.text)
            if price <= 0:
                raise ValueError("Цена должна быть положительной")

            session = session_manager.get_session(message.from_user.id)
            session.temp_data['price'] = price
            session.current_state = 'awaiting_product_quantity'

            bot.send_message(
                message.chat.id,
                "📦 Введите количество товара на складе:"
            )

        except ValueError:
            bot.send_message(
                message.chat.id,
                "❌ Пожалуйста, введите корректную цену (только число):"
            )

    @bot.message_handler(func=lambda message:
    session_manager.get_session(message.from_user.id) and
    session_manager.get_session(message.from_user.id).current_state == 'awaiting_product_quantity')
    def process_product_quantity(message):
        try:
            quantity = int(message.text)
            if quantity < 0:
                raise ValueError("Количество не может быть отрицательным")

            session = session_manager.get_session(message.from_user.id)
            session.temp_data['quantity'] = quantity
            session.current_state = 'awaiting_product_type'

            keyboard = types.InlineKeyboardMarkup(row_width=2)

            for type_id, type_name in ProductSettings.SOCKS_TYPES.items():
                keyboard.add(types.InlineKeyboardButton(
                    text=f"Тип {type_id}: {type_name}",
                    callback_data=f"admin_type_{type_id}"
                ))

            bot.send_message(
                message.chat.id,
                "🔢 Выберите тип носков:",
                reply_markup=keyboard
            )

        except ValueError:
            bot.send_message(
                message.chat.id,
                "❌ Пожалуйста, введите корректное количество (целое число):"
            )

    @bot.callback_query_handler(func=lambda call: call.data.startswith('admin_type_'))
    def process_product_type(call):
        session = session_manager.get_session(call.from_user.id)
        if not session or session.current_state != 'awaiting_product_type':
            return

        socks_type = int(call.data.split('_')[2])
        session.temp_data['socks_type'] = socks_type
        session.current_state = 'awaiting_product_category'

        categories = Category.objects.all()
        if not categories:
            bot.send_message(
                call.message.chat.id,
                "❌ Нет доступных категорий. Сначала создайте категории через админку."
            )
            session_manager.clear_session(call.from_user.id)
            return

        categories_keyboard = types.InlineKeyboardMarkup(row_width=2)

        for category in categories:
            categories_keyboard.add(types.InlineKeyboardButton(
                text=category.name,
                callback_data=f"admin_category_{category.id}"
            ))

        bot.send_message(
            call.message.chat.id,
            "🏷️ Выберите категорию для товара:",
            reply_markup=categories_keyboard
        )

    @bot.callback_query_handler(func=lambda call: call.data.startswith('admin_category_'))
    def process_product_category(call):
        try:
            user = User.objects.get(telegram_id=call.from_user.id)
            session = session_manager.get_session(call.from_user.id)

            if not session or session.current_state != 'awaiting_product_category':
                return

            category_id = int(call.data.split('_')[2])

            # Создаем товар
            product = SocksProduct.objects.create(
                name=session.temp_data['name'],
                description=session.temp_data['description'],
                price=session.temp_data['price'],
                quantity=session.temp_data['quantity'],
                socks_type=session.temp_data['socks_type'],
                category_id=category_id,
                created_by=user
            )

            success_message = (
                f"✅ Товар успешно добавлен!\n\n"
                f"🧦 Название: {product.name}\n"
                f"📝 Описание: {product.description}\n"
                f"💰 Цена: {product.price} ₸\n"
                f"📦 Количество: {product.quantity} шт.\n"
                f"🔢 Тип: {product.get_socks_type_display()}\n"
                f"🏷️ Категория: {product.category.name}"
            )

            bot.send_message(
                call.message.chat.id,
                success_message
            )

            # Очищаем сессию
            session_manager.clear_session(call.from_user.id)

        except Exception as e:
            bot.send_message(
                call.message.chat.id,
                f"❌ Ошибка при создании товара: {str(e)}"
            )
            session_manager.clear_session(call.from_user.id)

    @bot.message_handler(func=lambda message: message.text == "📊 Статистика")
    def handle_statistics(message):
        try:
            user = User.objects.get(telegram_id=message.from_user.id)
            if not user.is_admin():
                bot.send_message(
                    message.chat.id,
                    "❌ У вас нет прав для просмотра статистики"
                )
                return

            total_users = User.objects.count()
            total_products = SocksProduct.objects.count()
            active_products = SocksProduct.objects.filter(is_active=True).count()
            total_categories = Category.objects.count()
            total_orders = CustomerOrder.objects.count()

            stats_message = (
                "📊 Статистика магазина:\n\n"
                f"👥 Пользователей: {total_users}\n"
                f"📦 Товаров: {total_products}\n"
                f"✅ Активных товаров: {active_products}\n"
                f"🏷️ Категорий: {total_categories}\n"
                f"📋 Заказов: {total_orders}"
            )

            bot.send_message(message.chat.id, stats_message)

        except User.DoesNotExist:
            bot.send_message(message.chat.id, "❌ Пользователь не найден")

    @bot.message_handler(func=lambda message: message.text == "👥 Пользователи")
    def handle_users_list(message):
        try:
            user = User.objects.get(telegram_id=message.from_user.id)
            if user.role != 'superadmin':
                bot.send_message(
                    message.chat.id,
                    "❌ Только суперадминистратор может просматривать пользователей"
                )
                return

            users = User.objects.all().order_by('-date_joined')[:10]

            if not users:
                bot.send_message(message.chat.id, "📭 Пользователей не найдено")
                return

            users_list = "👥 Последние пользователи:\n\n"

            for user in users:
                users_list += (
                    f"👤 {user.username}\n"
                    f"   Роль: {user.get_role_display()}\n"
                    f"   Дата: {user.date_joined.strftime('%d.%m.%Y')}\n\n"
                )

            bot.send_message(message.chat.id, users_list)

        except User.DoesNotExist:
            bot.send_message(message.chat.id, "❌ Пользователь не найден")

    @bot.callback_query_handler(func=lambda call: call.data.startswith('category_'))
    def show_category_products(call):
        # Проверяем, что это не админская сессия
        session = session_manager.get_session(call.from_user.id)
        if session and session.current_state in ['awaiting_product_type', 'awaiting_product_category']:
            return

        category_id = call.data.split('_')[1]

        try:
            products = SocksProduct.objects.filter(
                category_id=category_id,
                is_active=True,
                quantity__gt=0
            )

            if not products:
                bot.send_message(
                    call.message.chat.id,
                    "😔 В этой категории пока нет товаров"
                )
                return

            products_keyboard = create_categories_keyboard(products)

            category = Category.objects.get(id=category_id)
            bot.send_message(
                call.message.chat.id,
                f"📦 Товары в категории '{category.name}':",
                reply_markup=products_keyboard
            )

        except Exception as e:
            bot.send_message(
                call.message.chat.id,
                f"❌ Ошибка при загрузке товаров: {str(e)}"
            )