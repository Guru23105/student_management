from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator


register_number_validator = RegexValidator(
    regex=r"^\d{6}$",
    message="Register number must be exactly 6 digits.",
)


class Student(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="student_profile",
    )
    register_number = models.CharField(
        max_length=6,
        unique=True,
        validators=[register_number_validator],
    )
    name = models.CharField(max_length=100)
    course = models.CharField(max_length=100)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.register_number} - {self.name}"


class StudentSubmission(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    student = models.ForeignKey(
        Student,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="submissions",
    )
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    register_number = models.CharField(max_length=6, validators=[register_number_validator])
    street_address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    zip_code = models.CharField(max_length=20)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    requested_course = models.CharField(max_length=100)
    level = models.CharField(max_length=100)
    language = models.CharField(max_length=100)
    start_date = models.DateField()
    comments = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class StudentMarks(models.Model):
    student = models.OneToOneField(
        Student,
        on_delete=models.CASCADE,
        related_name="marks",
    )
    english = models.PositiveIntegerField(default=0)
    tamil = models.PositiveIntegerField(default=0)
    maths = models.PositiveIntegerField(default=0)
    science = models.PositiveIntegerField(default=0)
    social = models.PositiveIntegerField(default=0)
    total = models.PositiveIntegerField(editable=False, default=0)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, editable=False, default=0)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["student"]

    def save(self, *args, **kwargs):
        self.total = (
            self.english
            + self.tamil
            + self.maths
            + self.science
            + self.social
        )
        self.percentage = round(self.total / 5, 2)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Marks for {self.student}"
