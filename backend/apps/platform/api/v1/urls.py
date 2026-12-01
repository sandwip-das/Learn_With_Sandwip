"""Public read-only platform API routes."""
from django.urls import path
from .views import PublicCMSView, PublicNavigationView, StaffCourseDetailView, StaffCourseView
from .notification_views import MarkNotificationReadView, MyNotificationsView

app_name = "platform-v1"
urlpatterns = [
    path("me/notifications/", MyNotificationsView.as_view(), name="my-notifications"),
    path("me/notifications/<uuid:public_id>/read/", MarkNotificationReadView.as_view(), name="notification-read"),
    path("staff/courses/", StaffCourseView.as_view(), name="staff-courses"),
    path("staff/courses/<uuid:public_id>/", StaffCourseDetailView.as_view(), name="staff-course-detail"),
    path("cms/", PublicCMSView.as_view(), name="cms"),
    path("navigation/", PublicNavigationView.as_view(), name="navigation"),
]
