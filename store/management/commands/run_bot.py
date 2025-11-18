from django.core.management.base import BaseCommand
from store.bot.main import create_bot


class Command(BaseCommand):
    help = 'Запускает Telegram бота магазина носков'

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('Запуск Telegram бота магазина носков...')
        )

        try:
            bot = create_bot()
            bot.run()
        except KeyboardInterrupt:
            self.stdout.write(
                self.style.WARNING('Бот остановлен пользователем')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Ошибка при запуске бота: {e}')
            )

