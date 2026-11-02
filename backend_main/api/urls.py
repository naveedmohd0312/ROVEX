from django.urls import path
from . import views
from .views import (
    ProjectCreateView,
    ProjectListView,
    ProjectDetailView,
    ProjectUpdateDeleteView,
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
]