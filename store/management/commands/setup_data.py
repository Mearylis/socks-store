from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from store.models import Category, SocksProduct


class Command(BaseCommand):
    help = 'Создает начальные данные для магазина носков'

    def handle(self, *args, **options):
        User = get_user_model()

        # Создаем суперадминистратора
        if not User.objects.filter(username='superadmin').exists():
            User.objects.create_superuser(
                username='superadmin',
                email='superadmin@store.com',
                password='superadmin123',
                role='superadmin',
                telegram_id='123456789'
            )
            self.stdout.write(
                self.style.SUCCESS('✅ Суперадминистратор создан')
            )

        # Создаем администратора Galym
        if not User.objects.filter(username='galym').exists():
            User.objects.create_user(
                username='galym',
                email='galym@store.com',
                password='12345678',
                role='admin',
                first_name='Galym',
                last_name='Batay'
            )
            self.stdout.write(
                self.style.SUCCESS('✅ Администратор Galym создан')
            )

        # Создаем тестового пользователя
        if not User.objects.filter(username='user1').exists():
            User.objects.create_user(
                username='user1',
                email='user1@store.com',
                password='user1123',
                role='user',
                first_name='Test',
                last_name='User'
            )
            self.stdout.write(
                self.style.SUCCESS('✅ Тестовый пользователь создан')
            )

        # Создаем категории
        categories_data = [
            'Спортивные носки',
            'Повседневные носки',
            'Зимние носки',
            'Летние носки',
            'Бизнес класс'
        ]

        for cat_name in categories_data:
            Category.objects.get_or_create(name=cat_name)

        self.stdout.write(
            self.style.SUCCESS('✅ Категории товаров созданы')
        )

        self.stdout.write(
            self.style.SUCCESS('🎉 Начальные данные успешно созданы!')
        )