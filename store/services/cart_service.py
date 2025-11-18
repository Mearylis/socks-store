from django.db import transaction
from store.models import ShoppingCart, CartItem, SocksProduct


class CartService:
    @staticmethod
    def get_user_cart(user):
        cart, created = ShoppingCart.objects.get_or_create(user=user)
        return cart

    @staticmethod
    def add_to_cart(user, product_id, quantity=1):
        try:
            product = SocksProduct.objects.get(id=product_id, is_active=True)

            if product.quantity < quantity:
                return False, "Недостаточно товара на складе"

            cart = CartService.get_user_cart(user)

            cart_item, created = CartItem.objects.get_or_create(
                cart=cart,
                product=product,
                defaults={'quantity': quantity}
            )

            if not created:
                cart_item.quantity += quantity
                cart_item.save()

            return True, "Товар успешно добавлен в корзину"

        except SocksProduct.DoesNotExist:
            return False, "Товар не найден"

    @staticmethod
    def update_cart_item(user, item_id, new_quantity):
        try:
            cart_item = CartItem.objects.get(
                id=item_id,
                cart__user=user
            )

            if new_quantity <= 0:
                cart_item.delete()
                return True, "Товар удален из корзины"

            if cart_item.product.quantity < new_quantity:
                return False, "Недостаточно товара на складе"

            cart_item.quantity = new_quantity
            cart_item.save()

            return True, "Количество обновлено"

        except CartItem.DoesNotExist:
            return False, "Элемент корзины не найден"

    @staticmethod
    def remove_from_cart(user, item_id):
        try:
            cart_item = CartItem.objects.get(
                id=item_id,
                cart__user=user
            )
            cart_item.delete()
            return True, "Товар удален из корзины"
        except CartItem.DoesNotExist:
            return False, "Элемент корзины не найден"

    @staticmethod
    def clear_cart(user):
        cart = CartService.get_user_cart(user)
        cart.items.all().delete()
        return True, "Корзина очищена"

    @staticmethod
    def get_cart_details(user):
        cart = CartService.get_user_cart(user)
        items = cart.items.select_related('product').all()

        total_price = sum(item.get_total_price() for item in items)
        total_items = sum(item.quantity for item in items)

        return {
            'cart': cart,
            'items': items,
            'total_price': total_price,
            'total_items': total_items
        }