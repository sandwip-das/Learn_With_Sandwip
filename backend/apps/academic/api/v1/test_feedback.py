from django.urls import reverse
from rest_framework.test import APITestCase
from apps.academic.models import ContentFeedback, Enrollment, EnrollmentStatus
from apps.identity.models import User
from apps.learning.models import Course, CourseSection, Lesson, PublicationStatus

class FeedbackApiTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="feedback-owner", password="Valid-password-938!")
        self.student = User.objects.create_user(username="feedback-student", password="Valid-password-938!")
        self.course = Course.objects.create(code="FB-1", slug="feedback-course", publication_status=PublicationStatus.PUBLISHED, created_by=self.owner)
        section = CourseSection.objects.create(course=self.course, title="Section", display_order=1, publication_status=PublicationStatus.PUBLISHED)
        self.lesson = Lesson.objects.create(section=section, slug="feedback-lesson", display_order=1, publication_status=PublicationStatus.PUBLISHED)

    def test_feedback_requires_enrollment_and_valid_rating(self):
        self.client.force_authenticate(self.student)
        url = reverse("academic-v1:lesson-feedback", args=[self.lesson.public_id])
        self.assertEqual(self.client.post(url, {"rating": 5}, format="json").status_code, 403)
        Enrollment.objects.create(student=self.student, course=self.course, enrollment_status=EnrollmentStatus.ACTIVE)
        self.assertEqual(self.client.post(url, {"rating": 8}, format="json").status_code, 400)
        self.assertEqual(self.client.post(url, {"rating": 4, "feedback": "Useful"}, format="json").status_code, 201)
        self.assertEqual(ContentFeedback.objects.filter(user=self.student, lesson=self.lesson).count(), 1)

    def test_feedback_list_is_owner_scoped(self):
        ContentFeedback.objects.create(user=self.student, lesson=self.lesson, rating=5)
        other = User.objects.create_user(username="feedback-other", password="Valid-password-938!")
        self.client.force_authenticate(other)
        response = self.client.get(reverse("academic-v1:my-feedback"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, [])
