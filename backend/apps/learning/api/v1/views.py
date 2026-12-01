from django.db.models import Prefetch, Q
from django.utils import timezone
from rest_framework import generics, serializers
from rest_framework.exceptions import NotFound
from rest_framework.permissions import IsAuthenticated

from apps.academic.models import Enrollment, EnrollmentStatus, LessonProgress, ProgressStatus
from apps.commerce.models import EntitlementScope, EntitlementStatus, UserEntitlement
from apps.learning.models import (
    Course, CourseSection, CourseTranslation, Lesson, LessonContentBlock,
    LessonTranslation, PublicationStatus,
)
from apps.platform.models import AssetScanStatus, AssetVisibility
from apps.academic.models import BatchStatus
from apps.learning.models import CourseCategory, LearningDomain, Subject, SubjectTopic
from .serializers import CourseSerializer, LessonSerializer


class TaxonomyView(generics.ListAPIView):
    """Public active taxonomy discovery; parent identifiers are public UUIDs."""
    permission_classes = []
    pagination_class = None

    def list(self, request, *args, **kwargs):
        from rest_framework.response import Response
        return Response({
            "domains": list(LearningDomain.objects.filter(is_active=True).values("public_id", "code", "name", "description", "display_order")), 
            "subjects": list(Subject.objects.filter(is_active=True, domain__is_active=True).values("public_id", "domain__public_id", "code", "name", "description", "display_order")),
            "topics": list(SubjectTopic.objects.filter(is_active=True, subject__is_active=True, subject__domain__is_active=True).values("public_id", "subject__public_id", "parent_topic__public_id", "name", "slug", "description", "display_order")),
            "categories": list(CourseCategory.objects.filter(is_active=True).values("public_id", "name", "slug", "description", "display_order")),
        })



def requested_language(request):
    language = request.query_params.get("lang", "en").lower()
    return language if language in {"en", "bn"} else "en"


class CourseListView(generics.ListAPIView):
    serializer_class = CourseSerializer
    permission_classes = []
    search_fields = ["code", "slug", "translations__title", "translations__description"]
    ordering_fields = ["published_at", "created_at", "estimated_duration_minutes"]
    ordering = ["-published_at", "id"]

    def get_queryset(self):
        language = requested_language(self.request)
        translations = CourseTranslation.objects.filter(language_code=language)
        queryset = Course.objects.filter(
            publication_status=PublicationStatus.PUBLISHED,
            archived_at__isnull=True,
        ).prefetch_related(Prefetch("translations", queryset=translations))
        level = self.request.query_params.get("level")
        access_type = self.request.query_params.get("access")
        if level:
            queryset = queryset.filter(course_level=level)
        if access_type:
            queryset = queryset.filter(access_type=access_type)
        return queryset.distinct()


class CourseDetailView(generics.RetrieveAPIView):
    serializer_class = CourseSerializer
    permission_classes = []
    lookup_field = "slug"

    def get_queryset(self):
        language = requested_language(self.request)
        return Course.objects.filter(
            publication_status=PublicationStatus.PUBLISHED,
            archived_at__isnull=True,
        ).prefetch_related(Prefetch(
            "translations", queryset=CourseTranslation.objects.filter(language_code=language)
        ))


class CourseLessonsView(generics.ListAPIView):
    serializer_class = LessonSerializer
    permission_classes = []
    queryset = Lesson.objects.none()
    pagination_class = None

    def get_queryset(self):
        language = requested_language(self.request)
        visible_lessons = Q(access_type="free") | Q(access_type="preview")
        if self.request.user.is_authenticated and not getattr(self.request.user, "can_authenticate", True):
            return Lesson.objects.none()
        if self.request.user.is_authenticated:
            now = timezone.now()
            enrolled_courses = Enrollment.objects.filter(
                student=self.request.user,
                enrollment_status=EnrollmentStatus.ACTIVE,
            ).filter(Q(expires_at__isnull=True) | Q(expires_at__gt=now)).filter(
                Q(batch__isnull=True) | Q(batch__status=BatchStatus.ACTIVE)
            ).values("course_id")
            direct_entitlements = UserEntitlement.objects.filter(
                user=self.request.user,
                entitlement_scope=EntitlementScope.COURSE,
                status=EntitlementStatus.ACTIVE,
                resource_public_id__in=Course.objects.filter(
                    publication_status=PublicationStatus.PUBLISHED,
                    archived_at__isnull=True,
                ).values("public_id"),
                valid_from__lte=now,
            ).filter(Q(valid_until__isnull=True) | Q(valid_until__gt=now)).values_list("resource_public_id", flat=True)
            visible_lessons |= Q(access_type="premium", section__course_id__in=enrolled_courses)
            visible_lessons |= Q(access_type="premium", section__course__public_id__in=direct_entitlements)
        return Lesson.objects.filter(
            section__course__slug=self.kwargs["slug"],
            section__course__publication_status=PublicationStatus.PUBLISHED,
            section__publication_status=PublicationStatus.PUBLISHED,
            publication_status=PublicationStatus.PUBLISHED,
        ).filter(visible_lessons).prefetch_related(Prefetch(
            "translations",
            queryset=LessonTranslation.objects.filter(language_code=language).prefetch_related(
                Prefetch("content_blocks", queryset=LessonContentBlock.objects.filter(
                    is_visible=True,
                ).filter(
                    Q(asset__isnull=True)
                    | Q(asset__scan_status=AssetScanStatus.CLEAN, asset__visibility=AssetVisibility.PUBLIC)
                ).select_related("asset"))
            ),
        ))


