from rest_framework import serializers

from apps.learning.models import Course, CourseTranslation, Lesson, LessonContentBlock, LessonTranslation


class CourseTranslationSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseTranslation
        fields = ("language_code", "title", "short_description", "description", "learning_outcomes")


class CourseSerializer(serializers.ModelSerializer):
    translations = CourseTranslationSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = (
            "public_id", "code", "slug", "course_level", "access_type",
            "publication_status", "estimated_duration_minutes", "is_featured", "translations",
        )


class LessonContentBlockSerializer(serializers.ModelSerializer):
    asset_public_id = serializers.UUIDField(source="asset.public_id", read_only=True, allow_null=True)

    class Meta:
        model = LessonContentBlock
        fields = ("block_type", "display_order", "text_content", "asset_public_id", "caption", "alt_text")


class LessonTranslationSerializer(serializers.ModelSerializer):
    content_blocks = LessonContentBlockSerializer(many=True, read_only=True)

    class Meta:
        model = LessonTranslation
        fields = ("language_code", "title", "summary", "content_blocks")


class LessonSerializer(serializers.ModelSerializer):
    translations = LessonTranslationSerializer(many=True, read_only=True)

    class Meta:
        model = Lesson
        fields = (
            "public_id", "slug", "display_order", "access_type", "publication_status",
            "estimated_duration_minutes", "translations",
        )
