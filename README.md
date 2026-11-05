# ROVEX

### Where Ambition Builds. 

## Connect. Collaborate. Create.

**ROVEX** is a student-first collaboration platform designed to connect students, developers, professionals, and project builders. It helps people discover opportunities, build teams, collaborate on projects, participate in events, and gain practical experience.

Our goal is to turn individual ambition into meaningful collaboration and real-world outcomes.

## About Rovex.

Finding the right people to work with, discovering opportunities, and gaining practical experience can be challenging for students and aspiring developers.

ROVEX aims to bring these opportunities together in one platform.

Whether someone is looking for teammates for a hackathon, searching for contributors to a project, learning new technologies through collaboration, or exploring professional opportunities, Rovex provides a space to connect and build.

## Vision

To create a collaborative ecosystem where students and professionals can connect through ideas, skills, projects, and opportunities.

**Core Objectives**

1. Connect students with people who share similar interests and goals.
2. Help users discover and participate in projects and hackathons.
3. Enable individuals to create projects and build collaborative teams.
4. Provide opportunities to learn through practical contribution.
5. Help users develop experience and strengthen their portfolios.
6. Connect students with professionals and industry opportunities.
7. Separate Student and Professional profiles with details such as education, college, job title, company, and professional experience.

**Key Features**

**User Profiles**

Create profiles showcasing education, skills, interests, and experience.

**Project Discovery**

Explore projects based on technologies, descriptions, and learning opportunities.

**Project Creation and Management**

Create projects, define required team size, specify technologies, and manage project details and status.

**Project Applications**

Apply for available roles, submit application messages, and track application status.

**Application Management**

Project owners can view applications and accept or reject applicants.

**Team Collaboration**

Discover teammates, assign roles, and collaborate on projects.

**Events and Hackathons**

Discover events, hackathons, and participation opportunities.

**My Workspace**

Manage created projects, applications, tasks, and ongoing activities.

**Professional Opportunities**

Connect with experienced developers and professionals.

**Technology Stack**

**Web Application — Current Development**

| Technology | Purpose |
|---|---|
| React.js | Frontend development |
| JavaScript | Frontend programming |
| Python | Backend programming |
| Django | Backend framework |
| Django REST Framework | REST API development |
| Supabase PostgreSQL | Hosted relational database |

**Mobile Application — Planned**

| Technology | Purpose |
|---|---|
| Flutter | Cross-platform mobile frontend |
| Dart | Mobile application programming |
| Django REST Framework | Shared backend APIs |
| Supabase PostgreSQL | Shared database |

**Architecture:** The React web application and future Flutter mobile application will communicate with the same Django REST API and use the same PostgreSQL database.

**Project Architecture**

```text
                    ROVEX PLATFORM
                          |
              +-----------+-----------+
              |                       |
         React.js Web            Flutter Mobile
          Application               (Planned)
              |                       |
              +-----------+-----------+
                          |
                    REST APIs
                          |
                Django REST Framework
                          |
                    Django Backend
                          |
                 Supabase PostgreSQL
```

**Project Structure**

```text
ROVEX/
│
├── backend_main/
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
├── frontend/              Planned React application
├── mobile/                Planned Flutter application
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

The repository structure will evolve as the web and mobile applications are developed.

**Getting Started**

**Prerequisites**

Python, Node.js and npm, Git, Supabase account, and a code editor.

**1. Clone the Repository**

```bash
git clone https://github.com/naveedmohd0312/ROVEX.git
cd ROVEX
```

**2. Create and Activate a Python Virtual Environment**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**3. Install Backend Dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure Environment Variables**

Create a `.env` file in the project root using `.env.example` as a reference.

Add the required Django and Supabase database configuration locally.

**Never commit your `.env` file or expose secret keys and database credentials.**

**5. Run Database Migrations**

```bash
cd backend_main
python manage.py migrate
```

**6. Start the Django Development Server**

```bash
python manage.py runserver
```

The backend development server will be available at:

```text
http://127.0.0.1:8000/
```

**Development Roadmap**

**Phase 1 — Foundation and Backend Development**

- Django backend initialization and configuration.
- Django REST Framework integration.
- Supabase PostgreSQL database connection.
- Custom User model with Student and Professional account types.
- User registration, authentication, and profile APIs.
- Project creation, listing, details, updating, and deletion APIs.
- Project search and filtering.
- Project application submission and management.
- Application status tracking with owner-based permissions.

Core authentication, profile, project management, discovery, and application workflows have been implemented.

**Phase 2 — Core Collaboration Development**

- Team management and member operations.
- Project roles and skills management.
- Team invitations and collaboration workflows.
- My Workspace APIs.
- Task creation and assignment.
- Notifications and activity tracking.
- Events and hackathon management APIs.
- Extended user profiles and collaboration features.

**Phase 3 — Web Application Development**

- React.js frontend setup.
- Responsive user interface.
- Authentication and profile integration.
- Project discovery and creation screens.
- Application and team management interfaces.
- Events, hackathons, and My Workspace interfaces.
- Integration with Django REST APIs.

**Phase 4 — Integration, Testing and Release**

- Frontend and backend integration.
- API testing and validation.
- Security and permission testing.
- Performance improvements.
- Documentation and deployment.

**Phase 5 — Mobile Expansion**

- Flutter mobile application development.
- Integration with existing Django REST APIs.
- Cross-platform functionality.
- Expansion of collaboration and networking features.

**Security**

Environment variables are used for sensitive configuration.

Secret keys and database credentials must remain private.

Authentication is implemented using token-based authentication.

API permissions restrict project management and application operations to authorized users.

Password storage and verification are handled securely through Django's authentication system.

User data is accessed through authenticated backend APIs with ownership-based access control.

**Project Status**

**Currently in active backend development.**

ROVEX has completed its initial backend foundation, user authentication, profile management, project management, project discovery, and project application workflows.

The next development stage focuses on team management, roles and skills, workspace functionality, and task management.

The initial release is planned as a full-stack web application, followed by a Flutter-based mobile application using the same backend architecture.

### Latest Update — Roles & Skills (In Progress)

- Added Skill, UserSkill, ProjectRole and ProjectRoleSkill models.
- Created and applied database migrations for Roles & Skills.
- Implemented the shared Skills Catalogue API (`GET /api/skills/`).
- Added admin-restricted skill creation.
- Populated and tested the catalogue with 16 sample skills.
- Implemented and tested User Skills APIs (create, list, update and delete).
- Added duplicate skill prevention and user-specific access control.
- Implemented Project Roles CRUD APIs (create, list, retrieve, update and delete).
- Verified project-owner permissions and blocked unauthorized access.
- Successfully tested all Project Roles API operations.

**Next:** ProjectRoleSkill APIs for assigning, updating and removing role-specific skill requirements.

**Author**

**Naveed Mohd**

GitHub: [@naveedmohd0312](https://github.com/naveedmohd0312)

*ROVEX — Where Ambition Builds.*

**Connect. Collaborate. Create.**