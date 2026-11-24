from datetime import timedelta
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from api.models import (
    ClubOrganizerVerification,
    Hackathon,
    HackathonTeam,
    HackathonTeamMember,
    HackathonTeamJoinRequest,
)

User = get_user_model()


class HackathonTests(APITestCase):

    def setUp(self):
        self.password = "RovexPass123!"

        self.organizer = User.objects.create_user(
            username="hackathon_host",
            email="host@example.com",
            password=self.password,
            account_type="professional",
            email_verified=True,
        )

        self.team_creator = User.objects.create_user(
            username="team_creator",
            email="creator@example.com",
            password=self.password,
            account_type="student",
            email_verified=True,
        )

        self.applicant = User.objects.create_user(
            username="hackathon_applicant",
            email="applicant@example.com",
            password=self.password,
            account_type="student",
            email_verified=True,
        )

        self.other_user = User.objects.create_user(
            username="lone_wolf",
            email="lone@example.com",
            password=self.password,
            account_type="student",
            email_verified=True,
        )

        self.verification = ClubOrganizerVerification.objects.create(
            organizer=self.organizer,
            club_name="ACM Chapter",
            academic_year="2026-2027",
            status="approved",
        )

        self.now = timezone.now()
        self.hackathon = Hackathon.objects.create(
            organizer_verification=self.verification,
            title="ROVEX Global Hackathon",
            description="Build the future of student collaboration.",
            theme="AI & Community",
            start_date=self.now + timedelta(days=10),
            end_date=self.now + timedelta(days=12),
            registration_deadline=self.now + timedelta(days=7),
            min_team_size=1,
            max_team_size=4,
            status="upcoming",
        )

    # ------------------------------------------
    # DATE VALIDATION
    # ------------------------------------------

    def test_reject_end_date_before_start_date_on_create(self):
        self.client.force_authenticate(user=self.organizer)
        data = {
            "organizer_verification": self.verification.id,
            "title": "Invalid Hackathon",
            "description": "Invalid dates",
            "start_date": (self.now + timedelta(days=10)).isoformat(),
            "end_date": (self.now + timedelta(days=5)).isoformat(),  # before start
            "registration_deadline": (self.now + timedelta(days=4)).isoformat(),
            "min_team_size": 1,
            "max_team_size": 4,
            "status": "upcoming",
        }
        response = self.client.post("/api/hackathons/create/", data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("end_date", response.data)

    def test_reject_registration_deadline_after_start_date(self):
        self.client.force_authenticate(user=self.organizer)
        data = {
            "organizer_verification": self.verification.id,
            "title": "Invalid Deadline Hackathon",
            "description": "Deadline after start",
            "start_date": (self.now + timedelta(days=10)).isoformat(),
            "end_date": (self.now + timedelta(days=12)).isoformat(),
            "registration_deadline": (self.now + timedelta(days=11)).isoformat(),  # after start
            "min_team_size": 1,
            "max_team_size": 4,
            "status": "upcoming",
        }
        response = self.client.post("/api/hackathons/create/", data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("registration_deadline", response.data)

    def test_hackathon_date_validation_on_patch(self):
        self.client.force_authenticate(user=self.organizer)
        response = self.client.patch(
            f"/api/hackathons/{self.hackathon.id}/manage/",
            {"end_date": (self.now + timedelta(days=5)).isoformat()},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("end_date", response.data)

    # ------------------------------------------
    # TEAM DISCOVERY & JOIN REQUEST
    # ------------------------------------------

    def test_team_join_request_serializer_includes_team_id_and_team_name(self):
        # Creator creates a team
        self.client.force_authenticate(user=self.team_creator)
        team_resp = self.client.post(
            f"/api/hackathons/{self.hackathon.id}/teams/",
            {"team_name": "Code Crafters"},
            format="json",
        )
        self.assertEqual(team_resp.status_code, status.HTTP_201_CREATED)
        team_id = team_resp.data["id"]

        # Applicant submits join request
        self.client.force_authenticate(user=self.applicant)
        join_resp = self.client.post(
            f"/api/hackathon-teams/{team_id}/join-requests/",
            {"message": "I'd love to join as frontend dev!"},
            format="json",
        )
        self.assertEqual(join_resp.status_code, status.HTTP_201_CREATED)
        # Verify team id and team name are included in response
        self.assertIn("team_id", join_resp.data)
        self.assertIn("team_name", join_resp.data)
        self.assertEqual(join_resp.data["team_id"], team_id)
        self.assertEqual(join_resp.data["team_name"], "Code Crafters")

    def test_my_team_endpoint_returns_404_when_user_has_no_team(self):
        self.client.force_authenticate(user=self.other_user)
        response = self.client.get(f"/api/hackathons/{self.hackathon.id}/my-team/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_my_team_discovery_after_join_request_accepted(self):
        # 1. Creator creates team
        self.client.force_authenticate(user=self.team_creator)
        team_resp = self.client.post(
            f"/api/hackathons/{self.hackathon.id}/teams/",
            {"team_name": "Quantum Solvers"},
            format="json",
        )
        self.assertEqual(team_resp.status_code, status.HTTP_201_CREATED)
        team_id = team_resp.data["id"]

        # Creator should find their team
        creator_team_resp = self.client.get(f"/api/hackathons/{self.hackathon.id}/my-team/")
        self.assertEqual(creator_team_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(creator_team_resp.data["id"], team_id)
        self.assertEqual(creator_team_resp.data["team_name"], "Quantum Solvers")

        # 2. Applicant is not yet in team
        self.client.force_authenticate(user=self.applicant)
        not_yet_resp = self.client.get(f"/api/hackathons/{self.hackathon.id}/my-team/")
        self.assertEqual(not_yet_resp.status_code, status.HTTP_404_NOT_FOUND)

        # 3. Applicant requests to join
        join_resp = self.client.post(
            f"/api/hackathon-teams/{team_id}/join-requests/",
            {"message": "Please add me."},
            format="json",
        )
        self.assertEqual(join_resp.status_code, status.HTTP_201_CREATED)
        request_id = join_resp.data["id"]

        # 4. Creator accepts request
        self.client.force_authenticate(user=self.team_creator)
        review_resp = self.client.patch(
            f"/api/hackathon-join-requests/{request_id}/review/",
            {"status": "accepted"},
            format="json",
        )
        self.assertEqual(review_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(review_resp.data["team_id"], team_id)
        self.assertEqual(review_resp.data["team_name"], "Quantum Solvers")

        # 5. Requester discovers team via GET /api/hackathons/<id>/my-team/
        self.client.force_authenticate(user=self.applicant)
        my_team_resp = self.client.get(f"/api/hackathons/{self.hackathon.id}/my-team/")
        self.assertEqual(my_team_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(my_team_resp.data["id"], team_id)
        self.assertEqual(my_team_resp.data["team_name"], "Quantum Solvers")

    # ------------------------------------------
    # LIST & PAGINATION
    # ------------------------------------------

    def test_withdraw_join_request_with_delete_method(self):
        # 1. Team creator creates team
        self.client.force_authenticate(user=self.team_creator)
        team_resp = self.client.post(
            f"/api/hackathons/{self.hackathon.id}/teams/",
            {"team_name": "Withdrawal Test Team"},
            format="json",
        )
        self.assertEqual(team_resp.status_code, status.HTTP_201_CREATED)
        team_id = team_resp.data["id"]

        # 2. Applicant sends join request
        self.client.force_authenticate(user=self.applicant)
        join_resp = self.client.post(
            f"/api/hackathon-teams/{team_id}/join-requests/",
            {"message": "I want to join."},
            format="json",
        )
        self.assertEqual(join_resp.status_code, status.HTTP_201_CREATED)
        request_id = join_resp.data["id"]

        # 3. Applicant withdraws join request using HTTP DELETE
        withdraw_resp = self.client.delete(
            f"/api/hackathon-join-requests/{request_id}/withdraw/"
        )
        self.assertEqual(withdraw_resp.status_code, status.HTTP_200_OK)
        self.assertIn("withdrawn successfully", withdraw_resp.data["message"])

        # 4. Verify withdrawing again returns 404
        again_resp = self.client.delete(
            f"/api/hackathon-join-requests/{request_id}/withdraw/"
        )
        self.assertEqual(again_resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_hackathon_list_is_paginated(self):
        response = self.client.get("/api/hackathons/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertIn("count", response.data)
        self.assertGreaterEqual(response.data["count"], 1)

