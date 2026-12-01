"""Public read-only platform API routes."""
from django.urls import path
from .views import PublicCMSView, PublicNavigationView, StaffCourseDetailView, StaffCourseView

app_name = "platform-v1"
urlpatterns = [
    path("staff/courses/", StaffCourseView.as_view(), name="staff-courses"),
    path("staff/courses/<uuid:public_id>/", StaffCourseDetailView.as_view(), name="staff-course-detail"),
    path("cms/", PublicCMSView.as_view(), name="cms"),
    path("navigation/", PublicNavigationView.as_view(), name="navigation"),
]
