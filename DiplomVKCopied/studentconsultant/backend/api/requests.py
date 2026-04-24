"""
Эндпоинты для работы с запросами студентов.
"""
import json
import os
import shutil
import uuid
from typing import List, Optional
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from sqlalchemy.orm import selectinload
import aiofiles

from ..database import get_db
from ..models import StudentRequest, Document
from ..schemas import RequestCreate, RequestResponse, RequestUpdate, QuestionResponse, DocumentResponse
from ..config import UPLOAD_DIR, MAX_FILE_SIZE
from ..dependencies import get_current_admin

router = APIRouter()

from pathlib import Path

def load_knowledge_base():
    kb_path = Path("knowledge_base.json")
    if kb_path.exists():
        with open(kb_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

KNOWLEDGE_BASE = load_knowledge_base()

# ========== QUESTIONS (статические маршруты — первыми) ==========

@router.get("/questions/")
async def get_questions():
    return KNOWLEDGE_BASE

@router.get("/questions/search/")
async def search_questions(q: str = Query(..., min_length=2)):
    query = q.lower()
    results = []
    for question in KNOWLEDGE_BASE:
        search_text = f"{question['title']} {question['question']} {' '.join(question.get('tags', []))}".lower()
        if query in search_text:
            results.append(question)
    return results

@router.get("/questions/{question_id}")
async def get_question(question_id: str):
    for question in KNOWLEDGE_BASE:
        if question['id'] == question_id:
            return question
    raise HTTPException(status_code=404, detail="Question not found")

# ========== REQUESTS (статические → динамические) ==========

# POST — создание (статика)
@router.post("/", response_model=RequestResponse, status_code=201)
async def create_request(
    data: str = Form(...),
    files: List[UploadFile] = File(...),
    db: AsyncSession = Depends(get_db)
):
    try:
        student_data = json.loads(data)
        request_data = RequestCreate(**student_data)
    except (json.JSONDecodeError, ValueError) as e:
        raise HTTPException(status_code=400, detail=f"Invalid data format: {str(e)}")

    db_request = StudentRequest(
        question_id=request_data.question_id,
        question_text=request_data.question_text,
        fio=request_data.fio,
        phone=request_data.phone,
        faculty=request_data.faculty,
        course=request_data.course,
        status="new"
    )
    db.add(db_request)
    await db.flush()

    request_dir = os.path.join(UPLOAD_DIR, db_request.id)
    os.makedirs(request_dir, exist_ok=True)

    for file in files:
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in ['.pdf', '.jpg', '.jpeg', '.png']:
            raise HTTPException(status_code=400, detail=f"File type {file_ext} not allowed")

        content = await file.read()

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail=f"File {file.filename} too large")

        safe_filename = f"{uuid.uuid4()}{file_ext}"
        file_path = os.path.join(request_dir, safe_filename)

        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(content)

        db_document = Document(
            request_id=db_request.id,
            filename=file.filename,
            filepath=os.path.join(db_request.id, safe_filename),
            content_type=file.content_type or "application/octet-stream",
            size=len(content)
        )
        db.add(db_document)

    await db.commit()
    await db.refresh(db_request)

    result = await db.execute(
        select(StudentRequest)
        .where(StudentRequest.id == db_request.id)
        .options(selectinload(StudentRequest.documents))
    )
    db_request = result.scalar_one()

    from ..admin.router import notify_admins
    await notify_admins(db_request)

    return db_request

# GET / — список всех запросов (статика)
@router.get("/", response_model=List[RequestResponse])
async def get_requests(
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    _ = Depends(get_current_admin)
):
    query = select(StudentRequest).options(selectinload(StudentRequest.documents)).order_by(desc(StudentRequest.created_at))
    if status:
        query = query.where(StudentRequest.status == status)

    result = await db.execute(query)
    requests = result.scalars().all()
    return requests

# GET /{request_id} — конкретный запрос (динамика)
@router.get("/{request_id}", response_model=RequestResponse)
async def get_request(
    request_id: str,
    db: AsyncSession = Depends(get_db),
    _ = Depends(get_current_admin)
):
    result = await db.execute(
        select(StudentRequest)
        .where(StudentRequest.id == request_id)
        .options(selectinload(StudentRequest.documents))
    )
    request = result.scalar_one_or_none()
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    return request

# PATCH /{request_id} — обновление
@router.patch("/{request_id}", response_model=RequestResponse)
async def update_request(
    request_id: str,
    update_data: RequestUpdate,
    db: AsyncSession = Depends(get_db),
    _ = Depends(get_current_admin)
):
    result = await db.execute(
        select(StudentRequest)
        .where(StudentRequest.id == request_id)
        .options(selectinload(StudentRequest.documents))
    )
    request = result.scalar_one_or_none()
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")

    if update_data.status:
        request.status = update_data.status
        if update_data.status == "processed":
            request.processed_at = datetime.utcnow()
    if update_data.notes:
        request.notes = update_data.notes

    await db.commit()
    await db.refresh(request)
    return request

# DELETE /{request_id} — удаление
@router.delete("/{request_id}")
async def delete_request(
    request_id: str,
    db: AsyncSession = Depends(get_db),
    _ = Depends(get_current_admin)
):
    """Удалить запрос."""
    result = await db.execute(
        select(StudentRequest)
        .where(StudentRequest.id == request_id)
        .options(selectinload(StudentRequest.documents))
    )
    request = result.scalar_one_or_none()

    if not request:
        raise HTTPException(status_code=404, detail="Request not found")

    # Удаляем файлы
    request_dir = os.path.join(UPLOAD_DIR, request.id)
    if os.path.exists(request_dir):
        shutil.rmtree(request_dir)

    # Удаляем из БД
    await db.delete(request)
    await db.commit()

    return {"status": "ok", "message": f"Request {request_id} deleted"}