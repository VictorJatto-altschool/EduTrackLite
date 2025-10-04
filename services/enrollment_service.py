from typing import List
from schemas.enrollment import Enrollment, EnrollmentCreate
from .exceptions import NotFoundError, ConflictError, BadRequestError

enrollments: List[Enrollment] = []
enrollment_id_counter = 1


def reset_enrollments_state():
    global enrollments, enrollment_id_counter
    enrollments = []
    enrollment_id_counter = 1


def enroll_user(enrollment: EnrollmentCreate) -> Enrollment:
    global enrollment_id_counter
    # Check user exists and is active
    # import service functions to avoid circular imports
    from services.user_service import get_user
    from services.course_service import get_course

    user = get_user(enrollment.user_id)
    if not user:
        raise NotFoundError("User not found")
    if not user.is_active:
        raise BadRequestError("Inactive users cannot enroll")
    # Check course exists and is open
    course = get_course(enrollment.course_id)
    if not course:
        raise NotFoundError("Course not found")
    if not course.is_open:
        raise BadRequestError("Course is closed for enrollment")
    # Check not already enrolled
    if any(e.user_id == enrollment.user_id and e.course_id == enrollment.course_id for e in enrollments):
        raise ConflictError("User already enrolled in this course")
    new_enrollment = Enrollment(id=enrollment_id_counter, **enrollment.model_dump())
    enrollments.append(new_enrollment)
    enrollment_id_counter += 1
    return new_enrollment


def mark_completed(enrollment_id: int) -> Enrollment:
    for idx, e in enumerate(enrollments):
        if e.id == enrollment_id:
            updated = Enrollment(id=e.id, user_id=e.user_id, course_id=e.course_id, enrolled_date=e.enrolled_date, completed=True)
            enrollments[idx] = updated
            return updated
    raise NotFoundError("Enrollment not found")


def get_user_enrollments(user_id: int) -> List[Enrollment]:
    return [e for e in enrollments if e.user_id == user_id]


def get_all_enrollments() -> List[Enrollment]:
    return enrollments
