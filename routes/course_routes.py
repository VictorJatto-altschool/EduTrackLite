from fastapi import APIRouter, HTTPException
from schemas.course import Course, CourseCreate
from services.course_service import courses, create_course, get_course, update_course, delete_course, close_enrollment, get_enrolled_users
from services.exceptions import NotFoundError

router = APIRouter()

@router.post("/", response_model=Course, status_code=201)
def create(course: CourseCreate):
    return create_course(course)

@router.get("/{course_id}", response_model=Course)
def read(course_id: int):
    course = get_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course

@router.get("/", response_model=list[Course])
def list():
    return courses

@router.put("/{course_id}", response_model=Course)
def update(course_id: int, course: CourseCreate):
    try:
        return update_course(course_id, course)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.delete("/{course_id}", status_code=204)
def delete(course_id: int):
    try:
        delete_course(course_id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/{course_id}/close", response_model=Course)
def close(course_id: int):
    try:
        return close_enrollment(course_id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/{course_id}/users", response_model=list)
def enrolled_users(course_id: int):
    return get_enrolled_users(course_id)
