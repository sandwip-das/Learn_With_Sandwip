from django.urls import reverse
from rest_framework.test import APITestCase

from apps.academic.models import Enrollment
from apps.identity.models import User
from apps.learning.models import Course, CourseTranslation, PublicationStatus


class EnrollmentApiTests(APITestCase):
    def setUp(self):
        self.creator = User.objects.create_user(username="course-creator", password="Valid-password-938!")
        self.student = User.objects.create_user(username="enrollee", password="Valid-password-938!")
        self.course = Course.objects.create(code="FREE-1", slug="free-course", publication_status=PublicationStatus.PUBLISHED, created_by=self.creator)
        CourseTranslation.objects.create(course=self.course, language_code="en", title="Free Course")

    def test_free_course_enrollment_is_idempotent(self):
        self.client.force_authenticate(self.student)
        url = reverse("academic-v1:enroll-course", args=[self.course.public_id])
        first = self.client.post(url)
        second = self.client.post(url)
        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(Enrollment.objects.filter(student=self.student, course=self.course).count(), 1)

    def test_other_users_enrollments_are_not_returned(self):
        Enrollment.objects.create(student=self.student, course=self.course)
        other = User.objects.create_user(username="other-student", password="Valid-password-938!")
        self.client.force_authenticate(other)
        response = self.client.get(reverse("academic-v1:my-enrollments"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["results"], [])
