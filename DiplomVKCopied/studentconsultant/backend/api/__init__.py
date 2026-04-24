"""
API эндпоинты.
"""
from .auth import router as auth_router
from .requests import router as requests_router

__all__ = ['auth_router', 'requests_router']