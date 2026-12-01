from django.db.models import Prefetch, Q
from rest_framework import generics, serializers
from rest_framework.pagination import PageNumberPagination

from apps.identity.permissions import HasPermissionCode
from apps.learning.models import Course, CourseSection, Lesson, PublicationStatus

from apps.platform.models import (
    AssetScanStatus, AssetVisibility, NavigationItem, PageSection,
    PageStatus, SiteConfiguration, SiteNavigationMenu, SitePage,
)


class StaffCoursePagination(PageNumberPagination):
    page_size = 25
    page_size_query_param = "page_size"
    max_page_size = 100


class StaffCourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ("public_id", "code", "slug", "course_level", "access_type", "publication_status", "estimated_duration_minutes")
        read_only_fields = ("public_id", "publication_status")

    def validate_estimated_duration_minutes(self, value):
        if value is not None and value < 0:
            raise serializers.ValidationError("Duration must be non-negative.")
        return value


class StaffCourseView(generics.ListCreateAPIView):
    permission_classes = [HasPermissionCode]
    required_permission = "course.manage"
    serializer_class = StaffCourseSerializer
    pagination_class = StaffCoursePagination

    def get_queryset(self):
        return Course.objects.filter(Q(created_by=self.request.user) | Q(primary_instructor=self.request.user)).order_by("id")

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user, publication_status=PublicationStatus.DRAFT)


class StaffCourseDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [HasPermissionCode]
    required_permission = "course.manage"
    serializer_class = StaffCourseSerializer
    lookup_field = "public_id"

    def get_queryset(self):
        return Course.objects.filter(Q(created_by=self.request.user) | Q(primary_instructor=self.request.user))


class PublicCMSView(generics.GenericAPIView):
    permission_classes = []

    def get(self, request):
        from rest_framework.response import Response
        language = request.query_params.get("lang", "en")
        if language not in {"en", "bn"}:
            language = "en"
        config = SiteConfiguration.objects.filter(is_active=True).first()
        pages = SitePage.objects.filter(page_status=PageStatus.PUBLISHED).prefetch_related(
            "translations", Prefetch("sections", queryset=PageSection.objects.filter(is_active=True).filter(
                asset__isnull=True
            ) | PageSection.objects.filter(is_active=True, asset__scan_status=AssetScanStatus.CLEAN,
                asset__visibility=AssetVisibility.PUBLIC, asset__deleted_at__isnull=True).distinct().prefetch_related("translations"))
        )
        data = []
        for page in pages:
            translation = page.translations.filter(language_code=language).first()
            if not translation:
                continue
            data.append({"page_code": page.page_code, "title": translation.title, "slug": translation.slug,
                         "meta_title": translation.meta_title, "meta_description": translation.meta_description,
                         "sections": [{"type": section.section_type, "display_order": section.display_order,
                             "translations": list(section.translations.filter(language_code=language).values(
                                 "heading", "body", "call_to_action_label", "call_to_action_url"))}
                             for section in page.sections.all()]})
        return Response({"site": None if not config else {"name": config.site_name_bn if language == "bn" else config.site_name_en,
            "tagline": config.tagline_bn if language == "bn" else config.tagline_en,
            "support_email": config.support_email, "default_language": config.default_language}, "pages": data})


class PublicNavigationView(generics.GenericAPIView):
    permission_classes = []

    def get(self, request):
        from rest_framework.response import Response
        audience = "authenticated" if request.user.is_authenticated else "guest"
        menus = SiteNavigationMenu.objects.filter(is_active=True, audience__in=["guest", "authenticated"])
        items = NavigationItem.objects.filter(menu__in=menus, is_active=True, parent_item__isnull=True).select_related("menu", "permission").prefetch_related("translations")
        result = []
        for item in items:
            if item.permission_id:
                continue
            result.append({"menu": item.menu.code, "label": item.translations.filter(language_code=request.query_params.get("lang", "en")).values_list("label", flat=True).first() or item.label,
                           "route_path": item.route_path, "external_url": item.external_url})
        return Response(result)
