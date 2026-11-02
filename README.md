# ROVEX
### Where Ambition Builds.
*Connect. Collaborate. Create.*

**ROVEX** is a student-first collaboration platform designed to connect students, developers, professionals, and project builders. It helps people discover opportunities, build teams, collaborate on projects, participate in events, and gain practical experience.

Our goal is to turn individual ambition into meaningful collaboration and real-world outcomes.

---

## About Rovex

Finding the right people to work with, discovering opportunities, and gaining practical experience can be challenging for students and aspiring developers.

ROVEX aims to bring these opportunities together in one platform.

Whether someone is looking for teammates for a hackathon, searching for contributors to a project, learning new technologies through collaboration, or exploring professional opportunities, Rovex provides a space to connect and build.

## Vision

To create a collaborative ecosystem where students and professionals can connect through ideas, skills, projects, and opportunities.

## Core Objectives

1. Connect students with people who share similar interests and goals.
2. Help users discover and participate in projects and hackathons.
3. Enable individuals to create projects and build collaborative teams.
4. Provide opportunities to learn through practical contribution.
5. Help users develop experience and strengthen their portfolios.
6. Connect students with professionals and industry opportunities.
7. Separate Student and Professional profiles with details such as education, college, job title, company, and professional experience.

---

## Key Features

**User Profiles**

Create profiles showcasing skills, interests, and experience.

**Project Discovery**

Explore projects based on technologies, skills, and interests.

**Project Creation**

Create projects and define required roles and skills.

**Team Collaboration**

Discover teammates and collaborate on projects.

**Project Applications**

Apply for available roles and contribute to projects.

**Events and Hackathons**

Discover events, hackathons, and participation opportunities.

**My Workspace**

Manage created projects, applications, and ongoing activities.

**Professional Opportunities**

Connect with experienced developers and professionals.

---

## Technology Stack

### Web Application — Current Development

| Technology | Purpose |
|---|---|
| React.js | Frontend development |
| JavaScript | Frontend programming |
| Python | Backend programming |
| Django | Backend framework |
| Django REST Framework | REST API development |
| Supabase PostgreSQL | Database |

### Mobile Application — Planned

| Technology | Purpose |
|---|---|
| Flutter | Cross-platform mobile frontend |
| Dart | Mobile application programming |
| Django REST Framework | Shared backend APIs |
| Supabase PostgreSQL | Shared database |

**Architecture:** The React web application and future Flutter mobile application will communicate with the same Django REST API and use the same PostgreSQL database.

---

## Project Architecture

```text
                    ROVEX PLATFORM
                          |
              +-----------+-----------+
              |                       |
         React.js Web            Flutter Mobile
          Application              (Planned)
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

---

## Project Structure

```text
ROVEX/
│
├── backend_main/
│   ├── api/
│   ├── config/
│   └── manage.py
│
├── frontend/              # Planned React application
│
├── mobile/                # Planned Flutter application
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

The repository structure will evolve as the web and mobile applications are developed.

---

## Getting Started

### Prerequisites

Python, Node.js and npm, Git, Supabase account, and a code editor.

### 1. Clone the Repository

```bash
git clone https://github.com/naveedmohd0312/ROVEX.git
cd ROVEX
```

### 2. Create and Activate a Python Virtual Environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Backend Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

Add the required Django and Supabase database configuration locally.

**Never commit your `.env` file or expose secret keys and database credentials.**

### 5. Run Database Migrations

```bash
cd backend_main
python manage.py migrate
```

### 6. Start the Django Development Server

```bash
python manage.py runserver
```

The backend development server will be available at:

```text
http://127.0.0.1:8000/
```

---

## Development Roadmap

### Phase 1 — Foundation

Git repository initialization, Django backend setup, Django REST Framework configuration, Supabase PostgreSQL connection, and custom user model have been completed.

The next step is establishing the core API architecture.

### Phase 2 — Web Application

React.js frontend setup, responsive user interface, authentication, user profiles, project creation and discovery, team management, project applications, events, hackathons, and My Workspace.

### Phase 3 — Integration and Release

React frontend integration with Django APIs, application testing, documentation, and web application deployment.

### Phase 4 — Mobile Expansion

Flutter mobile application development, integration with existing Django APIs, and expansion of collaboration and networking features.

---

## Security

Environment variables are used for sensitive configuration.

Secret keys and database credentials must remain private.

Authentication and API permissions will be implemented as part of backend development.

User data will be handled through the application's backend.

---

## Project Status

**Currently in development.**

ROVEX is being developed initially as a full-stack web application. A Flutter-based mobile application is planned to extend the same platform using the existing backend architecture.

---

## Author

**Naveed Mohd**

GitHub: [@naveedmohd0312](https://github.com/naveedmohd0312)

---

*ROVEX — Where Ambition Builds.*

**Connect. Collaborate. Create.**