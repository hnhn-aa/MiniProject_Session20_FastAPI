from pydantic import BaseModel

class ClassroomResponse(BaseModel):
    id: int
    class_code: str
    class_name: str
    max_students: int
    status: bool

    class Config:
        from_attributes = True