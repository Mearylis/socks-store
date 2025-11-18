from telebot import types
from store.bot.core.config import BotSettings


def create_main_menu(user_role):
    if user_role in ['admin', 'superadmin']:
        buttons = BotSettings.Keyboards.MAIN_MENU_ADMIN
    else:
        buttons = BotSettings.Keyboards.MAIN_MENU_USER

    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)

    for row in buttons:
        keyboard.row(*[types.KeyboardButton(button) for button in row])

    return keyboard


def create_login_keyboard():
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    login_button = types.KeyboardButton("🔐 Войти в систему")
    keyboard.add(login_button)
    return keyboard


def create_categories_keyboard(categories):
    keyboard = types.InlineKeyboardMarkup(row_width=2)

    for category in categories:
        button = types.InlineKeyboardButton(
            text=category.name,
            callback_data=f"category_{category.id}"
        )
        keyboard.add(button)

    return keyboard


def create_products_keyboard(products):
    keyboard = types.InlineKeyboardMarkup(row_width=1)

    for product in products:
        button = types.InlineKeyboardButton(
            text=f"🧦 {product.name} - {product.price} ₸",
            callback_data=f"product_{product.id}"
        )
        keyboard.add(button)

    return keyboard


def create_product_actions_keyboard(product_id, in_cart=False):
    keyboard = types.InlineKeyboardMarkup(row_width=2)

    add_to_cart_btn = types.InlineKeyboardButton(
        text="🛒 Добавить в корзину",
        callback_data=f"add_cart_{product_id}"
    )

    view_cart_btn = types.InlineKeyboardButton(
        text="📋 Посмотреть корзину",
        callback_data="view_cart"
    )

    if in_cart:
        keyboard.add(types.InlineKeyboardButton(
            text="✅ Уже в корзине",
            callback_data="already_in_cart"
        ))
    else:
        keyboard.add(add_to_cart_btn)

    keyboard.add(view_cart_btn)

    return keyboard


def create_cart_keyboard(cart_items):
    keyboard = types.InlineKeyboardMarkup()

    for item in cart_items:
        keyboard.add(types.InlineKeyboardButton(
            text=f"❌ {item.product.name}",
            callback_data=f"remove_{item.id}"
        ))

    if cart_items:
        keyboard.add(types.InlineKeyboardButton(
            text="✅ Оформить заказ",
            callback_data="checkout"
        ))

    keyboard.add(types.InlineKeyboardButton(
        text="🗑️ Очистить корзину",
        callback_data="clear_cart"
    ))

    return keyboard