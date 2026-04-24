"""
Административная панель.
"""
from .router import router as admin_router
from .router import ws_router as admin_ws_router

__all__ = ['admin_router', 'admin_ws_router']