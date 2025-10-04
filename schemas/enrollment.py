from pydantic import BaseModel
from datetime import date

class EnrollmentBase(BaseModel):
    user_id: int
    course_id: int
    enrolled_date: date

class EnrollmentCreate(EnrollmentBase):
    pass

class Enrollment(EnrollmentBase):
    id: int
    completed: bool = False
