from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime


class RequestCreate(BaseModel):
    """Схема для создания запроса."""
    question_id: str = Field(..., min_length=1, max_length=50)
    question_text: str = Field(..., min_length=5, max_length=500)
    fio: str = Field(..., min_length=5, max_length=100)
    phone: str = Field(..., min_length=10, max_length=20)
    faculty: str = Field(..., min_length=3, max_length=100)
    course: int = Field(..., ge=1, le=6)

    @validator('phone')
    def validate_phone(cls, v):
        """Валидация номера телефона."""
        import re
        cleaned = re.sub(r'[^\d+]', '', v)
        if not re.match(r'^\+7\d{10}$', cleaned):
            raise ValueError('Phone must be in format +7XXXXXXXXXX')
        return cleaned

    @validator('fio')
    def validate_fio(cls, v):
        """Валидация ФИО."""
        if len(v.split()) < 2:
            raise ValueError('FIO must contain at least last name and first name')
        return v.strip()


class DocumentResponse(BaseModel):
    """Схема для ответа с информацией о документе."""
    id: str
    filename: str
    filepath: str
    content_type: str
    size: int

    class Config:
        from_attributes = True


class RequestResponse(BaseModel):
    """Схема для ответа с информацией о запросе."""
    id: str
    question_id: str
    question_text: str
    fio: str
    phone: str
    faculty: str
    course: int
    status: str
    created_at: datetime
    processed_at: Optional[datetime] = None
    documents: List[DocumentResponse] = []

    class Config:
        from_attributes = True


class RequestUpdate(BaseModel):
    """Схема для обновления запроса."""
    status: Optional[str] = None
    notes: Optional[str] = None

    @validator('status')
    def validate_status(cls, v):
        if v and v not in ['new', 'processing', 'processed']:
            raise ValueError('Status must be one of: new, processing, processed')
        return v


class Token(BaseModel):
    """Схема для JWT токена."""
    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Данные токена."""
    username: Optional[str] = None


class AdminLogin(BaseModel):
    """Схема для логина администратора."""
    username: str
    password: str


class QuestionResponse(BaseModel):
    """Схема для вопроса из базы знаний."""
    id: str
    title: str
    question: str
    answer: str
    requires_documents: bool = False
    tags: List[str] = []