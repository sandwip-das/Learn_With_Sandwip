from rest_framework import generics, serializers
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import NotFound, PermissionDenied
from apps.academic.models import ContentFeedback, Enrollment, EnrollmentStatus
from apps.learning.models import Lesson, PublicationStatus

class FeedbackInputSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContentFeedback
        fields = ("rating", "feedback")

    def validate_rating(self, value):
        if not 1 <= value <= 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value

class MyFeedbackView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = FeedbackInputSerializer
    pagination_class = None
    def get_queryset(self):
        return ContentFeedback.objects.filter(user=self.request.user).select_related("lesson").order_by("-created_at")

class LessonFeedbackView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = FeedbackInputSerializer
    def post(self, request, lesson_public_id):
        try:
            lesson = Lesson.objects.get(public_id=lesson_public_id, publication_status=PublicationStatus.PUBLISHED,
                                       section__publication_status=PublicationStatus.PUBLISHED,
                                       section__course__publication_status=PublicationStatus.PUBLISHED)
        except Lesson.DoesNotExist as exc:
            raise NotFound() from exc
        if not Enrollment.objects.filter(student=request.user, course=lesson.section.course,
                                         enrollment_status=EnrollmentStatus.ACTIVE).exists():
            raise PermissionDenied("Active course enrollment required.")
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        entry, created = ContentFeedback.objects.update_or_create(user=request.user, lesson=lesson,
            defaults=serializer.validated_data)
        return Response(serializer.data, status=201 if created else 200)
