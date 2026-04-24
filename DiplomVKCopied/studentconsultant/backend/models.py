import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Boolean, Integer, Text, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base


def generate_uuid():
    """Генерирует уникальный ID."""
    return str(uuid.uuid4())


class Admin(Base):
    """Модель администратора системы."""
    __tablename__ = "admins"

    id = Column(String, primary_key=True, default=generate_uuid)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Admin {self.username}>"


class StudentRequest(Base):
    """Модель запроса студента."""
    __tablename__ = "student_requests"

    id = Column(String, primary_key=True, default=generate_uuid)
    question_id = Column(String, nullable=False, index=True)
    question_text = Column(Text, nullable=False)
    fio = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    faculty = Column(String, nullable=False)
    course = Column(Integer, nullable=False)
    status = Column(String, default="new", nullable=False, index=True)  # new, processing, processed
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    processed_at = Column(DateTime, nullable=True)
    processed_by = Column(String, ForeignKey("admins.id"), nullable=True)
    notes = Column(Text, nullable=True)  # Заметки администратора

    # Связи
    documents = relationship(
        "Document",
        back_populates="request",
        cascade="all, delete-orphan",
        lazy="selectin"
    )
    admin = relationship("Admin", lazy="selectin")

    def __repr__(self):
        return f"<StudentRequest {self.id} - {self.fio}>"


class Document(Base):
    """Модель загруженного документа."""
    __tablename__ = "documents"

    id = Column(String, primary_key=True, default=generate_uuid)
    request_id = Column(String, ForeignKey("student_requests.id", ondelete="CASCADE"), nullable=False)
    filename = Column(String, nullable=False)
    filepath = Column(String, nullable=False)
    content_type = Column(String, nullable=False)
    size = Column(Integer, nullable=False)  # Размер в байтах
    uploaded_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Связи
    request = relationship("StudentRequest", back_populates="documents")

    def __repr__(self):
        return f"<Document {self.filename}>"