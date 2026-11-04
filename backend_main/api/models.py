
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import MinValueValidator
from django.conf import settings


# ==========================================
# USER MODEL
# ==========================================

class User(AbstractUser):
    ACCOUNT_TYPES = [
        ("student", "Student"),
        ("professional", "Professional"),
    ]

    account_type = models.CharField(
        max_length=20,
        choices=ACCOUNT_TYPES,
        default="student",
    )

    def __str__(self):
        return self.username


# ==========================================
# STUDENT PROFILE
# ==========================================

class StudentProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="student_profile",
    )

    college_name = models.CharField(max_length=200, blank=True)
    degree = models.CharField(max_length=100, blank=True)
    department = models.CharField(max_length=100, blank=True)

    graduation_year = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    student_bio = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - Student Profile"


# ==========================================
# PROFESSIONAL PROFILE
# ==========================================

class ProfessionalProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="professional_profile",
    )

    job_title = models.CharField(max_length=150, blank=True)
    company = models.CharField(max_length=150, blank=True)

    years_of_experience = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    professional_bio = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - Professional Profile"


# ==========================================
# PROJECT
# ==========================================

class Project(models.Model):

    STATUS_CHOICES = [
        ("recruiting", "Recruiting"),
        ("in_progress", "In Progress"),
        ("completed", "Completed"),
        ("paused", "Paused"),
    ]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="created_projects",
    )

    project_name = models.CharField(max_length=200)
    short_description = models.CharField(max_length=300)
    project_bio = models.TextField()
    problem_statement = models.TextField(blank=True)

    tech_stack = models.JSONField(default=list, blank=True)

    members_needed = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
    )

    beginner_friendly = models.BooleanField(default=False)
    learning_opportunities = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="recruiting",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.project_name


# ==========================================
# PROJECT APPLICATION
# ==========================================

class ProjectApplication(models.Model):

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
    ]

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="applications",
    )

    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="project_applications",
    )

    project_role = models.ForeignKey(
        "ProjectRole",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="applications",
    )

    role = models.CharField(max_length=100)
    message = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["project", "applicant"],
                name="unique_project_application",
            )
        ]

        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.applicant.username} - {self.project.project_name}"


# ==========================================
# TEAM
# ==========================================

class Team(models.Model):

    project = models.OneToOneField(
        Project,
        on_delete=models.CASCADE,
        related_name="team",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Team - {self.project.project_name}"


# ==========================================
# TEAM MEMBERSHIP
# ==========================================

class TeamMembership(models.Model):

    team = models.ForeignKey(
        Team,
        on_delete=models.CASCADE,
        related_name="members",
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="team_memberships",
    )

    project_role = models.ForeignKey(
        "ProjectRole",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="memberships",
    )

    role = models.CharField(max_length=100, blank=True)

    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["team", "user"],
                name="unique_team_membership",
            )
        ]

        ordering = ["joined_at"]

    def __str__(self):
        return f"{self.user.username} - {self.team.project.project_name}"


# ==========================================
# SKILL CATALOGUE
# ==========================================

class Skill(models.Model):

    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=100, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


# ==========================================
# USER SKILLS
# ==========================================

class UserSkill(models.Model):

    PROFICIENCY_LEVELS = [
        ("beginner", "Beginner"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="user_skills",
    )

    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name="users",
    )

    proficiency = models.CharField(
        max_length=20,
        choices=PROFICIENCY_LEVELS,
        default="beginner",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "skill"],
                name="unique_user_skill",
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.skill.name}"


# ==========================================
# PROJECT ROLES
# ==========================================

class ProjectRole(models.Model):

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="roles",
    )

    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    position_count = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1)],
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} - {self.project.project_name}"


# ==========================================
# PROJECT ROLE SKILLS
# ==========================================

class ProjectRoleSkill(models.Model):

    PROFICIENCY_LEVELS = [
        ("beginner", "Beginner"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced"),
    ]

    project_role = models.ForeignKey(
        ProjectRole,
        on_delete=models.CASCADE,
        related_name="required_skills",
    )

    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name="project_roles",
    )

    required_level = models.CharField(
        max_length=20,
        choices=PROFICIENCY_LEVELS,
        default="beginner",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["project_role", "skill"],
                name="unique_project_role_skill",
            )
        ]

    def __str__(self):
        return f"{self.project_role.title} - {self.skill.name}"
