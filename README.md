# ROVEX

### Where Ambition Builds.

**Connect. Collaborate. Create.**

---

ROVEX is a student-first collaboration platform designed to connect students, developers, professionals, and project builders.

It helps people discover opportunities, build teams, collaborate on projects, participate in events and hackathons, and gain practical experience.

Our goal is to turn individual ambition into meaningful collaboration and real-world outcomes.

---

# About ROVEX

Finding the right people to work with, discovering opportunities, and gaining practical experience can be challenging for students and aspiring developers.

ROVEX brings these opportunities together in one collaborative ecosystem.

Whether someone is looking for teammates for a hackathon, searching for contributors to a project, learning new technologies through collaboration, or exploring professional opportunities, ROVEX provides a space to connect and build.

---

# Our Vision

To create a collaborative ecosystem where students and professionals connect through ideas, skills, projects, and opportunities.

## Core Objectives

- Connect students with people who share similar interests and goals.
- Help users discover and participate in projects and hackathons.
- Enable individuals to create projects and build collaborative teams.
- Provide opportunities to learn through practical contribution.
- Help users develop experience and strengthen their portfolios.
- Connect students with professionals and industry opportunities.
- Provide dedicated Student and Professional profiles to showcase education, skills, experience, and career information.

---

# Key Features

## 01. User Profiles

Create personalized Student and Professional profiles showcasing education, skills, interests, and experience.

## 02. Project Discovery

Explore projects based on technologies, descriptions, required skills, and learning opportunities.

## 03. Project Creation and Management

Create projects, define required team size, specify technologies, manage project details, and track project status.

## 04. Project Applications

Apply for available project roles, submit application messages, and track application status.

## 05. Application Management

Project owners can review applications and accept or reject applicants.

## 06. Team Collaboration

Create teams, manage members, discover teammates, and organize collaboration around shared goals.

## 07. Events and Hackathons

Discover events and hackathons, register for participation, form teams, and explore opportunities to contribute.

## 08. Organizer Verification

Support an approval-based organizer verification workflow for authorized clubs and event organizers.

## 09. My Workspace

A centralized space for managing created projects, applications, teams, and ongoing activities.

## 10. Professional Opportunities

Connect students with experienced developers, professionals, and potential collaborators.

---

# Technology Stack

ROVEX follows a shared backend architecture designed to support both web and mobile applications.

## Web Application — Current Development

| Technology | Purpose |
|---|---|
| React.js | Web frontend |
| JavaScript | Frontend programming |
| Python | Backend programming |
| Django | Backend framework |
| Django REST Framework | REST API development |
| Supabase PostgreSQL | Hosted relational database |

## Mobile Application — Planned

| Technology | Purpose |
|---|---|
| Flutter | Cross-platform mobile frontend |
| Dart | Mobile application programming |
| Django REST Framework | Shared backend APIs |
| Supabase PostgreSQL | Shared database |

**Architecture principle:** The React web application and future Flutter mobile application will communicate with the same Django REST API and use the same PostgreSQL database.

---

# System Architecture

```text
                  ROVEX PLATFORM
                        |
           +------------+------------+
           |                         |
      React.js Web              Flutter Mobile
      Application                  (Planned)
           |                         |
           +------------+------------+
                        |
                    REST APIs
                        |
              Django REST Framework
                        |
                 Django Backend
                        |
               Supabase PostgreSQL
```

This architecture keeps business logic centralized in the Django backend while allowing multiple frontend applications to use the same APIs.

---

# Backend Architecture

The backend is built using Django and Django REST Framework, with a custom user model and separate application modules.

### Core Backend Modules

| Module | Responsibilities |
|---|---|
| Authentication | Registration, login, logout, password reset |
| Profiles | Student and Professional profiles |
| Projects | Project creation, discovery, updates, and deletion |
| Applications | Project application and application management |
| Teams | Team creation and member management |
| Skills & Roles | Skills catalogue, user skills, project roles |
| Events | Event management and registration |
| Hackathons | Hackathon registration and team management |
| Organizer Verification | Club organizer verification and approval workflow |

---

# Project Structure

