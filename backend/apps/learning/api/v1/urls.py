"""Learning API v1 URL routing."""
from django.urls import path

from .views import CourseDetailView, CourseLessonsView, CourseListView, LessonProgressView, MyEnrollmentsView, MyProgressView, TaxonomyView

app_name = "learning-v1"

urlpatterns = [
    path("taxonomy/", TaxonomyView.as_view(), name="taxonomy"),
    path("courses/", CourseListView.as_view(), name="course-list"),
    path("courses/<slug:slug>/", CourseDetailView.as_view(), name="course-detail"),
    path("courses/<slug:slug>/lessons/", CourseLessonsView.as_view(), name="course-lessons"),
    path("me/enrollments/", MyEnrollmentsView.as_view(), name="my-enrollments"),
    path("me/progress/", MyProgressView.as_view(), name="my-progress"),
    path("lessons/<uuid:public_id>/progress/", LessonProgressView.as_view(), name="lesson-progress"),
]
