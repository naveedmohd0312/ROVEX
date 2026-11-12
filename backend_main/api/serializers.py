
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers


from .models import (
    StudentProfile,
    ProfessionalProfile,
    Team,
    TeamMembership,
    Skill,
    UserSkill,
    ProjectRole,
    ProjectRoleSkill,
    ClubOrganizerVerification,
    OrganizerDocument,
    Event,
    EventRegistration,
    Hackathon,
    HackathonTeam,
    HackathonTeamMember,
    HackathonRegistration,
    HackathonTeamJoinRequest,
    Notification,
)      

User = get_user_model()


class RegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        validators=[validate_password],
    )
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password",
            "password_confirm",
            "account_type",
        ]

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError(
                "This username is already taken."
            )
        return value

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "An account with this email already exists."
            )
        return value

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({
                "password_confirm": "Passwords do not match."
            })
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")

        user = User.objects.create_user(
            password=password,
            email_verified=False,
            **validated_data,
        )

        if user.account_type == "student":
            StudentProfile.objects.create(user=user)
        else:
            ProfessionalProfile.objects.create(user=user)

        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(
            username=attrs["username"],
            password=attrs["password"],
        )

        if not user:
            raise serializers.ValidationError(
                "Invalid username or password."
            )

        if not user.is_active:
            raise serializers.ValidationError(
                "This account is inactive."
            )
        
        if not user.email_verified:
            raise serializers.ValidationError(
                "Please verify your email address before logging in."
            )

        attrs["user"] = user
        return attrs
class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(
        write_only=True,
        validators=[validate_password],
    )
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({
                "confirm_password": "Passwords do not match."
            })

        return attrs


class StudentProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProfile
        exclude = ("id", "user", "created_at", "updated_at")


class ProfessionalProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProfessionalProfile
        exclude = ("id", "user", "created_at", "updated_at")

class TeamMembershipSerializer(serializers.ModelSerializer):
    username = serializers.CharField(
        source="user.username",
        read_only=True,
    )
    account_type = serializers.CharField(
        source="user.account_type",
        read_only=True,
    )

    class Meta:
        model = TeamMembership
        fields = [
            "id",
            "user",
            "username",
            "account_type",
            "role",
            "joined_at",
        ]
        read_only_fields = [
            "id",
            "user",
            "username",
            "account_type",
            "joined_at",
        ]


class TeamSerializer(serializers.ModelSerializer):
    project_name = serializers.CharField(
        source="project.project_name",
        read_only=True,
    )
    members = TeamMembershipSerializer(
        many=True,
        read_only=True,
    )

    class Meta:
        model = Team
        fields = [
            "id",
            "project",
            "project_name",
            "members",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "project",
            "project_name",
            "members",
            "created_at",
            "updated_at",
        ]
class SkillSerializer(serializers.ModelSerializer):

    class Meta:
        model = Skill
        fields = [
            "id",
            "name",
            "category",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

class UserSkillSerializer(serializers.ModelSerializer):
    skill_name = serializers.CharField(source="skill.name", read_only=True)
    skill_category = serializers.CharField(source="skill.category", read_only=True)

    def validate_skill(self, value):
        request = self.context.get("request")

        if request and UserSkill.objects.filter(
            user=request.user,
            skill=value
        ).exists():
            raise serializers.ValidationError(
                "You have already added this skill to your profile."
            )

        return value

    class Meta:
        model = UserSkill
        fields = [
            "id",
            "skill",
            "skill_name",
            "skill_category",
            "proficiency",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "skill_name",
            "skill_category",
            "created_at",
            "updated_at",
        ]

class ProjectRoleSkillSerializer(serializers.ModelSerializer):
    skill_name = serializers.CharField(source="skill.name", read_only=True)
    skill_category = serializers.CharField(source="skill.category", read_only=True)

    def validate_skill(self, value):
        view = self.context.get("view")

        if self.instance:
            role_id = self.instance.project_role_id
        else:
            role_id = view.kwargs.get("role_id") if view else None

        if role_id:
            existing = ProjectRoleSkill.objects.filter(
                project_role_id=role_id,
                skill=value
            )

            if self.instance:
                existing = existing.exclude(pk=self.instance.pk)

            if existing.exists():
                raise serializers.ValidationError(
                    "This skill is already assigned to this project role."
                )

        return value

    class Meta:
        model = ProjectRoleSkill
        fields = [
            "id",
            "skill",
            "skill_name",
            "skill_category",
            "required_level",
        ]
        read_only_fields = ["id", "skill_name", "skill_category"]


class ProjectRoleSerializer(serializers.ModelSerializer):
    required_skills = ProjectRoleSkillSerializer(
        many=True,
        read_only=True,
    )

    class Meta:
        model = ProjectRole
        fields = [
            "id",
            "project",
            "title",
            "description",
            "position_count",
            "is_active",
            "required_skills",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "project",
            "created_at",
            "updated_at",
        ]


# ==========================================
# CLUB ORGANIZER VERIFICATION SERIALIZER
# ==========================================

class ClubOrganizerVerificationSerializer(serializers.ModelSerializer):

    organizer_username = serializers.CharField(
        source="organizer.username",
        read_only=True,
    )

    class Meta:
        model = ClubOrganizerVerification
        fields = [
            "id",
            "organizer",
            "organizer_username",
            "club_name",
            "academic_year",
            "status",
            "reviewed_by",
            "review_note",
            "submitted_at",
            "reviewed_at",
        ]
        read_only_fields = [
            "id",
            "organizer",
            "organizer_username",
            "status",
            "reviewed_by",
            "review_note",
            "submitted_at",
            "reviewed_at",
        ]


# ==========================================
# ORGANIZER DOCUMENT SERIALIZER
# ==========================================

class OrganizerDocumentSerializer(serializers.ModelSerializer):

    class Meta:
        model = OrganizerDocument
        fields = [
            "id",
            "verification",
            "document",
            "uploaded_at",
        ]
        read_only_fields = ["id", "verification", "uploaded_at"]


# ==========================================
# EVENT SERIALIZER
# ==========================================

class EventSerializer(serializers.ModelSerializer):

    club_name = serializers.CharField(
        source="organizer_verification.club_name",
        read_only=True,
    )

    organizer_username = serializers.CharField(
        source="organizer_verification.organizer.username",
        read_only=True,
    )

    class Meta:
        model = Event
        fields = [
            "id",
            "organizer_verification",
            "club_name",
            "organizer_username",
            "title",
            "description",
            "location",
            "is_online",
            "online_url",
            "start_date",
            "end_date",
            "registration_deadline",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "club_name",
            "organizer_username",
            "created_at",
            "updated_at",
        ]


# ==========================================
# EVENT REGISTRATION SERIALIZER
# ==========================================

class EventRegistrationSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source="user.username",
        read_only=True,
    )

    class Meta:
        model = EventRegistration
        fields = [
            "id",
            "event",
            "user",
            "username",
            "status",
            "registered_at",
        ]
        read_only_fields = [
            "id",
            "user",
            "username",
            "registered_at",
        ]


