from django.contrib.auth import get_user_model
from django.urls import reverse
from .tokens import email_verification_token
from django.core.mail import EmailMultiAlternatives
from django.core.cache import cache

from .models import Notification
from .serializers import NotificationSerializer

from .notification_service import (
    create_notification,
    mark_notification_as_read,
)

from .models import ProjectApplication, Skill, UserSkill
from .project_serializers import (
    ProjectApplicationSerializer,
    ProjectApplicationStatusSerializer,
)

from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.http import (
    urlsafe_base64_encode,
    urlsafe_base64_decode,
)
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.conf import settings

from rest_framework.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from .models import Project, ProjectRole
from .serializers import ProjectRoleSerializer
from .models import ProjectRoleSkill
from .serializers import ProjectRoleSkillSerializer

from django.db.models import Q
import mimetypes
import posixpath
from pathlib import Path
from django.http import Http404, HttpResponse, FileResponse, HttpResponseForbidden

from rest_framework import generics, serializers, status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.throttling import ScopedRateThrottle, AnonRateThrottle
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db import transaction
from django.shortcuts import get_object_or_404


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
    EventSerializer,
    EventRegistrationSerializer,
    HackathonSerializer,
    HackathonTeamSerializer,
    HackathonTeamMemberSerializer,
    HackathonTeamJoinRequestSerializer,
    HackathonRegistrationSerializer,
    HackathonOrganizerRegistrationSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,

    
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
    HackathonTeamJoinRequest,
    StudentProfile,
    ProfessionalProfile,
)
User = get_user_model()

import logging

logger = logging.getLogger(__name__)


# ==========================================
# THROTTLE CLASSES
# ==========================================

class StrictScopedRateThrottle(ScopedRateThrottle):
    def allow_request(self, request, view):
        scope = getattr(view, self.scope_attr, None) or getattr(self, "scope", None)
        if not scope:
            return True
        self.scope = scope
        self.rate = self.get_rate()
        self.num_requests, self.duration = self.parse_rate(self.rate)
        return super(ScopedRateThrottle, self).allow_request(request, view)


class LoginRateThrottle(StrictScopedRateThrottle):
    scope = "login"

    def get_cache_key(self, request, view):
        if request.user.is_authenticated:
            ident = str(request.user.pk)
        else:
            ident = self.get_ident(request)

        username = ""
        try:
            if hasattr(request, "data") and isinstance(request.data, dict):
                username = str(request.data.get("username", "")).strip().lower()
        except Exception:
            username = ""

        if username:
            ident = f"{ident}_{username}"

        return self.cache_format % {
            "scope": self.scope,
            "ident": ident,
        }


class RegisterRateThrottle(StrictScopedRateThrottle):
    scope = "register"


class PasswordResetRequestRateThrottle(StrictScopedRateThrottle):
    scope = "password_reset_request"


class PasswordResetConfirmRateThrottle(StrictScopedRateThrottle):
    scope = "password_reset_confirm"


class ResendVerificationRateThrottle(StrictScopedRateThrottle):
    scope = "resend_verification"


# ==========================================
# DEV MEDIA SERVING (DEV ONLY, NEVER INLINE HTML)
# ==========================================

@api_view(["GET"])
@permission_classes([AllowAny])
def protected_media_serve(request, path):
    """
    Serves media files in dev only with strict security:
    - Never serves uploads inline as HTML
    - Always sets Content-Disposition: attachment
    - Enforces authentication & ownership for private organizer documents
    """
    if not settings.DEBUG:
        raise Http404("Media serving is only enabled in development.")

    clean_path = posixpath.normpath(path).lstrip("/")
    media_root = Path(settings.MEDIA_ROOT).resolve()
    full_path = (media_root / clean_path).resolve()

    try:
        full_path.relative_to(media_root)
    except ValueError:
        raise Http404("Invalid path.")

    # Perform access-control BEFORE checking whether the file exists on disk.
    # This prevents timing/existence oracles for private documents.
    if "organizer_verification_documents" in clean_path:
        if not request.user.is_authenticated:
            return HttpResponseForbidden("Authentication required to access organizer documents.")
        if not (request.user.is_staff or request.user.is_superuser):
            # Use exact stored path match (not icontains) to prevent substring
            # attacks where an attacker crafts a filename that is a substring
            # of another user's stored path.
            owns_doc = OrganizerDocument.objects.filter(
                document=clean_path,
                verification__organizer=request.user,
            ).exists()
            if not owns_doc:
                return HttpResponseForbidden("You do not have permission to view this document.")

    if not full_path.is_file():
        raise Http404("File not found.")

    content_type, _ = mimetypes.guess_type(str(full_path))
    disallowed_types = ["text/html", "application/xhtml+xml", "image/svg+xml"]
    if not content_type or content_type in disallowed_types:
        content_type = "application/octet-stream"

    response = FileResponse(open(full_path, "rb"), content_type=content_type)
    response["Content-Disposition"] = f'attachment; filename="{full_path.name}"'
    response["X-Content-Type-Options"] = "nosniff"
    response["Content-Security-Policy"] = "default-src 'none'"
    return response