class MyEnrollmentsView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CourseSerializer
    pagination_class = None
    queryset = Enrollment.objects.none()

    def get_queryset(self):
        return Enrollment.objects.none() if getattr(self, "swagger_fake_view", False) else Enrollment.objects.filter(
            student=self.request.user,
            enrollment_status__in=[EnrollmentStatus.ACTIVE, EnrollmentStatus.COMPLETED],
        ).select_related("course").prefetch_related("course__translations")

    def list(self, request, *args, **kwargs):
        from rest_framework.response import Response
        enrollments = Enrollment.objects.filter(
            student=request.user,
            enrollment_status__in=[EnrollmentStatus.ACTIVE, EnrollmentStatus.COMPLETED],
        ).select_related("course").prefetch_related("course__translations")
        data = [{
            "public_id": str(enrollment.public_id),
            "status": enrollment.enrollment_status,
            "enrolled_at": enrollment.enrolled_at,
            "course": CourseSerializer(enrollment.course).data,
        } for enrollment in enrollments]
        return Response(data)


class MyProgressView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = LessonSerializer
    pagination_class = None
    queryset = LessonProgress.objects.none()

    def get_queryset(self):
        return LessonProgress.objects.none() if getattr(self, "swagger_fake_view", False) else LessonProgress.objects.filter(
            student=self.request.user
        ).select_related("lesson", "enrollment__course").order_by("-last_accessed_at")

    def list(self, request, *args, **kwargs):
        from rest_framework.response import Response
        progress = LessonProgress.objects.filter(student=request.user).select_related(
            "lesson", "enrollment__course"
        ).order_by("-last_accessed_at")
        return Response([{
            "lesson_public_id": str(item.lesson.public_id),
            "course_public_id": str(item.enrollment.course.public_id),
            "status": item.progress_status,
            "last_accessed_at": item.last_accessed_at,
            "completed_at": item.completed_at,
        } for item in progress])


class ProgressInputSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=[ProgressStatus.IN_PROGRESS, ProgressStatus.COMPLETED])


class LessonProgressView(generics.GenericAPIView):
    serializer_class = ProgressInputSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request, public_id):
        from django.utils import timezone
        from rest_framework import status
        from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
        from rest_framework.response import Response

        try:
            lesson = Lesson.objects.select_related("section__course").get(
                public_id=public_id,
                publication_status=PublicationStatus.PUBLISHED,
            )
        except Lesson.DoesNotExist as exc:
            raise NotFound() from exc

        enrollment = Enrollment.objects.filter(
            student=request.user,
            course=lesson.section.course,
            enrollment_status=EnrollmentStatus.ACTIVE,
        ).filter(Q(expires_at__isnull=True) | Q(expires_at__gt=timezone.now())).filter(
            Q(batch__isnull=True) | Q(batch__status=BatchStatus.ACTIVE)
        ).first()
        if enrollment is None:
            raise PermissionDenied("An active course enrollment is required to track progress.")

        input_serializer = self.get_serializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)
        requested_status = input_serializer.validated_data["status"]
        now = timezone.now()
        progress, created = LessonProgress.objects.get_or_create(
            student=request.user,
            lesson=lesson,
            enrollment=enrollment,
            defaults={
                "progress_status": requested_status,
                "started_at": now,
                "completed_at": now if requested_status == ProgressStatus.COMPLETED else None,
                "last_accessed_at": now,
            },
        )
        if not created:
            progress.progress_status = requested_status
            progress.started_at = progress.started_at or now
            if requested_status == ProgressStatus.COMPLETED:
                progress.completed_at = progress.completed_at or now
            else:
                progress.completed_at = None
            progress.last_accessed_at = now
            progress.save(update_fields=["progress_status", "started_at", "completed_at", "last_accessed_at", "updated_at"])
        return Response({
            "lesson_public_id": str(lesson.public_id),
            "status": progress.progress_status,
            "completed_at": progress.completed_at,
        })
