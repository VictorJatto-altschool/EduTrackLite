from fastapi import APIRouter, HTTPException
from schemas.enrollment import Enrollment, EnrollmentCreate
from services.enrollment_service import enrollments, enroll_user, mark_completed, get_user_enrollments, get_all_enrollments
from services.exceptions import NotFoundError, ConflictError, BadRequestError

router = APIRouter()

@router.post("/", response_model=Enrollment, status_code=201)
def enroll(enrollment: EnrollmentCreate):
    try:
        return enroll_user(enrollment)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except BadRequestError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=409, detail=str(e))

@router.post("/{enrollment_id}/complete", response_model=Enrollment)
def complete(enrollment_id: int):
    try:
        return mark_completed(enrollment_id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/user/{user_id}", response_model=list[Enrollment])
def user_enrollments(user_id: int):
    return get_user_enrollments(user_id)

@router.get("/", response_model=list[Enrollment])
def list():
    return get_all_enrollments()
