
from django.urls import path
from . import views

from .views import (
    ProjectCreateView,
    ProjectListView,
    ProjectDetailView,
    ProjectUpdateDeleteView,
    ProjectApplicationCreateView,
    ProjectOwnerApplicationsView,
    ProjectApplicationStatusView,
    MyProjectApplicationsView,
    TeamCreateView,
    MyTeamsView,
    TeamDetailView,
    TeamJoinView,
    TeamLeaveView,
    SkillListCreateView,
    MyClubVerificationsView,
    ClubOrganizerVerificationCreateView,
    OrganizerDocumentUploadView,
    AdminClubVerificationListView,
    AdminClubVerificationReviewView,
)


urlpatterns = [
    path("health/", views.health_check, name="health_check"),

    path("auth/register/", views.register, name="register"),
    path("auth/login/", views.login, name="login"),
    path(
        "auth/check-username/",
        views.check_username,
        name="check_username",
    ),

    path("profile/me/", views.MyProfileView.as_view(), name="my_profile"),

    # Projects
    path(
        "projects/create/",
        ProjectCreateView.as_view(),
        name="project_create",
    ),
    path(
        "projects/",
        ProjectListView.as_view(),
        name="project_list",
    ),
    path(
        "projects/<int:pk>/",
        ProjectDetailView.as_view(),
        name="project-detail",
    ),
    path(
        "projects/<int:pk>/manage/",
        ProjectUpdateDeleteView.as_view(),
        name="project-manage",
    ),
    path(
        "projects/apply/",
        ProjectApplicationCreateView.as_view(),
        name="project-apply",
    ),
    path(
        "projects/<int:pk>/applications/",
        ProjectOwnerApplicationsView.as_view(),
        name="project-applications",
    ),
    path(
        "applications/<int:pk>/status/",
        ProjectApplicationStatusView.as_view(),
        name="application-status",
    ),
    path(
        "applications/my/",
        MyProjectApplicationsView.as_view(),
        name="my-applications",
    ),

    # Team Management
    path(
        "projects/<int:project_id>/team/create/",
        TeamCreateView.as_view(),
        name="team-create",
    ),
    path(
        "teams/my/",
        MyTeamsView.as_view(),
        name="my-teams",
    ),
    path(
        "teams/<int:pk>/",
        TeamDetailView.as_view(),
        name="team-detail",
    ),
    path(
        "teams/<int:team_id>/join/",
        TeamJoinView.as_view(),
        name="team-join",
    ),
    path(
        "teams/<int:team_id>/leave/",
        TeamLeaveView.as_view(),
        name="team-leave",
    ),
    path(
        "skills/",
        SkillListCreateView.as_view(),
         name="skill-list-create"),

        # User Skills
    path(
        "my-skills/",
        views.UserSkillListCreateView.as_view(),
        name="my-skills",
    ),
    path(
        "my-skills/<int:pk>/",
        views.UserSkillDetailView.as_view(),
        name="my-skill-detail",
    ),

    # Project Roles
    path(
        "projects/<int:project_id>/roles/",
        views.ProjectRoleListCreateView.as_view(),
        name="project-role-list-create",
    ),
    path(
        "project-roles/<int:pk>/",
        views.ProjectRoleDetailView.as_view(),
        name="project-role-detail",
    ),
    # Project Role Skills
    path(
        "project-roles/<int:role_id>/skills/",
        views.ProjectRoleSkillListCreateView.as_view(),
        name="project-role-skill-list-create",
    ),
    path(
        "project-role-skills/<int:pk>/",
        views.ProjectRoleSkillDetailView.as_view(),
        name="project-role-skill-detail",
    ),
    path(
        "my-club-verifications/",
         MyClubVerificationsView.as_view(),
          name="my-club-verifications"
    ),

    path("club-verifications/", ClubOrganizerVerificationCreateView.as_view(), name="club-verification-create"),
    path("organizer-documents/", OrganizerDocumentUploadView.as_view(), name="organizer-document-upload"),
    path("admin/club-verifications/", AdminClubVerificationListView.as_view(), name="admin-club-verifications"),
    path("admin/club-verifications/<int:pk>/review/", AdminClubVerificationReviewView.as_view(), name="admin-club-verification-review"),


]
