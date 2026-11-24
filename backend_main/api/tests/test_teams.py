from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from api.models import Project, Team, TeamMembership

User = get_user_model()


class TeamTests(APITestCase):

    def setUp(self):
        self.password = "RovexPass123!"

        self.owner = User.objects.create_user(
            username="team_owner",
            email="owner@example.com",
            password=self.password,
            account_type="student",
            email_verified=True,
        )

        self.member = User.objects.create_user(
            username="team_member",
            email="member@example.com",
            password=self.password,
            account_type="student",
            email_verified=True,
        )

        self.project = Project.objects.create(
            owner=self.owner,
            project_name="Team Collab Project",
            short_description="Building a project team.",
            project_bio="Testing team features.",
            tech_stack=["React", "Django"],
            members_needed=3,
            status="recruiting",
        )

    def test_create_team_for_project(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.post(f"/api/projects/{self.project.id}/team/create/")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Team.objects.filter(project=self.project).exists())

    def test_my_teams_endpoint(self):
        team = Team.objects.create(project=self.project)
        TeamMembership.objects.create(team=team, user=self.owner, role="Lead")

        self.client.force_authenticate(user=self.owner)
        response = self.client.get("/api/teams/my/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Check paginated response
        results = response.data.get("results", response.data)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["id"], team.id)

    def test_project_serializer_exposes_team_id(self):
        # Without team
        self.client.force_authenticate(user=self.owner)
        resp_no_team = self.client.get(f"/api/projects/{self.project.id}/")
        self.assertEqual(resp_no_team.status_code, status.HTTP_200_OK)
        self.assertIn("team_id", resp_no_team.data)
        self.assertIsNone(resp_no_team.data["team_id"])

        # With team
        team = Team.objects.create(project=self.project)
        resp_with_team = self.client.get(f"/api/projects/{self.project.id}/")
        self.assertEqual(resp_with_team.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_with_team.data["team_id"], team.id)

