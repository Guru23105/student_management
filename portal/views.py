from functools import wraps

from django.contrib import messages
from django.contrib.auth import login, logout, views as auth_views
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils.html import escape
from captcha.helpers import captcha_image_url
from captcha.models import CaptchaStore

from .forms import (
    LoginForm,
    StaffPasswordResetForm,
    StudentForm,
    StaffStudentCreateForm,
    StudentSignupForm,
    StudentSubmissionForm,
    AddMarksForm,
)
from .models import Student, StudentSubmission, StudentMarks

import csv
import openpyxl


def portal_home(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect("staff_dashboard")

        return redirect("student_dashboard")

    return redirect("login")


def staff_required(view_func):
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            messages.error(request, "Staff login is required for CRUD operations.")
            return redirect("student_dashboard")

        return view_func(request, *args, **kwargs)

    return wrapper


def student_required(view_func):
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.is_staff:
            return redirect("staff_dashboard")

        return view_func(request, *args, **kwargs)

    return wrapper


class StaffPasswordResetView(auth_views.PasswordResetView):
    form_class = StaffPasswordResetForm
    template_name = "portal/password_reset_form.html"
    email_template_name = "portal/password_reset_email.html"
    success_url = reverse_lazy("password_reset")

    def form_valid(self, form):
        messages.success(self.request, "Reset link sent successfully to the staff email.")
        return super().form_valid(form)


def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect("staff_dashboard")

        return redirect("student_dashboard")

    form = LoginForm(request, data=request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)

        if user.is_staff:
            return redirect("staff_dashboard")

        return redirect("student_dashboard")

    return render(request, "portal/login.html", {"form": form})


def student_signup(request):
    if request.user.is_authenticated and not request.user.is_staff:
        return redirect("student_dashboard")

    form = StudentSignupForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Student account created successfully.")
        return redirect("student_dashboard")

    return render(request, "portal/student_signup.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("login")


def refresh_captcha(request):
    new_key = CaptchaStore.generate_key()
    image_url = captcha_image_url(new_key)

    return JsonResponse({
        "key": new_key,
        "image_url": image_url,
    })


@staff_required
def staff_dashboard(request):
    if request.method == "POST":
        register_numbers = request.POST.getlist("register_number[]")
        names = request.POST.getlist("name[]")
        courses = request.POST.getlist("course[]")
        passwords = request.POST.getlist("password[]")
        confirm_passwords = request.POST.getlist("confirm_password[]")

        for register_number, name, course, password, confirm_password in zip(
            register_numbers, names, courses, passwords, confirm_passwords
        ):
            if register_number and name and course:
                if not password or not confirm_password:
                    messages.error(request, f"Password is required for student {register_number}.")
                    continue

                if password != confirm_password:
                    messages.error(request, f"Passwords do not match for student {register_number}.")
                    continue

                if Student.objects.filter(register_number=register_number).exists() or User.objects.filter(username=register_number).exists():
                    messages.error(request, f"Register number {register_number} is already in use.")
                    continue

                try:
                    user = User.objects.create_user(
                        username=register_number,
                        password=password,
                        first_name=name,
                        is_staff=False,
                    )
                    student = Student(
                        user=user,
                        register_number=register_number,
                        name=name,
                        course=course,
                    )
                    student.full_clean()
                    student.save()
                except ValidationError:
                    messages.error(request, f"Register number {register_number} is invalid.")
                except Exception as exc:
                    messages.error(request, f"Could not create student {register_number}: {exc}")

        return redirect("staff_dashboard")

    students = Student.objects.all()
    rows = []

    for student in students:
        submission = StudentSubmission.objects.filter(student=student).first()
        marks = getattr(student, "marks", None)
        rows.append({
            "student": student,
            "submission": submission,
            "marks": marks,
        })

    return render(request, "portal/staff_dashboard.html", {"rows": rows})


@staff_required
def student_add(request):
    form = StaffStudentCreateForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Student added successfully.")
        return redirect("staff_dashboard")

    return render(request, "portal/student_form.html", {"form": form, "title": "Add Student"})


@staff_required
def student_edit(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    form = StudentForm(request.POST or None, instance=student)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Student updated successfully.")
        return redirect("staff_dashboard")

    return render(request, "portal/student_form.html", {"form": form, "title": "Edit Student"})


@staff_required
def student_submission_edit(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    submission = StudentSubmission.objects.filter(student=student).first()

    if request.method == "POST":
        form = StudentSubmissionForm(request.POST, instance=submission)
        if form.is_valid():
            submission = form.save(commit=False)
            submission.student = student
            if student.user:
                submission.user = student.user
            elif submission.user_id is None:
                submission.user = submission.user
            submission.register_number = student.register_number
            submission.save()
            messages.success(request, "Student submitted details saved successfully.")
            return redirect("staff_dashboard")
    else:
        if submission:
            form = StudentSubmissionForm(instance=submission)
        else:
            initial = {
                "register_number": student.register_number,
                "first_name": student.name,
                "email": student.user.email if student.user else "",
                "requested_course": student.course,
            }
            form = StudentSubmissionForm(initial=initial)

    return render(request, "portal/student_submission_form.html", {"form": form, "title": f"Edit Submitted Details for {student.name}"})


@staff_required
def student_delete(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    student.delete()
    messages.success(request, "Student deleted successfully.")
    return redirect("staff_dashboard")


@staff_required
def upload_excel(request):
    if request.method == "POST":
        uploaded_file = request.FILES["file"]
        filename = uploaded_file.name.lower()
        errors = []
        created = 0

        if filename.endswith(".csv"):
            decoded_file = uploaded_file.read().decode("utf-8").splitlines()
            reader = csv.reader(decoded_file)
            next(reader, None)
            row_number = 1

            for row in reader:
                row_number += 1

                if len(row) >= 3:
                    register_number = str(row[0]).strip()
                    name = str(row[1]).strip()
                    course = str(row[2]).strip()

                    try:
                        student = Student(
                            register_number=register_number,
                            name=name,
                            course=course,
                        )
                        student.full_clean()
                        student.save()
                        created += 1
                    except Exception as exc:
                        errors.append(f"Row {row_number}: {exc}")

        elif filename.endswith(".xlsx"):
            workbook = openpyxl.load_workbook(uploaded_file)
            sheet = workbook.active

            for row_number, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
                register_number, name, course = row

                if register_number and name and course:
                    try:
                        student = Student(
                            register_number=str(register_number).strip(),
                            name=str(name).strip(),
                            course=str(course).strip(),
                        )
                        student.full_clean()
                        student.save()
                        created += 1
                    except Exception as exc:
                        errors.append(f"Row {row_number}: {exc}")

        if errors:
            messages.warning(request, f"Imported {created} students, skipped {len(errors)} invalid rows.")
        else:
            messages.success(request, f"Imported {created} students successfully.")

        return redirect("staff_dashboard")

    return render(request, "portal/upload.html")


@staff_required
def download_students(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="students.csv"'

    writer = csv.writer(response)
    writer.writerow(["Register Number", "Name", "Course"])

    for student in Student.objects.all():
        writer.writerow([student.register_number, student.name, student.course])

    return response


@staff_required
def download_word(request):
    student_id = request.GET.get("student_id")
    if student_id:
        students = Student.objects.filter(id=student_id)
        filename = f"student_{student_id}.doc"
    else:
        students = Student.objects.all()
        filename = "students.doc"

    html = [
        '<html>',
        '<head>',
        '<meta charset="utf-8">',
        '<style>',
        'body { font-family: Arial, sans-serif; margin: 24px; }',
        'h1 { font-size: 26px; margin-bottom: 8px; }',
        'h2 { font-size: 20px; margin: 4px 0; }',
        'h3 { font-size: 16px; margin: 18px 0 8px; }',
        'p { margin: 4px 0; font-size: 14px; }',
        '.section-title { font-size: 16px; font-weight: bold; margin: 18px 0 8px; }',
        'table { width: 100%; border-collapse: collapse; margin-top: 8px; }',
        'td { padding: 6px 8px; vertical-align: top; font-size: 14px; }',
        'td.label { width: 180px; font-weight: bold; }',
        '.student-header { border-bottom: 2px solid #333; padding-bottom: 8px; margin-bottom: 14px; }',
        '.student-block { page-break-inside: avoid; }',
        '.page-break { page-break-after: always; mso-page-break-after: always; }',
        '</style>',
        '</head>',
        '<body>',
    ]

    for index, student in enumerate(students):
        html.append('<div class="student-block">')
        html.append('<div class="student-header">')
        html.append(f"<h1>Student Record</h1>")
        html.append(f"<h2>{escape(student.name)} — {escape(student.register_number)}</h2>")
        html.append(f"<p><strong>Course:</strong> {escape(student.course)}</p>")
        html.append('</div>')

        html.append('<div class="section-title">Student Details</div>')
        html.append('<table>')
        html.append(f"<tr><td class='label'>Register Number</td><td>{escape(student.register_number)}</td></tr>")
        html.append(f"<tr><td class='label'>Name</td><td>{escape(student.name)}</td></tr>")
        html.append(f"<tr><td class='label'>Course</td><td>{escape(student.course)}</td></tr>")
        html.append('</table>')

        html.append('<div class="section-title">Submitted Details</div>')
        submission = StudentSubmission.objects.filter(student=student).first()
        if submission:
            html.append('<table>')
            html.append(f"<tr><td class='label'>First Name</td><td>{escape(submission.first_name)}</td></tr>")
            html.append(f"<tr><td class='label'>Middle Name</td><td>{escape(submission.middle_name) or 'N/A'}</td></tr>")
            html.append(f"<tr><td class='label'>Last Name</td><td>{escape(submission.last_name)}</td></tr>")
            html.append(f"<tr><td class='label'>Date of Birth</td><td>{escape(str(submission.date_of_birth))}</td></tr>")
            html.append(f"<tr><td class='label'>Register Number</td><td>{escape(submission.register_number)}</td></tr>")
            html.append(f"<tr><td class='label'>Address</td><td>{escape(submission.street_address)}, {escape(submission.city)}, {escape(submission.state)}, {escape(submission.country)} - {escape(submission.zip_code)}</td></tr>")
            html.append(f"<tr><td class='label'>Email</td><td>{escape(submission.email)}</td></tr>")
            html.append(f"<tr><td class='label'>Phone</td><td>{escape(submission.phone)}</td></tr>")
            html.append(f"<tr><td class='label'>Requested Course</td><td>{escape(submission.requested_course)}</td></tr>")
            html.append(f"<tr><td class='label'>Level</td><td>{escape(submission.level)}</td></tr>")
            html.append(f"<tr><td class='label'>Language</td><td>{escape(submission.language)}</td></tr>")
            html.append(f"<tr><td class='label'>Start Date</td><td>{escape(str(submission.start_date))}</td></tr>")
            html.append(f"<tr><td class='label'>Comments</td><td>{escape(submission.comments) or 'None'}</td></tr>")
            html.append('</table>')
        else:
            html.append('<p><em>No submission details available.</em></p>')

        html.append('</div>')

        if index < len(students) - 1:
            html.append('<p class="page-break"></p>')

    html.append('</body></html>')

    response = HttpResponse("".join(html), content_type="application/msword")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response


@staff_required
def add_marks(request):
    if request.method != "POST":
        return redirect("staff_dashboard")

    student_id = request.POST.get("student_id")
    student = get_object_or_404(Student, id=student_id)
    marks_instance = getattr(student, "marks", None)
    form = AddMarksForm(request.POST, instance=marks_instance)

    if form.is_valid():
        marks = form.save(commit=False)
        marks.student = student
        marks.save()
        messages.success(request, "Student marks saved successfully.")
    else:
        messages.error(request, "Please enter valid marks for all subjects.")

    return redirect("staff_dashboard")


@student_required
def student_dashboard(request):
    submission = StudentSubmission.objects.filter(user=request.user).first()
    profile_student = getattr(request.user, "student_profile", None)

    if not profile_student and submission and submission.student:
        profile_student = submission.student

    marks = getattr(profile_student, "marks", None) if profile_student else None

    if request.method == "POST":
        form = StudentSubmissionForm(request.POST, instance=submission)

        if form.is_valid():
            submission = form.save(commit=False)
            submission.user = request.user
            submission.student = profile_student
            submission.register_number = (
                profile_student.register_number if profile_student else submission.register_number
            )
            submission.save()
            messages.success(request, "Successfully submitted.")
            return redirect("student_dashboard")
    else:
        initial = {"email": request.user.email}

        if profile_student:
            name_parts = profile_student.name.split()
            initial.update({
                "first_name": name_parts[0],
                "last_name": " ".join(name_parts[1:]) or name_parts[0],
                "register_number": profile_student.register_number,
                "requested_course": profile_student.course,
            })

        form = StudentSubmissionForm(instance=submission, initial=initial)

    return render(request, "portal/student_dashboard.html", {
        "profile_student": profile_student,
        "submission": submission,
        "form": form,
        "marks": marks,
    })
