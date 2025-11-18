from django.contrib.auth import authenticate
from store.models import User

class UserService:
    @staticmethod
    def authenticate_user(login, password):
        user = authenticate(username=login, password=password)
        return user

    @staticmethod
    def register_user(username, email, password, role='user', **extra_fields):
        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                role=role,
                **extra_fields
            )
            return True, user
        except Exception as e:
            return False, str(e)

    @staticmethod
    def update_telegram_id(user, telegram_id):
        try:
            user.telegram_id = telegram_id
            user.save()
            return True, "Telegram ID обновлен"
        except Exception as e:
            return False, str(e)

    @staticmethod
    def get_user_by_telegram_id(telegram_id):
        try:
            return User.objects.get(telegram_id=telegram_id)
        except User.DoesNotExist:
            return None