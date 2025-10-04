from fastapi import FastAPI
from routes.user_routes import router as user_router
from routes.course_routes import router as course_router
from routes.enrollment_routes import router as enrollment_router

app = FastAPI(title="EduTrack Lite API")

app.include_router(user_router, prefix="/users", tags=["Users"])
app.include_router(course_router, prefix="/courses", tags=["Courses"])
app.include_router(enrollment_router, prefix="/enrollments", tags=["Enrollments"])
