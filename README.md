\# ROVEX



\### Where Ambition Builds.



\*\*Rovex\*\* is a student-first collaboration and opportunity platform designed to bring ambitious people together to build meaningful projects, discover opportunities, develop practical skills, and turn ideas into real-world impact.



Our goal is to create an ecosystem where students can find teammates, participate in hackathons, contribute to projects, gain experience, and connect with professionals and opportunities.



\---



\## Vision



To make collaboration and practical experience more accessible by connecting people, skills, projects, and opportunities in one place.



\## Core Objectives



\- Help students discover and join projects and hackathons.

\- Make it easier to find teammates with complementary skills.

\- Give students opportunities to gain practical experience.

\- Connect project creators with skilled contributors.

\- Help users build meaningful portfolios through real contributions.

\- Create pathways towards professional and career opportunities.



\## Technology Stack



| Layer | Technology |

|---|---|

| Mobile Application | Flutter |

| Programming Language | Dart |

| Backend | Python, Django |

| API Development | Django REST Framework |

| Database | Supabase PostgreSQL |

| Version Control | Git and GitHub |



\## Project Structure



```text

Rovex/

│

├── backend\_main/

│   ├── api/

│   ├── config/

│   └── manage.py

│

├── .env.example

├── .gitignore

├── requirements.txt

└── README.md

```



\*The structure will expand as the Flutter application and additional backend modules are developed.\*



\## Getting Started



\### Prerequisites



\- Python

\- Flutter SDK

\- Dart SDK

\- Git

\- Android Studio

\- Supabase project and PostgreSQL credentials



\### Backend Setup



1\. Clone the repository:



```bash

git clone <YOUR\_GITHUB\_REPOSITORY\_URL>

cd Rovex

```



2\. Create and activate a virtual environment:



```powershell

python -m venv .venv

.\\.venv\\Scripts\\Activate.ps1

```



3\. Install dependencies:



```bash

pip install -r requirements.txt

```



4\. Create a `.env` file in the project root using `.env.example` as a reference.



5\. Configure the required Django and Supabase environment variables.



6\. Run database migrations:



```bash

python backend\_main/manage.py migrate

```



7\. Start the Django development server:



```bash

python backend\_main/manage.py runserver

```



\## Development Progress



\### Backend Foundation



\- \[x] Django project setup

\- \[x] Django REST Framework integration

\- \[x] Custom user model foundation

\- \[x] Student and professional account types

\- \[x] Environment variable configuration

\- \[x] Supabase PostgreSQL connection

\- \[x] Initial database migration

\- \[x] API health-check endpoint

\- \[x] Git repository initialization



\### Core Platform Features — Planned



\- \[ ] User registration and authentication

\- \[ ] Student and professional profiles

\- \[ ] Project creation and discovery

\- \[ ] Team creation and collaboration

\- \[ ] Hackathon and event discovery

\- \[ ] Project applications and role management

\- \[ ] Notifications

\- \[ ] User portfolios and contribution tracking



\### Future Enhancements — Planned



\- \[ ] Learning and mentorship opportunities

\- \[ ] Intelligent project and team recommendations

\- \[ ] College-managed events and hackathons

\- \[ ] Professional networking and career opportunities



\## Security



\- Environment secrets are stored locally and excluded from version control.

\- `.env.example` provides placeholder configuration values.

\- Database credentials and Django secret keys must never be committed to GitHub.



\## Project Status



\*\*Currently in development.\*\*



Rovex is being built incrementally, starting with its backend foundation and expanding towards a complete mobile collaboration platform.



\---



\### ROVEX



\*\*Where Ambition Builds.\*\*



\*Connect. Collaborate. Create.\*

