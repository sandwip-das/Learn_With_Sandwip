from rest_framework import serializers

from apps.academic.models import Bookmark, Enrollment, LessonProgress


class EnrollmentSerializer(serializers.ModelSerializer):
    course_public_id = serializers.UUIDField(source="course.public_id", read_only=True)
    course_slug = serializers.CharField(source="course.slug", read_only=True)

    class Meta:
        model = Enrollment
        fields = ("public_id", "course_public_id", "course_slug", "enrollment_status", "enrolled_at", "started_at", "completed_at")
        read_only_fields = fields


class ProgressSerializer(serializers.ModelSerializer):
    lesson_public_id = serializers.UUIDField(source="lesson.public_id", read_only=True)
    course_public_id = serializers.UUIDField(source="enrollment.course.public_id", read_only=True)

    class Meta:
        model = LessonProgress
        fields = ("lesson_public_id", "course_public_id", "progress_status", "started_at", "completed_at", "last_accessed_at")
        read_only_fields = fields


class BookmarkSerializer(serializers.ModelSerializer):
    lesson_public_id = serializers.UUIDField(source="lesson.public_id", read_only=True)

    class Meta:
        model = Bookmark
        fields = ("lesson_public_id", "created_at")
        read_only_fields = fields
