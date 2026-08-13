from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from database import Base

class Classroom(Base):
    __tablename__ = "classrooms"

    id = Column(Integer, primary_key=True, index=True)
    class_code = Column(String(20), unique=True, nullable=False)
    class_name = Column(String(100), nullable=False)
    max_students = Column(Integer, default=30)
    status = Column(Boolean, default=True)

    students = relationship("Student", back_populates="classroom")