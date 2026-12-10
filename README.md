# Hiring Pipeline Management System

A full-stack recruitment management application designed to streamline the hiring process. It provides separate workflows for recruiters and interviewers, application pipeline tracking, interview management, feedback collection, dashboard analytics, and stalled-application alerts.

## Live Demo

| Resource | Link |
|---|---|
| Live Application | [Open Hiring Pipeline](https://hiring-pipeline-management-system-dpo6nmlmz-hassan-20f1.vercel.app/) |
| GitHub Repository | [View Source Code](https://github.com/Hassara17/hiring-pipeline-management-system) |
| Backend API | [Render API](https://hiring-pipeline-api-fyxm.onrender.com) |
| API Documentation | [FastAPI Swagger UI](https://hiring-pipeline-api-fyxm.onrender.com/docs) |
| Backend Health Check | [Health Endpoint](https://hiring-pipeline-api-fyxm.onrender.com/health) |

> **Hosting note:** The backend uses Render's free hosting tier. After a period of inactivity, the first request may take additional time while the service starts.

## Overview

The Hiring Pipeline Management System helps recruiters manage job openings and candidates throughout the recruitment lifecycle. It also enables interviewers to access assigned applications, participate in interviews, and submit feedback.

The system uses a React frontend, FastAPI backend, and PostgreSQL database. Authentication and role-based access control protect the application's recruiter and interviewer workflows.

## Key Features

### 1. Authentication and Role-Based Access
- User registration and login.
- JWT-based authentication.
- Separate recruiter and interviewer permissions.
- Password hashing and protected API endpoints.
- Interviewers can access only their assigned applications and relevant workflows.

### 2. Job Management
- Create and manage job openings.
- Edit job details.
- Archive and restore jobs.
- Exclude archived jobs from the default listing.

### 3. Application Management
- Create applications for available job openings.
- Store candidate name, email, source, and notes.
- View and manage candidate applications.
- Search, filter, sort, and paginate application records.

### 4. Recruitment Pipeline
Applications follow an ordered recruitment workflow:

`APPLIED → SCREENING → INTERVIEW → OFFER → HIRED`

- Enforced stage transitions.
- Reject candidates at different stages.
- Reinstate rejected candidates to their previous stage.
- Record recruitment events in application history.

### 5. Interviewer Assignment and Interview Management
- Assign multiple interviewers to an application.
- Allow interviewers to work with multiple applications.
- Schedule interviews.
- Reschedule or cancel interviews.
- Store interview mode, duration, meeting details, and notes.
- Collect interviewer feedback.

### 6. Bulk Operations and CSV Export
- Advance multiple applications.
- Reject multiple candidates.
- Return individual outcomes for bulk operations.
- Export application data to CSV.

### 7. Recruiter Dashboard
- Open positions.
- Active applications.
- Interviews scheduled this week.
- Hires this month.
- Recruitment stage breakdowns and dashboard visualisations.

### 8. Stalled Application Alerts
- Identify applications remaining in the same stage for more than ten days.
- Allow recruiters to dismiss alerts.
- Track stage-entry periods so a later stalled period can generate a new alert.

### 9. Application History
- Record application creation and workflow events.
- Track previous and new stages.
- Associate events with the user who performed the action.
- Protect application history against updates and deletion using a database trigger.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript |
| Routing | React Router |
| API Communication | Axios |
| Charts | Recharts |
| Icons | Lucide React |
| Backend | Python, FastAPI |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| Database | PostgreSQL |
| Migrations | Alembic |
| Authentication | JWT |
| Password Security | Argon2 |
| Frontend Hosting | Vercel |
| Backend Hosting | Render |
| Database Hosting | Render PostgreSQL |
| Version Control | Git and GitHub |

## Architecture

The application follows a three-layer architecture:

```text
             User
              |
              v
     React + Vite Frontend
         (Vercel)
              |
          Axios / HTTP
              |
              v
       FastAPI Backend
          (Render)
              |
         SQLAlchemy
              |
              v
       PostgreSQL DB
          (Render)
```

- **Frontend:** Handles the user interface, navigation, forms, dashboards, and role-specific pages.
- **Backend:** Provides REST APIs, authentication, validation, permissions, and recruitment workflow logic.
- **Database:** Stores users, jobs, applications, interviews, assignments, feedback, and application history.

## Project Structure

```text
hiring-pipeline-management-system/
│
├── backend/
│   ├── app/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── main.py
│   │
│   ├── alembic/
│   ├── alembic.ini
│   ├── create_recruiter.py
│   └── requirements.txt
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   ├── services/
│   │   └── App.jsx
│   ├── package.json
│   └── vite.config.js
│
├── docs/
│   ├── architecture.md
│   ├── decisions.md
│   ├── plan.md
│   ├── schema.md
│   ├── submission.md
│   └── ai-prompts.md
│
└── README.md
```

> The structure above is a high-level overview. Refer to the repository for the complete file listing.

## Local Installation and Setup

### Prerequisites

Install the following before running the project:

- Python 3.10 or later.
- Node.js and npm.
- PostgreSQL.
- Git.

### 1. Clone the repository

```bash
git clone https://github.com/Hassara17/hiring-pipeline-management-system.git
cd hiring-pipeline-management-system
```

### 2. Backend setup

Open a terminal and navigate to the backend:

```bash
cd backend
```

Create and activate a virtual environment.

**Windows Command Prompt:**

```cmd
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the backend directory using the configuration expected by the backend settings.

Configure the following values with your own local PostgreSQL credentials and a secure application secret:

```env
DATABASE_URL=your_postgresql_connection_string
SECRET_KEY=your_secure_secret_key
```

Also configure any other required settings defined in the project's backend configuration, including allowed CORS origins.

For local frontend development, the frontend origin is normally:

```text
http://localhost:5173
```

**Important:** Never commit `.env` files, database passwords, JWT secrets, or other credentials to GitHub.

### 4. Create the database

Create a PostgreSQL database for the application, for example:

```sql
CREATE DATABASE hiring_pipeline;
```

Ensure the connection string in the backend `.env` file points to this database.

### 5. Apply database migrations

From the backend directory, run:

```bash
alembic upgrade head
```

This creates or updates the database schema using the project's Alembic migrations.

### 6. Create the recruiter account

Run the recruiter setup script:

```bash
python create_recruiter.py
```

Enter the recruiter details when prompted:

- Name: `Hiring Pipeline Admin`
- Email: `admin@hiringpipeline.com`
- Password: Choose a secure password of at least eight characters.

The script creates the recruiter account if it does not exist. If the same email already belongs to a recruiter, it updates that account rather than creating a duplicate.

### 7. Start the backend

From the backend directory:

```bash
uvicorn app.main:app --reload
```

Backend API:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 8. Frontend setup

Open a second terminal and navigate to the frontend:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create a frontend `.env` file:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Start the development server:

```bash
npm run dev
```

Frontend:

```text
http://localhost:5173
```

## Demo Accounts

Use the configured demo accounts or create accounts through the application where registration is enabled.

| Role | Email |
|---|---|
| Recruiter | `admin@hiringpipeline.com` |
| Interviewer | `cse.20211026@gmail.com` |

Passwords are intentionally not published in this README. Obtain demo credentials separately from the project owner.

## Recovering the Recruiter Account After Database Reset

If the PostgreSQL database is deleted or recreated, existing user accounts will also be lost.

To recreate the recruiter:

1. Configure the backend `.env` file to point to the intended database.
2. Run the database migrations:

   ```bash
   alembic upgrade head
   ```

3. Execute the recruiter creation script:

   ```bash
   python create_recruiter.py
   ```

4. Enter the recruiter name, email, and a new password when prompted.

The script creates the account or updates an existing recruiter with the same email. It does not modify an account belonging to another role.

For a production database, perform this operation only with deliberate access to the production environment and appropriate authorization.

## Testing and Verification

The project was developed and tested through separate backend and frontend workflows.

Verification included:

- Backend API and workflow tests.
- Authentication and role-permission checks.
- Application stage transition and rejection/reinstatement checks.
- Interview assignment and management workflows.
- Frontend linting and production build.
- Frontend/backend integration testing.
- Deployed application login and applicant creation verification.

Run the frontend checks from the frontend directory:

```bash
npm run lint
npm run build
```

Backend tests can be run from the backend directory using the project's configured test setup:

```bash
pytest
```

## Documentation

Additional project documentation is available in the `docs/` directory:

| Document | Description |
|---|---|
| `architecture.md` | Application architecture and deployment design. |
| `schema.md` | Database entities, relationships, and constraints. |
| `decisions.md` | Important technical and implementation decisions. |
| `plan.md` | Development plan, build sequence, and time allocation. |
| `submission.md` | Submission information and requirement checklist. |
| `ai-prompts.md` | AI prompts and their role in development. |

## Future Improvements

Potential areas for further development include:

- Automated end-to-end testing for all workflows.
- More comprehensive monitoring and logging.
- Automated database backups and recovery procedures.
- Improved responsive design and accessibility.
- Email notifications for interview scheduling and application updates.
- Calendar integration.
- A public candidate self-application portal.
- Background processing for large CSV exports.
- Advanced analytics and recruitment reporting.

## Author

**Hiring Pipeline Management System**

Developed as a full-stack recruitment management project using React, FastAPI, and PostgreSQL.
