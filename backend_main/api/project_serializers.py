from rest_framework import serializers
from .models import Project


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