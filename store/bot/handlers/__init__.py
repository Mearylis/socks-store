from .auth_handlers import setup_auth_handlers
from .user_handlers import setup_user_handlers
from .admin_handlers import setup_admin_handlers

__all__ = [
    'setup_auth_handlers',
    'setup_user_handlers',
    'setup_admin_handlers'
]