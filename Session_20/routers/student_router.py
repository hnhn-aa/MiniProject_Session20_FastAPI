from fastapi import APIRouter, Depends, Request, status, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timezone

from database import get_db
from schemas.response import BaseResponse
from schemas.student import StudentCreate, StudentUpdate, StudentResponse
from services.student_service import StudentService

router = APIRouter(prefix="/students", tags=["Students"])

def build_response(status_code: int, message: str, data: any, path: str, error: str = None):
    return BaseResponse(
        statusCode=status_code,
        message=message,
        data=data,
        error=error,
        timestamp=datetime.now(timezone.utc),
        path=path
    )

def raise_err(status_code: int, message: str, error_code: str, path: str):
    raise HTTPException(
        status_code=status_code,
        detail=build_response(status_code, message, None, path, error_code).model_dump(mode="json")
    )

def validate_classroom_capacity(db: Session, class_id: int, path: str):
    classroom = StudentService.get_classroom_by_id(db, class_id)
    if not classroom:
        raise_err(status.HTTP_404_NOT_FOUND, "Không tìm thấy lớp học!", "ERR-CLASS-404", path)
    if not classroom.status:
        raise_err(status.HTTP_400_BAD_REQUEST, "Lớp học đang dừng hoạt động!", "ERR-CLASS-INACTIVE", path)
        
    current_students = StudentService.count_students_in_class(db, class_id)
    if current_students >= classroom.max_students:
        raise_err(status.HTTP_400_BAD_REQUEST, "Lớp học đã đủ số lượng sinh viên!", "ERR-CLASS-FULL", path)

@router.get("", response_model=BaseResponse[List[StudentResponse]])
def get_students(
    request: Request,
    search: Optional[str] = None,
    class_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    students = StudentService.get_students(db, search, class_id)
    return build_response(status.HTTP_200_OK, "Lấy danh sách sinh viên thành công!", students, request.url.path)

@router.get("/{student_id}", response_model=BaseResponse[StudentResponse])
def get_student_detail(student_id: int, request: Request, db: Session = Depends(get_db)):
    student = StudentService.get_student_by_id(db, student_id)
    if not student:
        raise_err(status.HTTP_404_NOT_FOUND, "Không tìm thấy sinh viên!", "ERR-STUDENT-404", request.url.path)
        
    return build_response(status.HTTP_200_OK, "Lấy thông tin sinh viên thành công!", student, request.url.path)

@router.post("", response_model=BaseResponse[StudentResponse], status_code=status.HTTP_201_CREATED)
def create_student(payload: StudentCreate, request: Request, db: Session = Depends(get_db)):
    # Validations
    validate_classroom_capacity(db, payload.class_id, request.url.path)
    
    if StudentService.check_student_code_exists(db, payload.student_code):
        raise_err(status.HTTP_400_BAD_REQUEST, "Mã sinh viên đã tồn tại!", "ERR-STUDENT-CODE-EXISTS", request.url.path)
        
    if StudentService.check_email_exists(db, payload.email):
        raise_err(status.HTTP_400_BAD_REQUEST, "Email đã tồn tại!", "ERR-EMAIL-EXISTS", request.url.path)

    new_student = StudentService.create_student(db, payload)
    return build_response(status.HTTP_201_CREATED, "Thêm mới sinh viên thành công!", new_student, request.url.path)

@router.put("/{student_id}", response_model=BaseResponse[StudentResponse])
def update_student(student_id: int, payload: StudentUpdate, request: Request, db: Session = Depends(get_db)):
    student = StudentService.get_student_by_id(db, student_id)
    if not student:
        raise_err(status.HTTP_404_NOT_FOUND, "Không tìm thấy sinh viên!", "ERR-STUDENT-404", request.url.path)

    if payload.class_id and payload.class_id != student.class_id:
        validate_classroom_capacity(db, payload.class_id, request.url.path)

    if payload.student_code and StudentService.check_student_code_exists(db, payload.student_code, student_id):
        raise_err(status.HTTP_400_BAD_REQUEST, "Mã sinh viên đã bị trùng với sinh viên khác!", "ERR-STUDENT-CODE-EXISTS", request.url.path)

    if payload.email and StudentService.check_email_exists(db, payload.email, student_id):
        raise_err(status.HTTP_400_BAD_REQUEST, "Email đã bị trùng với sinh viên khác!", "ERR-EMAIL-EXISTS", request.url.path)

    updated_student = StudentService.update_student(db, student, payload)
    return build_response(status.HTTP_200_OK, "Cập nhật sinh viên thành công!", updated_student, request.url.path)