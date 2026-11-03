from rest_framework import serializers
from .models import Project
from .models import Project, ProjectApplication


class ProjectSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source="owner.username")

    class Meta:
        model = Project
        fields = [
            "id",
            "owner",
            "project_name",
            "short_description",
            "project_bio",
            "problem_statement",
            "tech_stack",
            "members_needed",
            "beginner_friendly",
            "learning_opportunities",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "owner",
            "created_at",
            "updated_at",
        ]

    def validate_tech_stack(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError(
                "Tech stack must be a list."
            )

        if not all(
            isinstance(item, str) and item.strip()
            for item in value
        ):
            raise serializers.ValidationError(
                "Each technology must be a non-empty string."
            )

        return [item.strip() for item in value]

    def validate_members_needed(self, value):
        if value < 1:
            raise serializers.ValidationError(
                "At least one additional member must be needed."
            )
        return value


class PublicProjectSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source="owner.username")

    class Meta:
        model = Project
        fields = [
            "id",
            "owner",
            "project_name",
            "short_description",
            "tech_stack",
            "beginner_friendly",
            "status",
            "created_at",
        ]
class ProjectApplicationSerializer(serializers.ModelSerializer):
    applicant = serializers.ReadOnlyField(source="applicant.username")
    project_name = serializers.ReadOnlyField(source="project.project_name")

    class Meta:
        model = ProjectApplication
        fields = [
            "id",
            "project",
            "project_name",
            "applicant",
            "role",
            "message",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "applicant",
            "project_name",
            "status",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        request = self.context["request"]
        project = attrs["project"]

        if project.owner_id == request.user.id:
            raise serializers.ValidationError(
                "You cannot apply to your own project."
            )

        if project.status != "recruiting":
            raise serializers.ValidationError(
                "Applications are only open for recruiting projects."
            )

        if ProjectApplication.objects.filter(
            project=project,
            applicant=request.user,
        ).exists():
            raise serializers.ValidationError(
                "You have already applied to this project."
            )

        return attrs

class ProjectApplicationStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectApplication
        fields = ["status"]

    def validate_status(self, value):
        if value not in ["accepted", "rejected"]:
            raise serializers.ValidationError(
                "Status must be accepted or rejected."
            )
        return value