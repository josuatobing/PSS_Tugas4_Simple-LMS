from ninja import NinjaAPI
from courses.api import router as courses_router
from courses.auth_api import router as auth_router
from courses.enrollment_api import router as enrollment_router
from config.auth import JWTAuth

api = NinjaAPI(
    title="Simple LMS API",
)

api.add_router("/auth/", auth_router)
api.add_router("/enrollments/", enrollment_router)
api.add_router("/courses/", courses_router)