# ==========================================
# HACKATHON SERIALIZER
# ==========================================

class HackathonSerializer(serializers.ModelSerializer):

    club_name = serializers.CharField(
        source="organizer_verification.club_name",
        read_only=True,
    )

    organizer_username = serializers.CharField(
        source="organizer_verification.organizer.username",
        read_only=True,
    )

    class Meta:
        model = Hackathon
        fields = [
            "id",
            "organizer_verification",
            "club_name",
            "organizer_username",
            "title",
            "description",
            "theme",
            "location",
            "is_online",
            "online_url",
            "start_date",
            "end_date",
            "registration_deadline",
            "min_team_size",
            "max_team_size",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "club_name",
            "organizer_username",
            "created_at",
            "updated_at",
        ]


# ==========================================
# HACKATHON TEAM MEMBER SERIALIZER
# ==========================================

class HackathonTeamMemberSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source="user.username",
        read_only=True,
    )

    class Meta:
        model = HackathonTeamMember
        fields = [
            "id",
            "user",
            "username",
            "joined_at",
        ]
        read_only_fields = [
            "id",
            "user",
            "username",
            "joined_at",
        ]


class HackathonTeamJoinRequestSerializer(serializers.ModelSerializer):
    applicant_username = serializers.CharField(
        source="applicant.username",
        read_only=True,
    )

    class Meta:
        model = HackathonTeamJoinRequest
        fields = [
            "id",
            "team",
            "applicant",
            "applicant_username",
            "message",
            "status",
            "created_at",
            "reviewed_at",
        ]
        read_only_fields = [
            "id",
            "team",
            "applicant",
            "applicant_username",
            "status",
            "created_at",
            "reviewed_at",
        ]



# ==========================================
# HACKATHON TEAM SERIALIZER
# ==========================================

class HackathonTeamSerializer(serializers.ModelSerializer):

    members = HackathonTeamMemberSerializer(
        many=True,
        read_only=True,
    )

    creator_username = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )

    class Meta:
        model = HackathonTeam
        fields = [
            "id",
            "hackathon",
            "team_name",
            "created_by",
            "creator_username",
            "members",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "hackathon",
            "created_by",
            "creator_username",
            "members",
            "created_at",
        ]


# ==========================================
# HACKATHON REGISTRATION SERIALIZER
# ==========================================

class HackathonRegistrationSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source="user.username",
        read_only=True,
        allow_null=True,
    )

    team_name = serializers.CharField(
        source="team.team_name",
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = HackathonRegistration
        fields = [
            "id",
            "hackathon",
            "user",
            "username",
            "team",
            "team_name",
            "status",
            "registered_at",
        ]
        read_only_fields = [
            "id",
            "username",
            "team_name",
            "registered_at",
        ]

    def validate(self, attrs):
        user = attrs.get(
            "user",
            self.instance.user if self.instance else None,
        )
        team = attrs.get(
            "team",
            self.instance.team if self.instance else None,
        )

        if bool(user) == bool(team):
            raise serializers.ValidationError(
                "Provide either an individual user or a team, not both."
            )

        return attrs

        #HackathonOrganizerRegistrationSerializer
class HackathonOrganizerRegistrationSerializer(serializers.ModelSerializer):
    username = serializers.CharField(
        source="user.username",
        read_only=True,
        allow_null=True,
    )

    team_name = serializers.CharField(
        source="team.team_name",
        read_only=True,
        allow_null=True,
    )

    team_members = HackathonTeamMemberSerializer(
        source="team.members",
        many=True,
        read_only=True,
    )

    class Meta:
        model = HackathonRegistration
        fields = [
            "id",
            "hackathon",
            "user",
            "username",
            "team",
            "team_name",
            "team_members",
            "status",
            "registered_at",
        ]
        read_only_fields = fields


class NotificationSerializer(serializers.ModelSerializer):
    actor_username = serializers.CharField(
        source="actor.username",
        read_only=True,
        default=None,
    )

    class Meta:
        model = Notification
        fields = [
            "id",
            "actor",
            "actor_username",
            "notification_type",
            "title",
            "message",
            "target_url",
            "is_read",
            "read_at",
            "created_at",
        ]
        read_only_fields = fields