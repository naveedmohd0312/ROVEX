from .models import Project
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User, StudentProfile, ProfessionalProfile
@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        "project_name",
        "owner",
        "status",
        "members_needed",
        "beginner_friendly",
        "created_at",
    )

    list_filter = ("status", "beginner_friendly")

    search_fields = (
        "project_name",
        "owner__username",
        "short_description",
    )

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "account_type", "is_active")
    list_filter = ("account_type", "is_active")

    fieldsets = UserAdmin.fieldsets + (
        ("Rovex Information", {"fields": ("account_type",)}),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Rovex Information", {"fields": ("account_type",)}),
    )


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "college_name", "degree", "graduation_year")
    search_fields = ("user__username", "college_name", "degree")


@admin.register(ProfessionalProfile)
class ProfessionalProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "job_title", "company", "years_of_experience")
    search_fields = ("user__username", "job_title", "company")
