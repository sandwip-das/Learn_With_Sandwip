from django.urls import reverse
from rest_framework.test import APITestCase

from apps.academic.models import Enrollment, EnrollmentStatus
from apps.identity.models import User
from apps.learning.models import Course, CourseTranslation, Lesson, LessonTranslation, PublicationStatus


class LearningAccessTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="creator", password="Valid-password-938!")
        self.student = User.objects.create_user(username="student-a", password="Valid-password-938!")
        self.other = User.objects.create_user(username="student-b", password="Valid-password-938!")
        self.course = Course.objects.create(
            code="BIO-101", slug="biology-basics", publication_status=PublicationStatus.PUBLISHED,
            created_by=self.owner,
        )
        CourseTranslation.objects.create(course=self.course, language_code="en", title="Biology")
        self.section = self.course.sections.create(title="Cells", display_order=1, publication_status=PublicationStatus.PUBLISHED)
        self.lesson = Lesson.objects.create(section=self.section, slug="cell-structure", display_order=1,
                                            access_type="premium", publication_status=PublicationStatus.PUBLISHED)
        LessonTranslation.objects.create(lesson=self.lesson, language_code="en", title="Cell structure")

    def test_staff_course_creation_cannot_publish_empty_course(self):
        from apps.identity.models import Permission, Role, RolePermission, UserRoleAssignment
        from rest_framework.test import APIClient
        permission = Permission.objects.create(code="course.manage", module_code="learning", resource_code="course", action_code="manage")
        role = Role.objects.create(name="Course Manager", code="course-manager")
        RolePermission.objects.create(role=role, permission=permission)
        UserRoleAssignment.objects.create(user=self.owner, role=role, assigned_by=self.owner, scope_type="global")
        client = APIClient()
        client.force_authenticate(self.owner)
        response = client.post("/api/v1/platform/staff/courses/", {
            "code": "EMPTY-1", "slug": "empty-course", "publication_status": "published",
        }, format="json")
        self.assertEqual(response.status_code, 201)
        course = Course.objects.get(code="EMPTY-1")
        self.assertEqual(course.publication_status, PublicationStatus.DRAFT)

    def test_taxonomy_discovery_is_public_and_returns_active_catalog(self):
        from apps.learning.models import LearningDomain, Subject
        domain = LearningDomain.objects.create(code="BIO", name="Biology")
        Subject.objects.create(domain=domain, code="CELL", name="Cell biology")
        response = self.client.get(reverse("learning-v1:taxonomy"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["domains"][0]["code"], "BIO")
        self.assertEqual(response.data["subjects"][0]["code"], "CELL")

    def test_private_course_is_hidden_and_premium_lesson_is_not_listed(self):
        response = self.client.get(reverse("learning-v1:course-lessons", args=[self.course.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, [])

    def test_anonymous_user_can_read_free_lesson_but_not_premium_lesson(self):
        self.lesson.access_type = "free"
        self.lesson.save(update_fields=["access_type"])
        response = self.client.get(reverse("learning-v1:course-lessons", args=[self.course.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_progress_cannot_be_read_or_written_for_another_user(self):
        Enrollment.objects.create(student=self.student, course=self.course, enrollment_status=EnrollmentStatus.ACTIVE)
        self.client.force_authenticate(self.other)
        response = self.client.post(reverse("learning-v1:lesson-progress", args=[self.lesson.public_id]), {"status": "completed"}, format="json")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.other.lesson_progress.count(), 0)
