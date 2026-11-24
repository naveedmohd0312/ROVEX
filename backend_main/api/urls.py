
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
    NotificationListView,
    NotificationUnreadCountView,
    NotificationDetailView,
)


urlpatterns = [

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

    # Events
    path("events/", views.EventListView.as_view(), name="event-list"),
    path("events/create/", views.EventCreateView.as_view(), name="event-create"),
    path("events/<int:pk>/", views.EventDetailView.as_view(), name="event-detail"),
    path("events/<int:pk>/manage/", views.EventUpdateDeleteView.as_view(), name="event-manage"),


    # Event Registrations
    path(
        "events/<int:event_id>/register/",
        views.EventRegisterView.as_view(),
        name="event-register",
    ),
    path(
        "events/my-registrations/",
        views.MyEventRegistrationsView.as_view(),
        name="my-event-registrations",
    ),
    path(
        "events/<int:event_id>/registrations/",
        views.EventRegistrationsView.as_view(),
        name="event-registrations",
    ),
    path(
        "event-registrations/<int:registration_id>/cancel/",
        views.EventRegistrationCancelView.as_view(),
        name="event-registration-cancel",
    ),


        # Hackathon APIs
    path(
        "hackathons/",
        views.HackathonListView.as_view(),
        name="hackathon-list",
    ),
    path(
        "hackathons/create/",
        views.HackathonCreateView.as_view(),
        name="hackathon-create",
    ),
    path(
        "hackathons/<int:pk>/",
        views.HackathonDetailView.as_view(),
        name="hackathon-detail",
    ),
    path(
        "hackathons/<int:pk>/manage/",
        views.HackathonUpdateDeleteView.as_view(),
        name="hackathon-manage",
    ),

    path(
        "hackathons/<int:hackathon_id>/teams/",
        views.HackathonTeamListCreateView.as_view(),
        name="hackathon-team-list-create",
    ),
    path(
        "hackathons/<int:hackathon_id>/my-team/",
        views.HackathonMyTeamView.as_view(),
        name="hackathon-my-team",
    ),

    path(
        "hackathon-teams/<int:team_id>/",
        views.HackathonTeamDetailView.as_view(),
        name="hackathon-team-detail",
    ),

    
# Hackathon Team Join Requests
    path(
        "hackathon-teams/<int:team_id>/join-requests/",
        views.HackathonTeamJoinRequestCreateView.as_view(),
        name="hackathon-team-join-request-create",
    ),
    path(
        "hackathon-teams/my-join-requests/",
        views.MyHackathonTeamJoinRequestsView.as_view(),
        name="my-hackathon-team-join-requests",
    ),
    path(
        "hackathon-teams/<int:team_id>/join-requests/list/",
        views.HackathonTeamJoinRequestListView.as_view(),
        name="hackathon-team-join-request-list",
    ),
    path(
        "hackathon-join-requests/<int:request_id>/review/",
        views.HackathonTeamJoinRequestReviewView.as_view(),
        name="hackathon-team-join-request-review",
    ),
    path(
        "hackathon-join-requests/<int:request_id>/withdraw/",
        views.HackathonTeamJoinRequestWithdrawView.as_view(),
        name="hackathon-team-join-request-withdraw",
    ),

    path(
        "hackathons/<int:hackathon_id>/register/individual/",
        views.HackathonIndividualRegisterView.as_view(),
        name="hackathon-individual-register",
    ),
    path(
        "hackathons/my-registrations/",
        views.MyHackathonRegistrationsView.as_view(),
        name="my-hackathon-registrations",
    ),
    path(
        "hackathon-registrations/<int:registration_id>/cancel/",
        views.HackathonIndividualRegistrationCancelView.as_view(),
        name="hackathon-individual-registration-cancel",
    ),

    path(
        "hackathon-teams/<int:team_id>/register/",
        views.HackathonTeamRegistrationView.as_view(),
        name="hackathon-team-register",
    ),

    path(
        "hackathons/<int:hackathon_id>/registrations/",
        views.HackathonOrganizerRegistrationsView.as_view(),
        name="hackathon-organizer-registrations",
    ),
    path(
        "hackathon-teams/<int:team_id>/leave/",
        views.HackathonTeamLeaveView.as_view(),
        name="hackathon-team-leave",
    ),
    path(
        "hackathon-teams/<int:team_id>/members/<int:user_id>/remove/",
        views.HackathonTeamRemoveMemberView.as_view(),
        name="hackathon-team-remove-member",
    ),
    

    path("health/", views.health_check, name="health_check"),

    
    path("auth/logout/", views.logout, name="logout"),


    path(
        "auth/password-reset/",
        views.password_reset_request,
        name="password_reset_request",
    ),
    path(
        "auth/password-reset/confirm/",
        views.password_reset_confirm,
        name="password_reset_confirm",
    ),
    path(
        "auth/verify-email/",
        views.verify_email,
        name="verify_email",
    ),
    path(
        "auth/resend-verification/",
        views.resend_verification,
        name="resend_verification",
    ),


        # Notifications
    path(
        "notifications/",
        NotificationListView.as_view(),
        name="notification_list",
    ),
    path(
        "notifications/unread-count/",
        NotificationUnreadCountView.as_view(),
        name="notification_unread_count",
    ),
    path(
        "notifications/<int:notification_id>/",
        NotificationDetailView.as_view(),
        name="notification_detail",
    ),

]