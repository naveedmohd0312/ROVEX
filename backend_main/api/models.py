
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import MinValueValidator
from django.conf import settings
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

    email_verified = models.BooleanField(default=True)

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


# ==========================================
# CLUB ORGANIZER VERIFICATION
# ==========================================

class ClubOrganizerVerification(models.Model):

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("expired", "Expired"),
    ]

    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="club_verifications",
    )

    club_name = models.CharField(max_length=200)
    academic_year = models.CharField(max_length=20)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )

    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_club_verifications",
    )

    review_note = models.TextField(blank=True)

    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organizer", "club_name", "academic_year"],
                name="unique_organizer_club_academic_year",
            )
        ]

    def __str__(self):
        return f"{self.organizer.username} - {self.club_name} - {self.academic_year}"


# ==========================================
# ORGANIZER DOCUMENTS
# ==========================================

class OrganizerDocument(models.Model):

    verification = models.ForeignKey(
        ClubOrganizerVerification,
        on_delete=models.CASCADE,
        related_name="documents",
    )

    document = models.FileField(
        upload_to="organizer_verification_documents/",
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Document - {self.verification.club_name}"


# ==========================================
# EVENT
# ==========================================

class Event(models.Model):

    STATUS_CHOICES = [
        ("upcoming", "Upcoming"),
        ("ongoing", "Ongoing"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    organizer_verification = models.ForeignKey(
        ClubOrganizerVerification,
        on_delete=models.PROTECT,
        related_name="events",
    )

    title = models.CharField(max_length=200)
    description = models.TextField()

    location = models.CharField(max_length=250, blank=True)
    is_online = models.BooleanField(default=False)
    online_url = models.URLField(blank=True)

    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    registration_deadline = models.DateTimeField(null=True, blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="upcoming",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


# ==========================================
# EVENT REGISTRATION
# ==========================================

class EventRegistration(models.Model):

    STATUS_CHOICES = [
        ("registered", "Registered"),
        ("cancelled", "Cancelled"),
    ]

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="registrations",
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="event_registrations",
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="registered",
    )

    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["event", "user"],
                name="unique_event_registration",
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.event.title}"


# ==========================================
# HACKATHON
# ==========================================

class Hackathon(models.Model):

    STATUS_CHOICES = [
        ("upcoming", "Upcoming"),
        ("ongoing", "Ongoing"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    organizer_verification = models.ForeignKey(
        ClubOrganizerVerification,
        on_delete=models.PROTECT,
        related_name="hackathons",
    )

    title = models.CharField(max_length=200)
    description = models.TextField()
    theme = models.CharField(max_length=200, blank=True)

    location = models.CharField(max_length=250, blank=True)
    is_online = models.BooleanField(default=False)
    online_url = models.URLField(blank=True)

    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    registration_deadline = models.DateTimeField(null=True, blank=True)

    min_team_size = models.PositiveSmallIntegerField(default=1)
    max_team_size = models.PositiveSmallIntegerField(default=4)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="upcoming",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


# ==========================================
# HACKATHON TEAM
# ==========================================

class HackathonTeam(models.Model):

    hackathon = models.ForeignKey(
        Hackathon,
        on_delete=models.CASCADE,
        related_name="teams",
    )

    team_name = models.CharField(max_length=150)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="created_hackathon_teams",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.team_name} - {self.hackathon.title}"


# ==========================================
# HACKATHON TEAM MEMBERS
# ==========================================

class HackathonTeamMember(models.Model):

    team = models.ForeignKey(
        HackathonTeam,
        on_delete=models.CASCADE,
        related_name="members",
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="hackathon_memberships",
    )

    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["team", "user"],
                name="unique_hackathon_team_member",
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.team.team_name}"


class HackathonTeamJoinRequest(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
    ]

    team = models.ForeignKey(
        HackathonTeam,
        on_delete=models.CASCADE,
        related_name="join_requests",
    )
    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="hackathon_join_requests",
    )
    message = models.TextField(blank=True)
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default="pending",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["team", "applicant"],
                name="unique_hackathon_team_join_request",
            )
        ]

    def __str__(self):
        return f"{self.applicant.username} → {self.team.team_name} ({self.status})"



# ==========================================
# HACKATHON REGISTRATION
# ==========================================

class HackathonRegistration(models.Model):

    STATUS_CHOICES = [
        ("registered", "Registered"),
        ("cancelled", "Cancelled"),
    ]

    hackathon = models.ForeignKey(
        Hackathon,
        on_delete=models.CASCADE,
        related_name="registrations",
    )

    # Individual registration
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="individual_hackathon_registrations",
    )

    # Team registration
    team = models.ForeignKey(
        HackathonTeam,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="registrations",
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="registered",
    )

    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(user__isnull=False, team__isnull=True)
                    | models.Q(user__isnull=True, team__isnull=False)
                ),
                name="hackathon_registration_individual_or_team",
            ),
            models.UniqueConstraint(
                fields=["hackathon", "user"],
                condition=models.Q(user__isnull=False),
                name="unique_individual_hackathon_registration",
            ),
            models.UniqueConstraint(
                fields=["hackathon", "team"],
                condition=models.Q(team__isnull=False),
                name="unique_team_hackathon_registration",
            ),
        ]

    def __str__(self):
        participant = self.user.username if self.user else self.team.team_name
        return f"{participant} - {self.hackathon.title}"


class Notification(models.Model):

    NOTIFICATION_TYPES = [
        ("project_application", "Project Application"),
        ("application_update", "Application Update"),
        ("team_request", "Team Request"),
        ("team_update", "Team Update"),
        ("event_update", "Event Update"),
        ("hackathon_update", "Hackathon Update"),
    ]

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="triggered_notifications",
    )

    notification_type = models.CharField(
        max_length=30,
        choices=NOTIFICATION_TYPES,
    )

    title = models.CharField(max_length=200)
    message = models.TextField()
    target_url = models.CharField(max_length=500, blank=True)

    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["recipient", "is_read", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.title} - {self.recipient.username}"


