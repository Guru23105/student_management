from django.urls import path
from django.contrib.auth import views as auth_views

from . import views
from .forms import StaffPasswordResetForm


urlpatterns = [
    path("", views.portal_home, name="portal_home"),
    path("login/", views.login_view, name="login"),
    path("student/signup/", views.student_signup, name="student_signup"),
    path("refresh-captcha/", views.refresh_captcha, name="refresh_captcha"),
    path("logout/", views.logout_view, name="logout"),
    path("staff/dashboard/", views.staff_dashboard, name="staff_dashboard"),
    path("staff/add/", views.student_add, name="student_add"),
    path("staff/edit/<int:student_id>/", views.student_edit, name="student_edit"),
    path("staff/edit-submission/<int:student_id>/", views.student_submission_edit, name="student_submission_edit"),
    path("staff/delete/<int:student_id>/", views.student_delete, name="student_delete"),
    path("staff/upload/", views.upload_excel, name="upload_excel"),
    path("staff/download/", views.download_students, name="download_students"),
    path("staff/download-word/", views.download_word, name="download_word"),
    path("staff/add-marks/", views.add_marks, name="add_marks"),
    path("student/dashboard/", views.student_dashboard, name="student_dashboard"),
    path(
        "password-reset/",
        views.StaffPasswordResetView.as_view(),
        name="password_reset",
    ),
    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="portal/password_reset_done.html",
        ),
        name="password_reset_done",
    ),
    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="portal/password_reset_confirm.html",
            success_url="/reset/complete/",
        ),
        name="password_reset_confirm",
    ),
    path(
        "reset/complete/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="portal/password_reset_complete.html",
        ),
        name="password_reset_complete",
    ),
]
