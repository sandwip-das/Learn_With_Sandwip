"""Academic API v1 URL routing."""
from django.urls import path

from .views import BookmarkLessonView, EnrollCourseView, MyBookmarksView, MyEnrollmentsView
from .feedback_views import LessonFeedbackView, MyFeedbackView

app_name = "academic-v1"

urlpatterns = [
    path("me/feedback/", MyFeedbackView.as_view(), name="my-feedback"),
    path("lessons/<uuid:lesson_public_id>/feedback/", LessonFeedbackView.as_view(), name="lesson-feedback"),
    path("me/enrollments/", MyEnrollmentsView.as_view(), name="my-enrollments"),
    path("courses/<uuid:course_public_id>/enroll/", EnrollCourseView.as_view(), name="enroll-course"),
    path("me/bookmarks/", MyBookmarksView.as_view(), name="my-bookmarks"),
    path("lessons/<uuid:lesson_public_id>/bookmark/", BookmarkLessonView.as_view(), name="lesson-bookmark"),
]
