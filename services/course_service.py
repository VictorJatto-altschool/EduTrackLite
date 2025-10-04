from typing import List, Optional
from schemas.course import Course, CourseCreate
from services.user_service import users
from .exceptions import NotFoundError

courses: List[Course] = []
course_id_counter = 1


def reset_courses_state():
    global courses, course_id_counter
    courses = []
    course_id_counter = 1


def create_course(course: CourseCreate) -> Course:
    global course_id_counter
    new_course = Course(id=course_id_counter, **course.model_dump())
    courses.append(new_course)
    course_id_counter += 1
    return new_course


def get_course(course_id: int) -> Optional[Course]:
    for course in courses:
        if course.id == course_id:
            return course
    return None


def update_course(course_id: int, course: CourseCreate) -> Course:
    for idx, c in enumerate(courses):
        if c.id == course_id:
            updated = Course(id=course_id, **course.model_dump(), is_open=c.is_open)
            courses[idx] = updated
            return updated
    raise NotFoundError("Course not found")


def delete_course(course_id: int) -> None:
    global courses
    before = len(courses)
    courses = [c for c in courses if c.id != course_id]
    if len(courses) == before:
        raise NotFoundError("Course not found")


def close_enrollment(course_id: int) -> Course:
    for idx, c in enumerate(courses):
        if c.id == course_id:
            updated = Course(id=c.id, title=c.title, description=c.description, is_open=False)
            courses[idx] = updated
            return updated
    raise NotFoundError("Course not found")


def get_enrolled_users(course_id: int) -> List[dict]:
    # return basic user info for enrolled users
    # import here to avoid circular import at module import time
    from services.enrollment_service import get_all_enrollments

    enrolled_user_ids = {e.user_id for e in get_all_enrollments() if e.course_id == course_id}
    # return plain dicts
    return [u.model_dump() for u in users if u.id in enrolled_user_ids]
