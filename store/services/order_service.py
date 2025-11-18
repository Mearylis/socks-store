from django.db import transaction
from store.models import CustomerOrder, OrderItem, ShoppingCart, CartItem


class OrderService:
    @staticmethod
    @transaction.atomic
    def create_order_from_cart(user):
        try:
            cart = ShoppingCart.objects.get(user=user)
            cart_items = CartItem.objects.filter(cart=cart)

            if not cart_items:
                return False, "Корзина пуста"

            # Проверяем доступность товаров
            for item in cart_items:
                if item.product.quantity < item.quantity:
                    return False, f"Недостаточно товара: {item.product.name}"

            # Считаем общую сумму
            total_amount = sum(item.get_total_price() for item in cart_items)

            # Создаем заказ
            order = CustomerOrder.objects.create(
                user=user,
                total_amount=total_amount
            )

            # Создаем элементы заказа и обновляем количество товаров
            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price
                )

                # Уменьшаем количество товара на складе
                item.product.quantity -= item.quantity
                item.product.save()

            # Очищаем корзину
            cart_items.delete()

            return True, order

        except ShoppingCart.DoesNotExist:
            return False, "Корзина не найдена"
        except Exception as e:
            return False, f"Ошибка при создании заказа: {str(e)}"

    @staticmethod
    def get_user_orders(user):
        return CustomerOrder.objects.filter(user=user).order_by('-created_at')

    @staticmethod
    def get_order_details(order_id, user):
        try:
            order = CustomerOrder.objects.get(id=order_id, user=user)
            order_items = order.items.all()
            return True, {'order': order, 'items': order_items}
        except CustomerOrder.DoesNotExist:
            return False, "Заказ не найден"