from django.contrib.auth import get_user_model

from .models import ProjectApplication, Skill, UserSkill
from .project_serializers import (
    ProjectApplicationSerializer,
    ProjectApplicationStatusSerializer,
)

from rest_framework.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from .models import Project, ProjectRole
from .serializers import ProjectRoleSerializer
from .models import ProjectRoleSkill
from .serializers import ProjectRoleSkillSerializer

from django.db.models import Q

from rest_framework import generics, status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db import transaction


from .models import Project, Team, TeamMembership
from .project_serializers import (
    ProjectSerializer,
    PublicProjectSerializer,
)
from .serializers import (
    RegistrationSerializer,
    LoginSerializer,
    StudentProfileSerializer,
    ProfessionalProfileSerializer,
    TeamSerializer,
    TeamMembershipSerializer,
    SkillSerializer,
    UserSkillSerializer,
    ClubOrganizerVerificationSerializer,
    OrganizerDocumentSerializer,
)
from rest_framework.parsers import MultiPartParser, FormParser
from django.utils import timezone
from .models import (
    ClubOrganizerVerification,
    OrganizerDocument,
    Event,
    EventRegistration,
    Hackathon,
    HackathonTeam,
    HackathonTeamMember,
    HackathonRegistration,
)
User = get_user_model()


@api_view(["GET"])
@permission_classes([AllowAny])
def health_check(request):
    return Response({
        "status": "success",
        "message": "Rovex API is running!",
        "app": "Rovex",
    })


@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    serializer = RegistrationSerializer(data=request.data)

    if serializer.is_valid():
        user = serializer.save()
        return Response({
            "status": "success",
            "message": "Account created successfully.",
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "account_type": user.account_type,
            },
        }, status=status.HTTP_201_CREATED)

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST,
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def check_username(request):
    username = request.query_params.get("username", "").strip()

    if not username:
        return Response(
            {"error": "Username is required."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    available = not User.objects.filter(
        username__iexact=username
    ).exists()

    return Response({
        "username": username,
        "available": available,
    })


@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data)

    if serializer.is_valid():
        user = serializer.validated_data["user"]
        token, _ = Token.objects.get_or_create(user=user)

        return Response({
            "status": "success",
            "message": "Login successful.",
            "token": token.key,
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "account_type": user.account_type,
            },
        })

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST,
    )


class MyProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        data = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "account_type": user.account_type,
        }

        if user.account_type == "student":
            profile = StudentProfileSerializer(
                user.student_profile
            ).data
        else:
            profile = ProfessionalProfileSerializer(
                user.professional_profile
            ).data

        data["profile"] = profile

        return Response(data)

    def patch(self, request):
        user = request.user

        if user.account_type == "student":
            serializer = StudentProfileSerializer(
                user.student_profile,
                data=request.data,
                partial=True,
            )
        else:
            serializer = ProfessionalProfileSerializer(
                user.professional_profile,
                data=request.data,
                partial=True,
            )

        if serializer.is_valid():
            serializer.save()
            return Response({
                "message": "Profile updated successfully.",
                "profile": serializer.data,
            })

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )
class ProjectCreateView(generics.CreateAPIView):
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class ProjectListView(generics.ListAPIView):
    permission_classes = [AllowAny]

    def get_queryset(self):
        projects = Project.objects.select_related(
            "owner"
        ).order_by("-created_at")

        # Search by project name or description
        search = self.request.query_params.get("search")

        if search:
            projects = projects.filter(
                Q(project_name__icontains=search)
                | Q(short_description__icontains=search)
                | Q(project_bio__icontains=search)
            )

        # Filter by technology
        tech = self.request.query_params.get("tech")

        if tech:
            projects = projects.filter(
                tech_stack__contains=[tech.strip()]
            )

        # Filter beginner-friendly projects
        beginner = self.request.query_params.get(
            "beginner_friendly"
        )

        if beginner is not None:
            if beginner.lower() in ["true", "false"]:
                projects = projects.filter(
                    beginner_friendly=beginner.lower() == "true"
                )

        # Filter by project status
        status_filter = self.request.query_params.get("status")

        if status_filter:
            projects = projects.filter(status=status_filter)

        # Public users receive only five matching projects
        if not self.request.user.is_authenticated:
            projects = projects[:5]

        return projects

    def get_serializer_class(self):
        if self.request.user.is_authenticated:
            return ProjectSerializer

        return PublicProjectSerializer

