from django.db import transaction
from django.utils import timezone
from rest_framework import generics, serializers, status
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.academic.models import Bookmark, Enrollment, EnrollmentStatus
from apps.learning.models import Course, Lesson, PublicationStatus
from .serializers import BookmarkSerializer, EnrollmentSerializer


class MyEnrollmentsView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = EnrollmentSerializer
    queryset = Enrollment.objects.none()

    def get_queryset(self):
        return Enrollment.objects.filter(student=self.request.user).select_related("course").order_by("-enrolled_at")


class EnrollCourseView(APIView):
    serializer_class = EnrollmentSerializer
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, course_public_id):
        from rest_framework.exceptions import ValidationError
        try:
            course = Course.objects.select_for_update().get(
                public_id=course_public_id,
                publication_status=PublicationStatus.PUBLISHED,
                archived_at__isnull=True,
            )
        except Course.DoesNotExist as exc:
            raise NotFound() from exc
        if course.access_type != "free":
            raise PermissionDenied("Self-service enrollment is available for free courses only.")
        if not request.user.can_authenticate:
            raise PermissionDenied("Active account required.")
        enrollment = Enrollment.objects.filter(
            student=request.user, course=course, batch=None,
            enrollment_status=EnrollmentStatus.ACTIVE,
        ).first()
        created = enrollment is None
        if created:
            enrollment = Enrollment.objects.create(
                student=request.user, course=course, batch=None,
                enrollment_status=EnrollmentStatus.ACTIVE,
            )
        return Response(EnrollmentSerializer(enrollment).data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class MyBookmarksView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = BookmarkSerializer
    queryset = Bookmark.objects.none()

    def get_queryset(self):
        return Bookmark.objects.filter(user=self.request.user).select_related("lesson").order_by("-created_at")


class BookmarkLessonView(APIView):
    serializer_class = BookmarkSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request, lesson_public_id):
        try:
            lesson = Lesson.objects.select_related("section__course").get(
                public_id=lesson_public_id,
                publication_status=PublicationStatus.PUBLISHED,
                section__publication_status=PublicationStatus.PUBLISHED,
            )
        except Lesson.DoesNotExist as exc:
            raise NotFound() from exc
        if lesson.access_type == "premium" and not Enrollment.objects.filter(
            student=request.user,
            course=lesson.section.course,
            enrollment_status=EnrollmentStatus.ACTIVE,
        ).exists():
            raise PermissionDenied("Active course enrollment required.")
        bookmark, _ = Bookmark.objects.get_or_create(user=request.user, lesson=lesson)
        return Response(BookmarkSerializer(bookmark).data, status=status.HTTP_201_CREATED)

    def delete(self, request, lesson_public_id):
        Bookmark.objects.filter(user=request.user, lesson__public_id=lesson_public_id).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