@api_view(["GET"])
@permission_classes([AllowAny])
def health_check(request):
    return Response({
        "status": "success",
        "message": "Rovex API is running!",
        "app": "Rovex",
    })

from django.utils.html import escape

VERIFY_TEXT = """Welcome to ROVEX!

Hi {username},

Thank you for joining ROVEX.

We're excited to have you with us. ROVEX is where students, developers and professionals connect, collaborate and turn ideas into meaningful projects.

To activate your account, simply click the verification link below:
{url}

This link is unique to your account and is intended only for email verification.

If you didn't create a ROVEX account, you can safely ignore this email.

ROVEX Team
Where Ambition Builds.
Connect. Collaborate. Create.
"""

VERIFY_HTML = """<!doctype html>
<html><body style="margin:0;padding:24px 12px;background:#111111;font-family:Arial,Helvetica,sans-serif;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background:#1a1a1a;border-radius:12px;">
<tr><td style="padding:32px;color:#F5F5F5;font-size:15px;line-height:1.6;">
<h1 style="margin:0 0 20px;font-size:24px;color:#ffffff;">Welcome to ROVEX!</h1>
<p style="margin:0 0 14px;">Hi {username},</p>
<p style="margin:0 0 14px;">Thank you for joining ROVEX.</p>
<p style="margin:0 0 14px;">We're excited to have you with us. ROVEX is where students, developers and professionals connect, collaborate and turn ideas into meaningful projects.</p>
<p style="margin:0 0 22px;">To activate your account, simply click the button below:</p>
<p style="margin:0 0 22px;"><a href="{url}" style="display:inline-block;background:#FF7A18;color:#111111;font-weight:bold;text-decoration:none;padding:14px 28px;border-radius:8px;">Verify your ROVEX email address</a></p>
<p style="margin:0 0 22px;font-size:13px;color:#A1A1AA;">This link is unique to your account and is intended only for email verification. If you didn't create a ROVEX account, you can safely ignore this email.</p>
<p style="margin:0;font-weight:bold;color:#ffffff;">ROVEX Team</p>
<p style="margin:4px 0 0;font-size:13px;color:#A1A1AA;">Where Ambition Builds.<br>Connect. Collaborate. Create.</p>
</td></tr></table>
</td></tr></table>
</body></html>"""


def send_verification_email(user, verification_url):
    msg = EmailMultiAlternatives(
        subject="Welcome to ROVEX! Verify your email",
        body=VERIFY_TEXT.format(username=user.username, url=verification_url),
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[user.email],
    )
    msg.attach_alternative(
        VERIFY_HTML.replace("{username}", escape(user.username)).replace("{url}", escape(verification_url)),
        "text/html",
    )
    msg.send(fail_silently=False)
@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([RegisterRateThrottle])
def register(request):
    serializer = RegistrationSerializer(data=request.data)

    if serializer.is_valid():
        user = serializer.save()
        if not getattr(settings, "EMAIL_VERIFICATION_REQUIRED", True):
            user.email_verified = True
            user.save(update_fields=["email_verified"])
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
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = email_verification_token.make_token(user)

        frontend_url = getattr(settings, "FRONTEND_URL", "http://localhost:5173").rstrip("/")
        verification_url = f"{frontend_url}/verify-email?uid={uid}&token={token}"

        email_sent = True
        try:
            send_verification_email(user, verification_url)
        except Exception:
            email_sent = False
            logger.exception("ROVEX verification email failed")

        user_data = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "account_type": user.account_type,
        }

        if not email_sent:
            return Response({
                "status": "partial_success",
                "message": "Account created successfully, but verification email could not be sent. Please request a new verification link.",
                "user": user_data,
            }, status=status.HTTP_201_CREATED)

        return Response({
            "status": "success",
            "message": "Account created successfully.",
            "user": user_data,
        }, status=status.HTTP_201_CREATED)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
