
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers
from .models import ProjectRoleSkill

from .models import (

    StudentProfile,
    ProfessionalProfile,
    Team,
    TeamMembership,
    Skill,
    UserSkill,
    ProjectRole,
    ProjectRoleSkill,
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

        attrs["user"] = user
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