from django.contrib import admin

from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("id", "register_number", "name", "course")
    search_fields = ("register_number", "name", "course")