class ProjectDetailView(generics.RetrieveAPIView):
    queryset = Project.objects.select_related("owner")
    serializer_class = ProjectSerializer
    permission_classes = [AllowAny]

class ProjectUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Project.objects.filter(owner=self.request.user)

class ProjectApplicationCreateView(generics.CreateAPIView):
    serializer_class = ProjectApplicationSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(applicant=self.request.user)

class ProjectOwnerApplicationsView(generics.ListAPIView):
    serializer_class = ProjectApplicationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ProjectApplication.objects.filter(
            project__owner=self.request.user,
            project_id=self.kwargs["pk"],
        ).select_related(
            "project", "applicant"
        ).order_by("-created_at")

class ProjectApplicationStatusView(generics.UpdateAPIView):
    serializer_class = ProjectApplicationStatusSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ProjectApplication.objects.filter(
            project__owner=self.request.user
        )

class MyProjectApplicationsView(generics.ListAPIView):
    serializer_class = ProjectApplicationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ProjectApplication.objects.filter(
            applicant=self.request.user
        ).select_related(
            "project"
        ).order_by("-created_at")

#team.

class TeamCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, project_id):
        try:
            project = Project.objects.select_for_update().get(
                id=project_id,
                owner=request.user,
            )
        except Project.DoesNotExist:
            return Response(
                {"error": "Project not found or you are not the owner."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if hasattr(project, "team"):
            return Response(
                {"error": "A team already exists for this project."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        team = Team.objects.create(project=project)

        TeamMembership.objects.create(
            team=team,
            user=request.user,
            role="Project Owner",
        )

        return Response(
            {
                "message": "Team created successfully.",
                "team": TeamSerializer(team).data,
            },
            status=status.HTTP_201_CREATED,
        )


class MyTeamsView(generics.ListAPIView):
    serializer_class = TeamSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Team.objects.filter(
            Q(project__owner=self.request.user)
            | Q(members__user=self.request.user)
        ).select_related(
            "project"
        ).prefetch_related(
            "members__user"
        ).distinct().order_by("-created_at")


class TeamDetailView(generics.RetrieveAPIView):
    serializer_class = TeamSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Team.objects.filter(
            Q(project__owner=self.request.user)
            | Q(members__user=self.request.user)
        ).select_related(
            "project"
        ).prefetch_related(
            "members__user"
        )


class TeamJoinView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, team_id):
        try:
            team = Team.objects.select_for_update().select_related(
                "project"
            ).get(id=team_id)
        except Team.DoesNotExist:
            return Response(
                {"error": "Team not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        project = team.project

        if project.status != "recruiting":
            return Response(
            {"error": "This project is not currently accepting members."},
            status=status.HTTP_400_BAD_REQUEST,
    )

        if project.owner_id == request.user.id:
            return Response(
                {"error": "You are already the project owner."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        accepted_application = ProjectApplication.objects.filter(
            project=project,
            applicant=request.user,
            status="accepted",
        ).exists()

        if not accepted_application:
            return Response(
                {"error": "Your application must be accepted before joining."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if TeamMembership.objects.filter(
            team=team,
            user=request.user,
        ).exists():
            return Response(
                {"error": "You are already a member of this team."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        current_members = TeamMembership.objects.filter(
            team=team
        ).exclude(
            user_id=project.owner_id
        ).count()

        if current_members >= project.members_needed:
            return Response(
                {"error": "This team is already full."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        application = ProjectApplication.objects.get(
            project=project,
            applicant=request.user,
            status="accepted",
        )

        membership = TeamMembership.objects.create(
            team=team,
            user=request.user,
            role=application.role,
        )

        return Response(
            {
                "message": "You joined the team successfully.",
                "membership": TeamMembershipSerializer(membership).data,
            },
            status=status.HTTP_201_CREATED,
        )


class TeamLeaveView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, team_id):
        try:
            team = Team.objects.get(id=team_id)
        except Team.DoesNotExist:
            return Response(
                {"error": "Team not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if team.project.owner_id == request.user.id:
            return Response(
                {"error": "The project owner cannot leave their own team."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        membership = TeamMembership.objects.filter(
            team=team,
            user=request.user,
        ).first()

        if not membership:
            return Response(
                {"error": "You are not a member of this team."},
                status=status.HTTP_404_NOT_FOUND,
            )

        membership.delete()

        return Response({
            "message": "You left the team successfully."
        })

class SkillListCreateView(generics.ListCreateAPIView):
        queryset = Skill.objects.all().order_by("name")
        serializer_class = SkillSerializer

        def get_permissions(self):
            if self.request.method == "POST":
                return [IsAuthenticated(), IsAdminUser()]
            return [AllowAny()]


class UserSkillListCreateView(generics.ListCreateAPIView):
    serializer_class = UserSkillSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserSkill.objects.filter(
            user=self.request.user
        ).select_related("skill")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class UserSkillDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = UserSkillSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_queryset(self):
        return UserSkill.objects.filter(
            user=self.request.user
        ).select_related("skill")

class ProjectRoleListCreateView(generics.ListCreateAPIView):
    serializer_class = ProjectRoleSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ProjectRole.objects.filter(
            project_id=self.kwargs["project_id"]
        ).prefetch_related("required_skills__skill")

    def perform_create(self, serializer):
        project = get_object_or_404(
            Project,
            id=self.kwargs["project_id"],
        )

        if project.owner != self.request.user:
            raise PermissionDenied(
                "Only the project owner can create roles."
            )

        serializer.save(project=project)


class ProjectRoleDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProjectRoleSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_queryset(self):
        return ProjectRole.objects.filter(
            project__owner=self.request.user
        ).prefetch_related("required_skills__skill")


class ProjectRoleSkillListCreateView(generics.ListCreateAPIView):
    serializer_class = ProjectRoleSkillSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ProjectRoleSkill.objects.filter(
            project_role_id=self.kwargs["role_id"]
        ).select_related("skill", "project_role")

    def perform_create(self, serializer):
        project_role = get_object_or_404(
            ProjectRole,
            id=self.kwargs["role_id"],
        )

        if project_role.project.owner != self.request.user:
            raise PermissionDenied(
                "Only the project owner can add required skills."
            )

        serializer.save(project_role=project_role)


class ProjectRoleSkillDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProjectRoleSkillSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_queryset(self):
        return ProjectRoleSkill.objects.filter(
            project_role__project__owner=self.request.user
        ).select_related("skill", "project_role")

# ==========================================
# CLUB ORGANIZER VERIFICATION VIEWS
# ==========================================

class MyClubVerificationsView(generics.ListAPIView):
    serializer_class = ClubOrganizerVerificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ClubOrganizerVerification.objects.filter(
            organizer=self.request.user
        ).order_by("-submitted_at")


class ClubOrganizerVerificationCreateView(generics.CreateAPIView):
    serializer_class = ClubOrganizerVerificationSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        if self.request.user.account_type != "professional":
            raise PermissionDenied(
                "Only Professionals can apply for club organizer verification."
            )

        serializer.save(organizer=self.request.user)


class OrganizerDocumentUploadView(generics.CreateAPIView):
    serializer_class = OrganizerDocumentSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def perform_create(self, serializer):
        verification_id = self.request.data.get("verification")

        verification = get_object_or_404(
            ClubOrganizerVerification,
            id=verification_id,
            organizer=self.request.user,
        )

        if verification.status != "pending":
            raise PermissionDenied(
                "Documents can only be uploaded for pending verifications."
            )

        serializer.save(verification=verification)


class AdminClubVerificationListView(generics.ListAPIView):
    serializer_class = ClubOrganizerVerificationSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = ClubOrganizerVerification.objects.select_related(
            "organizer", "reviewed_by"
        ).order_by("-submitted_at")

        verification_status = self.request.query_params.get("status")

        if verification_status:
            queryset = queryset.filter(status=verification_status)

        return queryset


class AdminClubVerificationReviewView(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, pk):
        verification = get_object_or_404(
            ClubOrganizerVerification,
            pk=pk
        )

        if verification.status != "pending":
            return Response(
                {"error": "This verification has already been reviewed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        decision = request.data.get("status")
        review_note = request.data.get("review_note", "")

        if decision not in ["approved", "rejected"]:
            return Response(
                {"error": "Status must be approved or rejected."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if decision == "approved" and not verification.documents.exists():
            return Response(
                {"error": "At least one supporting document is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        verification.status = decision
        verification.review_note = review_note
        verification.reviewed_by = request.user
        verification.reviewed_at = timezone.now()
        verification.save()

        return Response({
            "message": f"Club verification {decision} successfully.",
            "verification": ClubOrganizerVerificationSerializer(
                verification
            ).data,
        })