```text
ROVEX/
│
├── backend_main/
│   │
│   ├── api/
│   │   ├── migrations/
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── project_serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   ├── config/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── asgi.py
│   │   └── wsgi.py
│   │
│   └── manage.py
│
├── frontend/              # React application
├── mobile/                # Planned Flutter application
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

The repository structure will evolve as development progresses.


---

# Development Roadmap

ROVEX is being developed in structured phases to maintain a scalable and maintainable architecture.

## Phase 01 — Foundation & Backend Development

- [x] Django backend initialization and configuration
- [x] Django REST Framework integration
- [x] Supabase PostgreSQL connection
- [x] Custom User model
- [x] Student and Professional account types
- [x] User registration and login APIs
- [x] Token-based authentication
- [x] Profile management APIs
- [x] Project creation and discovery APIs
- [x] Project search and filtering
- [x] Project application workflows

## Phase 02 — Collaboration & Opportunity Management

- [x] Project team management
- [x] User skills management
- [x] Project roles and skill requirements
- [x] Event management and registration
- [x] Hackathon management and registration
- [x] Hackathon team management
- [x] Team member operations
- [x] Club organizer verification
- [x] Organizer registration management
- [x] Logout API
- [x] Password reset APIs

## Phase 03 — Authentication & Backend Hardening

- [ ] Email verification
- [ ] Google authentication
- [ ] Authentication security improvements
- [ ] API permission and ownership audit
- [ ] Complete backend regression testing

## Phase 04 — Web Application Development

- [ ] React.js frontend setup and integration
- [ ] Responsive user interface
- [ ] Authentication and profile screens
- [ ] Project discovery and creation screens
- [ ] Application and team management interfaces
- [ ] Events and hackathons interfaces
- [ ] My Workspace integration

## Phase 05 — Integration, Optimization & Release

- [ ] Complete frontend and backend integration
- [ ] API validation and end-to-end testing
- [ ] Security and permission testing
- [ ] Database query optimization and indexing
- [ ] Redis caching
- [ ] Performance and load testing
- [ ] Initial deployment

## Phase 06 — Mobile Expansion

- [ ] Flutter mobile application development
- [ ] Integration with existing Django REST APIs
- [ ] Cross-platform functionality
- [ ] Expansion of collaboration and networking features

---

# Security & Development Practices

ROVEX follows security-conscious backend development practices.

- Environment variables are used for sensitive configuration.
- Secret keys and database credentials must remain private.
- Password hashing and verification are handled by Django.
- Token-based authentication protects authorized API endpoints.
- API permissions restrict operations to authorized users.
- Ownership-based access control protects project and collaboration resources.
- Organizer approval is handled through a controlled verification workflow.

Security checks and additional hardening will continue throughout development.

---

# Project Status

<details>
<summary><strong>Current Development Overview</strong></summary>

**Project stage:** Active backend development.

ROVEX has established its backend foundation and implemented major functionality across authentication, profiles, projects, applications, collaboration, events, hackathons, and organizer verification.

The next development stage focuses on completing authentication enhancements, auditing existing APIs, and preparing the backend for frontend integration.

The initial release is planned as a full-stack web application, followed by a Flutter-based mobile application using the same backend architecture.

</details>

---

## Notifications System

The backend notification system has been implemented using Django and Supabase PostgreSQL.

### Features

- Database-backed notifications for users.
- Notification categories for project applications, application updates, team requests, team updates, event updates, and hackathon updates.
- Retrieve all notifications for the authenticated user.
- Retrieve unread notification count.
- Mark individual notifications as read.
- Delete individual notifications.
- Prevent users from accessing other users' notifications.
- Prevent users from receiving notifications triggered by their own actions.
- Track notification creation and read timestamps.

### Notification Retention Policy

- Unread notifications are retained.
- Read notifications are eligible for deletion after 3 days.
- A Django management command is planned for scheduled cleanup.

### API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/notifications/` | List notifications |
| GET | `/api/notifications/unread-count/` | Get unread count |
| PATCH | `/api/notifications/<id>/` | Mark as read |
| DELETE | `/api/notifications/<id>/` | Delete notification |

### Backend Progress

- [x] Notification database model
- [x] Notification service
- [x] Notification serializer
- [x] Notification API views
- [x] Notification URL routing
- [x] Database migration
- [x] Django system check passed
- [ ] Scheduled notification cleanup
- [ ] Integrate notification triggers into application workflows
- [ ] Notification API testing

---

## Backend Bug Audit – 14 November 2026

Completed a review of the ROVEX backend and identified several issues requiring attention.

### Issues Identified

- Organizer verification ownership could be modified through API updates.
- Team IDs were not exposed clearly for frontend team joining.
- Duplicate hackathon participation and team registration scenarios needed stronger validation.
- Event and hackathon date and team-size validations were incomplete.
- Registration email validation needed improvement.
- Public project detail access required a visibility review.
- Accepted team applications could be incorrectly rejected.
- Additional security, upload validation, API throttling, and configuration improvements were identified.

### Next Steps

- Fix critical API security and permission issues.
- Improve team and hackathon registration validation.
- Strengthen serializer and input validation.
- Review configuration and upload security.
- Add and run tests for affected features.

**Status:** Audit completed. Bug fixes and testing are planned for the next development session.
### Deployment & Gunicorn Configuration

In production environments:
- When **Redis** is configured via `REDIS_URL`, throttle counters are shared across all Gunicorn worker processes.
- Without Redis (using the default local-memory cache fallback), Gunicorn should run with a single worker process and multi-threading to ensure throttle counters are not split across separate worker memories:
  ```bash
  gunicorn config.wsgi:application -w 1 --threads 8
  ```

---

# Author

**Naveed Mohd**

GitHub: [@naveedmohd0312](https://github.com/naveedmohd0312)

Repository: [ROVEX](https://github.com/naveedmohd0312/ROVEX)

---

# ROVEX

### Where Ambition Builds.

**Connect. Collaborate. Create.**