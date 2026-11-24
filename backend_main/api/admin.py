from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    User,
    StudentProfile,
    ProfessionalProfile,
    Project,
    ClubOrganizerVerification,
    OrganizerDocument,
    Skill,
    Event,
    Hackathon,
    HackathonRegistration,
)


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


@admin.register(ClubOrganizerVerification)
class ClubOrganizerVerificationAdmin(admin.ModelAdmin):
    list_display = (
        "club_name",
        "organizer",
        "academic_year",
        "status",
        "reviewed_by",
        "submitted_at",
        "reviewed_at",
    )
    list_filter = ("status", "academic_year")
    search_fields = (
        "club_name",
        "organizer__username",
        "organizer__email",
        "academic_year",
    )


@admin.register(OrganizerDocument)
class OrganizerDocumentAdmin(admin.ModelAdmin):
    list_display = ("id", "verification", "document", "uploaded_at")
    list_filter = ("uploaded_at",)
    search_fields = (
        "verification__club_name",
        "verification__organizer__username",
    )


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "created_at")
    list_filter = ("category",)
    search_fields = ("name", "category")


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "organizer_verification",
        "status",
        "start_date",
        "end_date",
        "is_online",
        "created_at",
    )
    list_filter = ("status", "is_online", "start_date")
    search_fields = (
        "title",
        "organizer_verification__club_name",
        "location",
    )


@admin.register(Hackathon)
class HackathonAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "organizer_verification",
        "status",
        "start_date",
        "end_date",
        "min_team_size",
        "max_team_size",
        "created_at",
    )
    list_filter = ("status", "is_online", "start_date")
    search_fields = (
        "title",
        "theme",
        "organizer_verification__club_name",
    )


@admin.register(HackathonRegistration)
class HackathonRegistrationAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "hackathon",
        "user",
        "team",
        "status",
        "registered_at",
    )
    list_filter = ("status", "registered_at")
    search_fields = (
        "hackathon__title",
        "user__username",
        "team__team_name",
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
