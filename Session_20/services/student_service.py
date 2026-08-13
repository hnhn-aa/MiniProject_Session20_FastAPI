from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_
from models.student import Student
from models.classroom import Classroom
from schemas.student import StudentCreate, StudentUpdate

class StudentService:

    @staticmethod
    def get_students(db: Session, search: str = None, class_id: int = None):
        query = db.query(Student).options(joinedload(Student.classroom))

        if class_id:
            query = query.filter(Student.class_id == class_id)
        
        if search:
            search_fmt = f"%{search}%"
            query = query.filter(
                or_(
                    Student.full_name.ilike(search_fmt),
                    Student.student_code.ilike(search_fmt),
                    Student.email.ilike(search_fmt)
                )
            )

        return query.all()

    @staticmethod
    def get_student_by_id(db: Session, student_id: int):
        return db.query(Student).options(joinedload(Student.classroom)).filter(Student.id == student_id).first()

    @staticmethod
    def get_classroom_by_id(db: Session, class_id: int):
        return db.query(Classroom).filter(Classroom.id == class_id).first()

    @staticmethod
    def count_students_in_class(db: Session, class_id: int) -> int:
        return db.query(Student).filter(Student.class_id == class_id).count()

    @staticmethod
    def check_student_code_exists(db: Session, code: str, exclude_id: int = None):
        query = db.query(Student).filter(Student.student_code == code)
        if exclude_id:
            query = query.filter(Student.id != exclude_id)
        return query.first() is not None

    @staticmethod
    def check_email_exists(db: Session, email: str, exclude_id: int = None):
        query = db.query(Student).filter(Student.email == email)
        if exclude_id:
            query = query.filter(Student.id != exclude_id)
        return query.first() is not None

    @staticmethod
    def create_student(db: Session, payload: StudentCreate):
        new_student = Student(**payload.model_dump())
        db.add(new_student)
        db.commit()
        db.refresh(new_student)
        db.refresh(new_student, attribute_names=["classroom"])
        return new_student

    @staticmethod
    def update_student(db: Session, student: Student, payload: StudentUpdate):
        update_data = payload.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(student, key, value)
            
        db.commit()
        db.refresh(student)
        db.refresh(student, attribute_names=["classroom"])
        return student