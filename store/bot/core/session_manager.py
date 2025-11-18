from django.utils import timezone
from datetime import timedelta


class UserSession:
    def __init__(self, user_id):
        self.user_id = user_id
        self.login = None
        self.current_state = None
        self.created_at = timezone.now()
        self.last_activity = timezone.now()
        self.temp_data = {}

    def update_activity(self):
        self.last_activity = timezone.now()

    def is_expired(self):
        return timezone.now() - self.last_activity > timedelta(hours=1)

    def set_login(self, login):
        self.login = login
        self.current_state = 'awaiting_password'
        self.update_activity()

    def set_password(self, password):
        self.temp_data['password'] = password
        self.current_state = None
        self.update_activity()

    def get_credentials(self):
        return {
            'login': self.login,
            'password': self.temp_data.get('password')
        }

    def clear_temp_data(self):
        self.temp_data = {}
        self.current_state = None


class SessionManager:
    def __init__(self):
        self.sessions = {}

    def get_session(self, user_id):
        if user_id in self.sessions:
            session = self.sessions[user_id]
            if session.is_expired():
                del self.sessions[user_id]
                return None
            session.update_activity()
            return session

        return None

    def create_session(self, user_id):
        session = UserSession(user_id)
        self.sessions[user_id] = session
        return session

    def get_or_create_session(self, user_id):
        session = self.get_session(user_id)
        if session is None:
            session = self.create_session(user_id)
        return session

    def clear_session(self, user_id):
        if user_id in self.sessions:
            del self.sessions[user_id]


# Глобальный менеджер сессий
session_manager = SessionManager()