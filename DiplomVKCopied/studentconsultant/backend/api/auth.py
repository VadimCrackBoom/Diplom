"""
Эндпоинты аутентификации.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..dependencies import authenticate_admin, create_access_token, get_current_admin
from ..schemas import Token

router = APIRouter()


@router.post("/login", response_model=Token)
async def login(
        form_data: OAuth2PasswordRequestForm = Depends(),
        db: AsyncSession = Depends(get_db)
):
    """
    Вход администратора в систему.
    Возвращает JWT токен.
    """
    admin = await authenticate_admin(
        form_data.username,
        form_data.password,
        db
    )

    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": admin.username})

    return Token(access_token=access_token, token_type="bearer")


@router.get("/me")
async def read_users_me(current_admin=Depends(get_current_admin)):
    """
    Получение информации о текущем администраторе.
    Требует авторизации.
    """
    from ..dependencies import get_current_admin

    return {
        "username": current_admin.username,
        "is_active": current_admin.is_active,
        "created_at": current_admin.created_at
    }