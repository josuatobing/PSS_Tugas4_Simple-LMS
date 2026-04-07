from ninja import Router, Query
from django.shortcuts import get_object_or_404
from django.db.models import Q
from typing import Optional
from .models import Course, Lesson
from django.contrib.auth.models import User
from .permissions import is_instructor, is_admin, is_student
from config.auth import JWTAuth
from ninja.errors import HttpError

router = Router()


@router.get("", auth=None)
def list_courses(request, skip: int = Query(0), limit: int = Query(10), search: str = Query(None)):
    """List all courses with pagination and search"""
    queryset = Course.objects.select_related('instructor', 'category')
    
    if search:
        queryset = queryset.filter(
            Q(name__icontains=search) | Q(description__icontains=search)
        )
    
    total = queryset.count()
    courses = queryset[skip:skip+limit]
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": [
            {
                "id": c.id,
                "name": c.name,
                "description": c.description,
                "instructor": c.instructor.username,
                "category": c.category.name if c.category else None
            }
            for c in courses
        ]
    }


@router.get("/{course_id}", auth=None)
def get_course_detail(request, course_id: int):
    """Get course detail with lessons"""
    course = get_object_or_404(Course, id=course_id)
    lessons = Lesson.objects.filter(course=course).order_by('order')
    
    return {
        "id": course.id,
        "name": course.name,
        "description": course.description,
        "instructor": course.instructor.username,
        "category": course.category.name if course.category else None,
        "lessons": [
            {
                "id": l.id,
                "title": l.title,
                "order": l.order
            }
            for l in lessons
        ]
    }


@router.post("", auth=JWTAuth())
def create_course(request, name: str, description: str, category_id: Optional[int] = None):
    """Create course (Instructor only)"""
    is_instructor(request.auth)

    course = Course.objects.create(
        name=name,
        description=description,
        instructor=request.auth,
        category_id=category_id
    )

    return {
        "id": course.id,
        "name": course.name,
        "message": "Course created successfully"
    }


@router.patch("/{course_id}", auth=JWTAuth())
def update_course(request, course_id: int, name: Optional[str] = None, description: Optional[str] = None, category_id: Optional[int] = None):
    """Update course (Owner/Instructor only)"""
    is_instructor(request.auth)

    course = get_object_or_404(Course, id=course_id)

    if course.instructor != request.auth:
        raise HttpError(403, "You can only update your own course")

    if name:
        course.name = name
    if description:
        course.description = description
    if category_id:
        course.category_id = category_id

    course.save()

    return {
        "id": course.id,
        "message": "Course updated successfully"
    }


@router.delete("/{course_id}", auth=JWTAuth())
def delete_course(request, course_id: int):
    """Delete course (Admin only)"""
    is_admin(request.auth)

    course = get_object_or_404(Course, id=course_id)
    course.delete()

    return {"message": "Course deleted successfully"}