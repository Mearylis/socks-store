from telebot import types
from store.models import User, Category, SocksProduct, CustomerOrder
from store.services.cart_service import CartService
from store.utils.keyboards import (
    create_categories_keyboard,
    create_products_keyboard,
    create_product_actions_keyboard,
    create_cart_keyboard
)
from store.bot.core.config import BotSettings


def setup_user_handlers(bot):
    @bot.message_handler(func=lambda message: message.text == "🛍️ Каталог товаров")
    def show_catalog_categories(message):
        try:
            user = User.objects.get(telegram_id=message.from_user.id)
            categories = Category.objects.all()

            if not categories:
                bot.send_message(
                    message.chat.id,
                    "📭 В магазине пока нет категорий товаров"
                )
                return

            categories_keyboard = create_categories_keyboard(categories)

            bot.send_message(
                message.chat.id,
                "📁 Выберите категорию для просмотра товаров:",
                reply_markup=categories_keyboard
            )

        except User.DoesNotExist:
            bot.send_message(
                message.chat.id,
                "❌ Пожалуйста, сначала войдите в систему"
            )

    @bot.callback_query_handler(func=lambda call: call.data.startswith('category_'))
    def show_category_products(call):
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

            products_keyboard = create_products_keyboard(products)

            category = Category.objects.get(id=category_id)
            bot.send_message(
                call.message.chat.id,
                f"📦 Товары в категории '{category.name}':",
                reply_markup=products_keyboard
            )

        except Exception as e:
            bot.send_message(
                call.message.chat.id,
                "❌ Ошибка при загрузке товаров"
            )

    @bot.callback_query_handler(func=lambda call: call.data.startswith('product_'))
    def show_product_details(call):
        product_id = call.data.split('_')[1]

        try:
            product = SocksProduct.objects.get(id=product_id, is_active=True)
            user = User.objects.get(telegram_id=call.from_user.id)

            # Проверяем, есть ли товар в корзине пользователя
            cart_details = CartService.get_cart_details(user)
            in_cart = any(item.product.id == product.id for item in cart_details['items'])

            product_description = f"""
🧦 {product.name}

📝 {product.description}

💰 Цена: {product.price} ₸
📦 В наличии: {product.quantity} шт.
🔢 Тип: {product.get_socks_type_display()}
🏷️ Категория: {product.category.name}
            """.strip()

            actions_keyboard = create_product_actions_keyboard(product.id, in_cart)

            if product.image:
                with open(product.image.path, 'rb') as photo:
                    bot.send_photo(
                        call.message.chat.id,
                        photo,
                        caption=product_description,
                        reply_markup=actions_keyboard
                    )
            else:
                bot.send_message(
                    call.message.chat.id,
                    product_description,
                    reply_markup=actions_keyboard
                )

        except SocksProduct.DoesNotExist:
            bot.send_message(
                call.message.chat.id,
                "❌ Товар не найден"
            )

    @bot.callback_query_handler(func=lambda call: call.data.startswith('add_cart_'))
    def add_product_to_cart(call):
        product_id = call.data.split('_')[2]

        try:
            user = User.objects.get(telegram_id=call.from_user.id)
            success, message = CartService.add_to_cart(user, product_id)

            if success:
                bot.answer_callback_query(call.id, message)

                # Обновляем клавиатуру
                product = SocksProduct.objects.get(id=product_id)
                updated_keyboard = create_product_actions_keyboard(product_id, True)

                try:
                    bot.edit_message_reply_markup(
                        call.message.chat.id,
                        call.message.message_id,
                        reply_markup=updated_keyboard
                    )
                except:
                    pass
            else:
                bot.answer_callback_query(call.id, message)

        except User.DoesNotExist:
            bot.answer_callback_query(call.id, "❌ Пользователь не найден")

    @bot.message_handler(func=lambda message: message.text == "🛒 Моя корзина")
    def show_shopping_cart(message):
        try:
            user = User.objects.get(telegram_id=message.from_user.id)
            cart_details = CartService.get_cart_details(user)

            if not cart_details['items']:
                bot.send_message(
                    message.chat.id,
                    BotSettings.Messages.CART_EMPTY
                )
                return

            cart_text = "🛒 Ваша корзина:\n\n"

            for item in cart_details['items']:
                item_total = item.get_total_price()
                cart_text += f"🧦 {item.product.name}\n"
                cart_text += f"   Количество: {item.quantity} шт.\n"
                cart_text += f"   Цена за шт.: {item.product.price} ₸\n"
                cart_text += f"   Сумма: {item_total} ₸\n\n"

            cart_text += f"💵 Общая сумма: {cart_details['total_price']} ₸"
            cart_text += f"\n📦 Всего товаров: {cart_details['total_items']} шт."

            cart_keyboard = create_cart_keyboard(cart_details['items'])

            bot.send_message(
                message.chat.id,
                cart_text,
                reply_markup=cart_keyboard
            )

        except User.DoesNotExist:
            bot.send_message(
                message.chat.id,
                "❌ Пожалуйста, сначала войдите в систему"
            )

    @bot.callback_query_handler(func=lambda call: call.data.startswith('remove_'))
    def remove_item_from_cart(call):
        item_id = call.data.split('_')[1]

        try:
            user = User.objects.get(telegram_id=call.from_user.id)
            success, message = CartService.remove_from_cart(user, item_id)

            if success:
                bot.answer_callback_query(call.id, message)

                # Обновляем сообщение с корзиной
                cart_details = CartService.get_cart_details(user)

                if not cart_details['items']:
                    bot.edit_message_text(
                        BotSettings.Messages.CART_EMPTY,
                        call.message.chat.id,
                        call.message.message_id
                    )
                    return

                cart_text = "🛒 Ваша корзина:\n\n"

                for item in cart_details['items']:
                    item_total = item.get_total_price()
                    cart_text += f"🧦 {item.product.name}\n"
                    cart_text += f"   Количество: {item.quantity} шт.\n"
                    cart_text += f"   Цена за шт.: {item.product.price} ₸\n"
                    cart_text += f"   Сумма: {item_total} ₸\n\n"

                cart_text += f"💵 Общая сумма: {cart_details['total_price']} ₸"

                updated_keyboard = create_cart_keyboard(cart_details['items'])

                bot.edit_message_text(
                    cart_text,
                    call.message.chat.id,
                    call.message.message_id,
                    reply_markup=updated_keyboard
                )

            else:
                bot.answer_callback_query(call.id, message)

        except User.DoesNotExist:
            bot.answer_callback_query(call.id, "❌ Пользователь не найден")

    @bot.message_handler(func=lambda message: message.text == "📦 Мои заказы")
    def show_user_orders(message):
        try:
            user = User.objects.get(telegram_id=message.from_user.id)
            orders = CustomerOrder.objects.filter(user=user).order_by('-created_at')

            if not orders:
                bot.send_message(
                    message.chat.id,
                    "📭 У вас пока нет заказов"
                )
                return

            orders_text = "📦 История ваших заказов:\n\n"

            for order in orders:
                orders_text += f"🔢 Заказ #{order.id}\n"
                orders_text += f"💵 Сумма: {order.total_amount} ₸\n"
                orders_text += f"📊 Статус: {order.get_status_display()}\n"
                orders_text += f"📅 Дата: {order.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"

            bot.send_message(message.chat.id, orders_text)

        except User.DoesNotExist:
            bot.send_message(
                message.chat.id,
                "❌ Пожалуйста, сначала войдите в систему"
            )

            @bot.message_handler(func=lambda message: message.text == "📦 Мои заказы")
            def handle_my_orders(message):
                try:
                    user = User.objects.get(telegram_id=message.from_user.id)
                    orders = CustomerOrder.objects.filter(user=user).order_by('-created_at')

                    if not orders:
                        bot.send_message(
                            message.chat.id,
                            "📭 У вас пока нет заказов"
                        )
                        return

                    orders_text = "📦 История ваших заказов:\n\n"

                    for order in orders:
                        orders_text += f"🔢 Заказ #{order.id}\n"
                        orders_text += f"💵 Сумма: {order.total_amount} ₸\n"
                        orders_text += f"📊 Статус: {order.get_status_display()}\n"
                        orders_text += f"📅 Дата: {order.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"

                    bot.send_message(message.chat.id, orders_text)

                except User.DoesNotExist:
                    bot.send_message(
                        message.chat.id,
                        "❌ Пожалуйста, сначала войдите в систему"
                    )

            @bot.message_handler(func=lambda message: message.text == "🛒 Моя корзина")
            def handle_my_cart(message):
                show_shopping_cart(message)

                @bot.message_handler(func=lambda message: message.text == "👤 Профиль")
                def handle_profile(message):
                    try:
                        user = User.objects.get(telegram_id=message.from_user.id)

                        profile_text = (
                            f"👤 Ваш профиль:\n\n"
                            f"🆔 ID: {user.id}\n"
                            f"👤 Имя: {user.username}\n"
                            f"📧 Email: {user.email or 'Не указан'}\n"
                            f"🎭 Роль: {user.get_role_display()}\n"
                            f"📅 Регистрация: {user.date_joined.strftime('%d.%m.%Y')}"
                        )

                        bot.send_message(message.chat.id, profile_text)

                    except User.DoesNotExist:
                        bot.send_message(
                            message.chat.id,
                            "❌ Пожалуйста, сначала войдите в систему"
                        )