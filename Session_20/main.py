from fastapi import FastAPI, Request
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse

from database import engine, Base
import models.user
import models.classroom
import models.student
import models.course

from routers.student_router import router as student_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Student Management API")

@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):
    if isinstance(exc.detail, dict):
        return JSONResponse(status_code=exc.status_code, content=exc.detail)
    return JSONResponse(status_code=exc.status_code, content={"message": str(exc.detail)})

app.include_router(student_router)