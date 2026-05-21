from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from portal.models import Student


class Command(BaseCommand):
    help = "Create demo staff/student users and sample student records."

    def handle(self, *args, **options):
        staff_user, _ = User.objects.get_or_create(
            username="staff",
            defaults={
                "is_staff": True,
                "is_superuser": True,
                "email": "staff@example.com",
            },
        )
        staff_user.is_staff = True
        staff_user.is_superuser = True
        staff_user.email = "staff@example.com"
        staff_user.set_password("staff123")
        staff_user.save()

        student_user, _ = User.objects.get_or_create(
            username="student",
            defaults={"email": "student@example.com"},
        )
        student_user.is_staff = False
        student_user.is_superuser = False
        student_user.email = "student@example.com"
        student_user.set_password("student123")
        student_user.save()

        if not Student.objects.exists():
            Student.objects.bulk_create(
                [
                    Student(user=student_user, register_number="100001", name="SIVAGURU S", course="PYTHON"),
                    Student(register_number="100002", name="DHINESH", course="JAVA"),
                    Student(register_number="100003", name="PRIYA", course="DJANGO"),
                ]
            )

        self.stdout.write(self.style.SUCCESS("Demo users created."))
        self.stdout.write("Staff login: staff / staff123 / staff@example.com")
        self.stdout.write("Student login: student / student123 / student@example.com")
