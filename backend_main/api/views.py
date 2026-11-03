from django.contrib.auth import get_user_model

from .models import ProjectApplication
from .project_serializers import (
    ProjectApplicationSerializer,
    ProjectApplicationStatusSerializer,
)

from django.db.models import Q

from rest_framework import generics, status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Project
from .project_serializers import (
    ProjectSerializer,
    PublicProjectSerializer,
)
from .serializers import (
    RegistrationSerializer,
    LoginSerializer,
    StudentProfileSerializer,
    ProfessionalProfileSerializer,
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