@api_view(["GET"])
@permission_classes([AllowAny])
def verify_email(request):
    uid = request.query_params.get("uid")
    token = request.query_params.get("token")

    if not uid or not token:
        return Response(
            {"error": "Missing verification details."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        user_id = force_str(urlsafe_base64_decode(uid))
        user = User.objects.get(pk=user_id)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        return Response(
            {"error": "Invalid verification link."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if user.email_verified:
        return Response({"message": "Email already verified."})

    if not email_verification_token.check_token(user, token):
        return Response(
            {"error": "Invalid or expired verification link."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user.email_verified = True
    user.save(update_fields=["email_verified"])

    return Response({"message": "Email verified successfully. You can now log in."})

    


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
@throttle_classes([LoginRateThrottle])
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

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout(request):
    request.user.auth_token.delete()

    return Response({
        "status": "success",
        "message": "Logout successful."
    }, status=status.HTTP_200_OK)

@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([PasswordResetRequestRateThrottle])
def password_reset_request(request):
    serializer = PasswordResetRequestSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )

    email = serializer.validated_data["email"]

    users = User.objects.filter(
        email__iexact=email,
        is_active=True,
    )

    for user in users:
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = PasswordResetTokenGenerator().make_token(user)

        frontend_url = getattr(settings, "FRONTEND_URL", "http://localhost:5173").rstrip("/")
        reset_url = f"{frontend_url}/reset-password?uid={uid}&token={token}"

        try:
            send_mail(
                subject="ROVEX Password Reset",
                message=(
                    f"Hello {user.username},\n\n"
                    "Use the following link to reset your ROVEX password:\n"
                    f"{reset_url}\n\n"
                    "Alternatively, submit these details directly:\n"
                    f"UID: {uid}\n"
                    f"Reset token: {token}\n\n"
                    "Submit these details to the ROVEX password-reset "
                    "confirmation API.\n\n"
                    "If you did not request this, ignore this email."
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )
        except Exception:
            pass

    return Response({
        "message": (
            "If an account exists with that email, "
            "password reset instructions have been sent."
        )
    }, status=status.HTTP_200_OK)


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([PasswordResetConfirmRateThrottle])
def password_reset_confirm(request):
    serializer = PasswordResetConfirmSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )

    data = serializer.validated_data

    try:
        user_id = force_str(urlsafe_base64_decode(data["uid"]))
        user = User.objects.get(pk=user_id, is_active=True)
    except (ValueError, TypeError, OverflowError, User.DoesNotExist):
        return Response(
            {"error": "Invalid or expired reset link."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    token_generator = PasswordResetTokenGenerator()

    if not token_generator.check_token(user, data["token"]):
        return Response(
            {"error": "Invalid or expired reset link."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user.set_password(data["new_password"])
    user.save(update_fields=["password"])

    # Invalidate existing DRF authentication tokens.
    Token.objects.filter(user=user).delete()

    return Response({
        "status": "success",
        "message": "Password reset successful. Please log in again."
    }, status=status.HTTP_200_OK)


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([ResendVerificationRateThrottle])

def resend_verification(request):
    email = request.data.get("email", "").strip()

    generic_response = {
        "message": (
            "If an unverified account exists with that email, "
            "a verification link has been sent."
        )
    }

    if not email:
        return Response(
            {"email": ["This field is required."]},
            status=status.HTTP_400_BAD_REQUEST,
        )

    users = User.objects.filter(
        email__iexact=email,
        is_active=True,
        email_verified=False,
    )

    frontend_url = getattr(settings, "FRONTEND_URL", "http://localhost:5173").rstrip("/")

    for user in users:
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = email_verification_token.make_token(user)
        verification_url = f"{frontend_url}/verify-email?uid={uid}&token={token}"

        try:
            send_verification_email(user, verification_url)
        except Exception:
            logger.exception("ROVEX resend verification email failed")

    return Response(generic_response, status=status.HTTP_200_OK)

class MyProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get_user_profile(self, user):
        if user.account_type == "student":
            profile, _ = StudentProfile.objects.get_or_create(
                user=user
            )
            return profile, StudentProfileSerializer

        if user.account_type == "professional":
            profile, _ = ProfessionalProfile.objects.get_or_create(
                user=user
            )
            return profile, ProfessionalProfileSerializer

        return None, None

    def get(self, request):
        user = request.user

        profile, serializer_class = self.get_user_profile(user)

        if profile is None:
            return Response(
                {"error": "Invalid account type. Please contact support."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        data = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "account_type": user.account_type,
            "is_staff": user.is_staff,
            "profile": serializer_class(profile).data,
        }

        return Response(data)

    def patch(self, request):
        user = request.user

        profile, serializer_class = self.get_user_profile(user)

        if profile is None:
            return Response(
                {"error": "Invalid account type. Please contact support."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Protected fields that ordinary users must never modify.
        _PROTECTED_USER_FIELDS = {
            "is_staff", "is_superuser", "is_active",
            "groups", "user_permissions",
        }

        user_update_fields = []
        if "first_name" in request.data:
            user.first_name = request.data["first_name"]
            user_update_fields.append("first_name")
        if "last_name" in request.data:
            user.last_name = request.data["last_name"]
            user_update_fields.append("last_name")

        # Silently ignore any attempt to set protected fields; never raise an
        # error (to avoid leaking field names), just refuse to apply them.
        if user_update_fields:
            user.save(update_fields=user_update_fields)

        serializer = serializer_class(
            profile,
            data=request.data,
            partial=True,
        )

        if serializer.is_valid():
            serializer.save()

            return Response({
                "message": "Profile updated successfully.",
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "account_type": user.account_type,
                "is_staff": user.is_staff,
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
            "owner", "team"
        ).prefetch_related(
            "team__members"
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
    queryset = Project.objects.select_related("owner", "team").prefetch_related("team__members")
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
        application = serializer.save(applicant=self.request.user)

        create_notification(
            recipient=application.project.owner,
            actor=self.request.user,
            notification_type="project_application",
            title="New Project Application",
            message="Someone has applied to your project. Check the application to review it.",
            target_url="/my-workspace/",
        )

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

    def perform_update(self, serializer):
        application = self.get_object()
        previous_status = application.status

        updated_application = serializer.save()
        new_status = updated_application.status

        if previous_status != new_status:
            if new_status == "accepted":
                create_notification(
                    recipient=updated_application.applicant,
                    actor=self.request.user,
                    notification_type="application_update",
                    title="Application Accepted!",
                    message="Your project application has been accepted. You can now continue with the project team.",
                    target_url="/my-workspace/",
                )

            elif new_status == "rejected":
                create_notification(
                    recipient=updated_application.applicant,
                    actor=self.request.user,
                    notification_type="application_update",
                    title="Application Update",
                    message="Your project application was not accepted this time.",
                    target_url="/my-workspace/",
                )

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


class MyProjectApplicationsView(generics.ListAPIView):
    serializer_class = ProjectApplicationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ProjectApplication.objects.filter(
            applicant=self.request.user
        ).select_related(
            "project", "applicant"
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

        def list(self, request, *args, **kwargs):
            cached_data = cache.get("all_skills_list")
            if cached_data is not None:
                return Response(cached_data)
            response = super().list(request, *args, **kwargs)
            if response.status_code == 200:
                cache.set("all_skills_list", response.data, 60)
            return response

        def perform_create(self, serializer):
            super().perform_create(serializer)
            cache.delete("all_skills_list")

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
        ).select_related("skill").order_by("pk")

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
        ).prefetch_related("required_skills__skill").order_by("id")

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

        if verification.documents.count() >= 5:
            raise serializers.ValidationError(
                {"verification": "A maximum of 5 documents is allowed per verification."}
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


# ==========================================
# EVENT APIs
# ==========================================

class EventListView(generics.ListAPIView):
    serializer_class = EventSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = Event.objects.select_related(
            "organizer_verification",
            "organizer_verification__organizer",
        ).order_by("-created_at")

        event_status = self.request.query_params.get("status")
        search = self.request.query_params.get("search")

        if event_status:
            queryset = queryset.filter(status=event_status)

        if search:
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(description__icontains=search)
                | Q(organizer_verification__club_name__icontains=search)
            )

        return queryset


class EventDetailView(generics.RetrieveAPIView):
    serializer_class = EventSerializer
    permission_classes = [AllowAny]

    queryset = Event.objects.select_related(
        "organizer_verification",
        "organizer_verification__organizer",
    )


class EventCreateView(generics.CreateAPIView):
    serializer_class = EventSerializer
    permission_classes = [IsAuthenticated]

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        if request.user.account_type != "professional":
            raise PermissionDenied(
                "Only Professionals can create events."
            )

    def perform_create(self, serializer):
        user = self.request.user

        if user.account_type != "professional":
            raise PermissionDenied(
                "Only Professionals can create events."
            )

        verification_id = self.request.data.get(
            "organizer_verification"
        )

        verification = get_object_or_404(
            ClubOrganizerVerification,
            id=verification_id,
            organizer=user,
            status="approved",
        )

        serializer.save(organizer_verification=verification)


class EventUpdateDeleteView(
    generics.RetrieveUpdateDestroyAPIView
):
    serializer_class = EventSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Event.objects.filter(
            organizer_verification__organizer=self.request.user,
            organizer_verification__status="approved",
        )

# ==========================================
# EVENT REGISTRATION APIs
# ==========================================

class EventRegisterView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, event_id):
        event = get_object_or_404(
            Event.objects.select_for_update(),
            id=event_id,
        )

        if event.status != "upcoming":
            return Response(
                {"error": "This event is not accepting registrations."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if (
            event.registration_deadline
            and timezone.now() > event.registration_deadline
        ):
            return Response(
                {"error": "The registration deadline has passed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        registration, created = EventRegistration.objects.get_or_create(
            event=event,
            user=request.user,
            defaults={"status": "registered"},
        )

        if not created:
            if registration.status == "registered":
                return Response(
                    {"error": "You are already registered for this event."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            registration.status = "registered"
            registration.registered_at = timezone.now()
            registration.save(
                update_fields=["status", "registered_at"]
            )

        return Response(
            {
                "message": "Successfully registered for the event.",
                "registration": EventRegistrationSerializer(
                    registration
                ).data,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class MyEventRegistrationsView(generics.ListAPIView):
    serializer_class = EventRegistrationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return EventRegistration.objects.filter(
            user=self.request.user
        ).select_related("event", "user").order_by("-registered_at")


class EventRegistrationsView(generics.ListAPIView):
    serializer_class = EventRegistrationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        event = get_object_or_404(
            Event,
            id=self.kwargs["event_id"],
        )

        if event.organizer_verification.organizer_id != self.request.user.id:
            raise PermissionDenied(
                "Only the event organizer can view registrations."
            )

        return EventRegistration.objects.filter(
            event=event,
            status="registered",
        ).select_related("user", "event").order_by("-registered_at")


class EventRegistrationCancelView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, registration_id):
        registration = get_object_or_404(
            EventRegistration,
            id=registration_id,
            user=request.user,
        )

        if registration.status == "cancelled":
            return Response(
                {"error": "This registration is already cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        registration.status = "cancelled"
        registration.save(update_fields=["status"])

        return Response({
            "message": "Event registration cancelled successfully."
        })

# ==========================================
# HACKATHON CRUD APIs
# ==========================================

class HackathonListView(generics.ListAPIView):
    serializer_class = HackathonSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = Hackathon.objects.select_related(
            "organizer_verification",
            "organizer_verification__organizer",
        ).order_by("-created_at")

        hackathon_status = self.request.query_params.get("status")
        search = self.request.query_params.get("search")
        theme = self.request.query_params.get("theme")

        if hackathon_status:
            queryset = queryset.filter(status=hackathon_status)

        if search:
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(description__icontains=search)
                | Q(theme__icontains=search)
                | Q(organizer_verification__club_name__icontains=search)
            )

        if theme:
            queryset = queryset.filter(theme__icontains=theme)

        return queryset


class HackathonDetailView(generics.RetrieveAPIView):
    serializer_class = HackathonSerializer
    permission_classes = [AllowAny]

    queryset = Hackathon.objects.select_related(
        "organizer_verification",
        "organizer_verification__organizer",
    )


class HackathonCreateView(generics.CreateAPIView):
    serializer_class = HackathonSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        user = self.request.user

        if user.account_type != "professional":
            raise PermissionDenied(
                "Only Professionals can create hackathons."
            )

        verification_id = self.request.data.get(
            "organizer_verification"
        )

        verification = get_object_or_404(
            ClubOrganizerVerification,
            id=verification_id,
            organizer=user,
            status="approved",
        )

        serializer.save(organizer_verification=verification)


class HackathonUpdateDeleteView(
    generics.RetrieveUpdateDestroyAPIView
):
    serializer_class = HackathonSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Hackathon.objects.filter(
            organizer_verification__organizer=self.request.user,
            organizer_verification__status="approved",
        )

# =========================================================
# HACKATHON TEAM MANAGEMENT
# =========================================================

class HackathonTeamListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, hackathon_id):
        hackathon = get_object_or_404(Hackathon, pk=hackathon_id)

        teams = (
            HackathonTeam.objects
            .filter(hackathon=hackathon)
            .select_related("created_by")
            .prefetch_related("members__user")
        )

        serializer = HackathonTeamSerializer(teams, many=True)
        return Response(serializer.data)

    @transaction.atomic
    def post(self, request, hackathon_id):
        hackathon = get_object_or_404(
            Hackathon.objects.select_for_update(),
            pk=hackathon_id,
        )

        now = timezone.now()

        if hackathon.status != "upcoming":
            return Response(
                {"error": "Teams can only be created for upcoming hackathons."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if (
            hackathon.registration_deadline
            and now > hackathon.registration_deadline
        ):
            return Response(
                {"error": "The registration deadline has passed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = HackathonTeamSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        team = serializer.save(
            hackathon=hackathon,
            created_by=request.user,
        )

        HackathonTeamMember.objects.create(
            team=team,
            user=request.user,
        )

        return Response(
            HackathonTeamSerializer(team).data,
            status=status.HTTP_201_CREATED,
        )


# ==========================================
# HACKATHON TEAM JOIN REQUESTS
# ==========================================

class HackathonTeamJoinRequestCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, team_id):
        team = get_object_or_404(
            HackathonTeam.objects.select_related("hackathon", "created_by"),
            pk=team_id,
        )

        if team.created_by_id == request.user.id:
            return Response(
                {"error": "You cannot request to join your own team."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if HackathonTeamMember.objects.filter(
            team=team, user=request.user
        ).exists():
            return Response(
                {"error": "You are already a member of this team."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        hackathon = team.hackathon
        if hackathon.status != "upcoming":
            return Response(
                {"error": "Join requests are only allowed for upcoming hackathons."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if (
            hackathon.registration_deadline
            and timezone.now() > hackathon.registration_deadline
        ):
            return Response(
                {"error": "The registration deadline has passed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = HackathonTeamJoinRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        join_request = HackathonTeamJoinRequest.objects.filter(
            team=team,
            applicant=request.user,
        ).first()

        if join_request:
            if join_request.status == "pending":
                return Response(
                    {"error": "You already have a pending request for this team."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if join_request.status == "accepted":
                return Response(
                    {"error": "Your request has already been accepted."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Allow an applicant to resubmit a previously rejected request.
            join_request.message = serializer.validated_data.get("message", "")
            join_request.status = "pending"
            join_request.reviewed_at = None
            join_request.save(
                update_fields=["message", "status", "reviewed_at"]
            )
        else:
            join_request = serializer.save(
                team=team,
                applicant=request.user,
            )

        return Response(
            HackathonTeamJoinRequestSerializer(join_request).data,
            status=status.HTTP_201_CREATED,
        )


class MyHackathonTeamJoinRequestsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        requests = (
            HackathonTeamJoinRequest.objects
            .filter(applicant=request.user)
            .select_related("team", "team__hackathon")
            .order_by("-created_at")
        )

        serializer = HackathonTeamJoinRequestSerializer(
            requests, many=True
        )
        return Response(serializer.data)


class HackathonTeamJoinRequestListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, team_id):
        team = get_object_or_404(HackathonTeam, pk=team_id)

        if team.created_by_id != request.user.id:
            return Response(
                {"error": "Only the team creator can view join requests."},
                status=status.HTTP_403_FORBIDDEN,
            )

        requests = (
            HackathonTeamJoinRequest.objects
            .filter(team=team)
            .select_related("applicant")
            .order_by("-created_at")
        )

        serializer = HackathonTeamJoinRequestSerializer(
            requests, many=True
        )
        return Response(serializer.data)


class HackathonTeamJoinRequestReviewView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def patch(self, request, request_id):
        new_status = request.data.get("status")

        if new_status not in ["accepted", "rejected"]:
            return Response(
                {"error": "Status must be accepted or rejected."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        join_request = get_object_or_404(
            HackathonTeamJoinRequest.objects.select_for_update()
            .select_related("team", "team__hackathon"),
            pk=request_id,
        )

        team = HackathonTeam.objects.select_for_update().get(
            pk=join_request.team_id
        )

        if team.created_by_id != request.user.id:
            return Response(
                {"error": "Only the team creator can review requests."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if join_request.status != "pending":
            return Response(
                {"error": "This request has already been reviewed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if new_status == "accepted":
            hackathon = team.hackathon

            if hackathon.status != "upcoming":
                return Response(
                    {"error": "This hackathon is no longer accepting members."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if (
                hackathon.registration_deadline
                and timezone.now() > hackathon.registration_deadline
            ):
                return Response(
                    {"error": "The registration deadline has passed."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            member_count = HackathonTeamMember.objects.filter(
                team=team
            ).count()

            if member_count >= hackathon.max_team_size:
                return Response(
                    {"error": "This team has reached its maximum size."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            HackathonTeamMember.objects.get_or_create(
                team=team,
                user=join_request.applicant,
            )

        join_request.status = new_status
        join_request.reviewed_at = timezone.now()
        join_request.save(update_fields=["status", "reviewed_at"])

        return Response(
            HackathonTeamJoinRequestSerializer(join_request).data,
            status=status.HTTP_200_OK,
        )


class HackathonTeamJoinRequestWithdrawView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, request_id):
        join_request = get_object_or_404(
            HackathonTeamJoinRequest,
            pk=request_id,
            applicant=request.user,
        )

        if join_request.status != "pending":
            return Response(
                {"error": "Only pending requests can be withdrawn."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        join_request.delete()

        return Response(
            {"message": "Join request withdrawn successfully."},
            status=status.HTTP_200_OK,
        )


# ==========================================
# HACKATHON INDIVIDUAL REGISTRATION
# ==========================================

class HackathonIndividualRegisterView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, hackathon_id):
        hackathon = get_object_or_404(
            Hackathon.objects.select_for_update(),
            pk=hackathon_id,
        )

        if hackathon.status != "upcoming":
            return Response(
                {"error": "Registration is only available for upcoming hackathons."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if (
            hackathon.registration_deadline
            and timezone.now() > hackathon.registration_deadline
        ):
            return Response(
                {"error": "The registration deadline has passed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if HackathonRegistration.objects.filter(
            hackathon=hackathon,
            user=request.user,
            status="registered",
        ).exists():
            return Response(
                {"error": "You are already registered individually."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if HackathonRegistration.objects.filter(
            hackathon=hackathon,
            team__members__user=request.user,
            status="registered",
        ).exists():
            return Response(
                {"error": "You are already registered through a team."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        registration = HackathonRegistration.objects.create(
            hackathon=hackathon,
            user=request.user,
        )

        return Response(
            HackathonRegistrationSerializer(registration).data,
            status=status.HTTP_201_CREATED,
        )


class MyHackathonRegistrationsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.id

        registrations = (
            HackathonRegistration.objects
            .filter(
                Q(user_id=user_id)
                | Q(team__created_by_id=user_id)
                | Q(team__members__user_id=user_id)
            )
            .select_related("hackathon", "team", "user")
            .distinct()
            .order_by("-registered_at")
        )

        serializer = HackathonRegistrationSerializer(
            registrations,
            many=True,
        )

        return Response(serializer.data)


class HackathonIndividualRegistrationCancelView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, registration_id):
        registration = get_object_or_404(
            HackathonRegistration.objects.select_for_update(),
            pk=registration_id,
            user=request.user,
        )

        if registration.status == "cancelled":
            return Response(
                {"error": "Registration is already cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        registration.status = "cancelled"
        registration.save(update_fields=["status"])

        return Response(
            HackathonRegistrationSerializer(registration).data,
            status=status.HTTP_200_OK,
        )


class HackathonTeamDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, team_id):
        team = get_object_or_404(
            HackathonTeam.objects
            .select_related("hackathon", "created_by")
            .prefetch_related("members__user"),
            pk=team_id,
        )

        serializer = HackathonTeamSerializer(team)
        return Response(serializer.data)


class HackathonMyTeamView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        hackathon_id = (
            kwargs.get("hackathon_id")
            or kwargs.get("id")
            or kwargs.get("pk")
        )
        team = HackathonTeam.objects.filter(
            hackathon_id=hackathon_id,
            members__user=request.user,
        ).distinct().first()

        if not team:
            return Response(
                {"detail": "You do not belong to a team for this hackathon."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = HackathonTeamSerializer(team)
        return Response(serializer.data, status=status.HTTP_200_OK)


# ==========================================
# HACKATHON TEAM REGISTRATION
# ==========================================

class HackathonTeamRegistrationView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, team_id):
        team = get_object_or_404(
            HackathonTeam.objects.select_for_update().select_related("hackathon"),
            pk=team_id,
        )

        hackathon = team.hackathon

        if team.created_by_id != request.user.id:
            return Response(
                {"error": "Only the team creator can register this team."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if hackathon.status != "upcoming":
            return Response(
                {"error": "Registration is only available for upcoming hackathons."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if hackathon.registration_deadline and timezone.now() > hackathon.registration_deadline:
            return Response(
                {"error": "The registration deadline has passed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        member_count = team.members.count()

        if not hackathon.min_team_size <= member_count <= hackathon.max_team_size:
            return Response(
                {"error": "Team size does not meet the hackathon requirements."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        registration, created = HackathonRegistration.objects.get_or_create(
            hackathon=hackathon,
            team=team,
            defaults={"status": "registered"},
        )

        if not created:
            if registration.status == "registered":
                return Response(
                    {"error": "This team is already registered."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            registration.status = "registered"
            registration.registered_at = timezone.now()
            registration.save(update_fields=["status", "registered_at"])

        return Response(
            HackathonRegistrationSerializer(registration).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )
    # HACKATHON TEAM MEMBER MANAGEMENT

def cancel_registration_if_team_below_minimum(team):
    """Cancel active registration if the team no longer meets minimum size."""
    member_count = team.members.count()

    if member_count < team.hackathon.min_team_size:
        HackathonRegistration.objects.filter(
            team=team,
            status="registered",
        ).update(status="cancelled")


class HackathonTeamLeaveView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, team_id):
        with transaction.atomic():
            team = get_object_or_404(
                HackathonTeam.objects.select_for_update().select_related(
                    "hackathon"
                ),
                pk=team_id,
            )

            if team.created_by_id == request.user.id:
                return Response(
                    {"error": "The team creator cannot leave their own team."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            hackathon = team.hackathon

            if hackathon.status != "upcoming":
                return Response(
                    {"error": "You cannot leave after the hackathon has started."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if (
                hackathon.registration_deadline
                and timezone.now() > hackathon.registration_deadline
            ):
                return Response(
                    {"error": "The registration deadline has passed."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            membership = HackathonTeamMember.objects.filter(
                team=team,
                user=request.user,
            ).first()

            if not membership:
                return Response(
                    {"error": "You are not a member of this team."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            membership.delete()

            cancel_registration_if_team_below_minimum(team)

        return Response(
            {"message": "You have successfully left the team."},
            status=status.HTTP_200_OK,
        )


class HackathonTeamRemoveMemberView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, team_id, user_id):
        with transaction.atomic():
            team = get_object_or_404(
                HackathonTeam.objects.select_for_update().select_related(
                    "hackathon"
                ),
                pk=team_id,
            )

            if team.created_by_id != request.user.id:
                return Response(
                    {"error": "Only the team creator can remove members."},
                    status=status.HTTP_403_FORBIDDEN,
                )

            if user_id == team.created_by_id:
                return Response(
                    {"error": "The team creator cannot remove themselves."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            hackathon = team.hackathon

            if hackathon.status != "upcoming":
                return Response(
                    {"error": "Members cannot be removed after the hackathon starts."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if (
                hackathon.registration_deadline
                and timezone.now() > hackathon.registration_deadline
            ):
                return Response(
                    {"error": "The registration deadline has passed."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            membership = HackathonTeamMember.objects.filter(
                team=team,
                user_id=user_id,
            ).first()

            if not membership:
                return Response(
                    {"error": "This user is not a member of the team."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            membership.delete()

            cancel_registration_if_team_below_minimum(team)

        return Response(
            {"message": "Team member removed successfully."},
            status=status.HTTP_200_OK,
        )

# ==========================================
# HACKATHON ORGANIZER REGISTRATION MANAGEMENT
# ==========================================

class HackathonOrganizerRegistrationsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, hackathon_id):
        hackathon = get_object_or_404(
            Hackathon.objects.select_related(
                "organizer_verification",
            ),
            pk=hackathon_id,
        )

        if hackathon.organizer_verification.organizer_id != request.user.id:
            return Response(
                {"error": "You are not authorized to view these registrations."},
                status=status.HTTP_403_FORBIDDEN,
            )

        registrations = (
            HackathonRegistration.objects
            .filter(
                hackathon=hackathon,
                status="registered",
            )
            .select_related(
                "hackathon",
                "user",
                "team",
            )
            .prefetch_related(
                "team__members__user",
            )
            .order_by("-registered_at")
        )

        serializer = HackathonOrganizerRegistrationSerializer(
            registrations,
            many=True,
        )

        return Response(serializer.data)

# ==========================================
# NOTIFICATION APIs
# ==========================================

class NotificationListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        notifications = Notification.objects.filter(
            recipient=request.user
        ).order_by("-created_at")[:50]

        serializer = NotificationSerializer(
            notifications,
            many=True,
        )

        return Response(serializer.data, status=status.HTTP_200_OK)


class NotificationUnreadCountView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        count = Notification.objects.filter(
            recipient=request.user,
            is_read=False,
        ).count()

        return Response(
            {"unread_count": count},
            status=status.HTTP_200_OK,
        )


class NotificationDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, notification_id):
        notification = get_object_or_404(
            Notification,
            pk=notification_id,
            recipient=request.user,
        )

        mark_notification_as_read(notification)

        return Response(
            {
                "message": "Notification marked as read.",
                "notification": NotificationSerializer(notification).data,
            },
            status=status.HTTP_200_OK,
        )

    def delete(self, request, notification_id):
        notification = get_object_or_404(
            Notification,
            pk=notification_id,
            recipient=request.user,
        )

        notification.delete()

        return Response(
            {"message": "Notification deleted successfully."},
            status=status.HTTP_200_OK,
        )