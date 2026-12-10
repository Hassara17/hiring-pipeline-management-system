# Submission

## Links

- **GitHub repository:** https://github.com/Hassara17/hiring-pipeline-management-system
- **Live application:** https://hiring-pipeline-management-system-dpo6nmlmz-hassan-20f1.vercel.app/
- **Backend API:** https://hiring-pipeline-api-fyxm.onrender.com
- **API documentation:** https://hiring-pipeline-api-fyxm.onrender.com/docs
- **Backend health check:** https://hiring-pipeline-api-fyxm.onrender.com/health

## Notes for the reviewer

The application is deployed and can be accessed through the live frontend URL.

The project uses:
- **Vercel** for the React frontend.
- **Render** for the FastAPI backend.
- **Render PostgreSQL** for persistent database storage.

The frontend communicates with the backend through the configured production API URL. Database migrations are managed using Alembic.

**Important hosting note:** The backend uses Render's free hosting tier. If it has been inactive, the first request may take some time because the service may need to start.

## Demo credentials

| Role | Email | Password |
|---|---|---|
| Recruiter | `admin@hiringpipeline.com` | postgres |
| Interviewer | `cse.20211026@gmail.com` | 12345678 |

For security, passwords are not included in the public repository documentation.

## Recreating the recruiter account after database deletion

If the PostgreSQL database is deleted, recreated, or reset, the recruiter account may also be lost because user accounts are stored in the database.

The project includes a script at:

`backend/create_recruiter.py`

Use the following procedure from the project root on Windows:

1. Open Command Prompt or the VS Code terminal.
2. Navigate to the backend directory:

   ```cmd
   cd backend
   ```

3. Activate the project's Python virtual environment, if it is not already active. For example, if the environment is named `venv`:

   ```cmd
   venv\Scripts\activate
   ```

4. Make sure the backend environment variables point to the intended PostgreSQL database and that its connection is working.
5. If the database is newly created, apply the Alembic migrations:

   ```cmd
   alembic upgrade head
   ```

6. Run the recruiter creation script:

   ```cmd
   python create_recruiter.py
   ```

7. Enter the recruiter details when prompted:
   - Name: `Hiring Pipeline Admin`
   - Email: `admin@hiringpipeline.com`
   - A new password of at least eight characters, entered twice.

The script creates the recruiter account if it does not exist. If the same email already belongs to a recruiter, it updates that account's name, password hash, and active status instead of creating a duplicate. It refuses to modify an account with that email if the account belongs to a different role.

**Important:** Run this script against the intended database. Do not run it against a production database unless you have deliberately configured the backend environment to use that database. Never commit database passwords or other secrets to GitHub.

## Technology stack

| Layer | What was used | Why |
|---|---|---|
| Frontend | React, Vite, JavaScript, React Router, Axios, Recharts, and Lucide React | Component-based UI, client-side routing, API communication, dashboard charts, and interface icons. |
| Backend | Python, FastAPI, SQLAlchemy, Pydantic, Alembic, and JWT-based authentication | API development, request validation, ORM-based database access, schema migrations, and role-based API protection. |
| Database | PostgreSQL | Relational storage for users, jobs, applications, interviews, assignments, feedback, and application history. |
| Hosting | Vercel, Render, and Render PostgreSQL | Frontend hosting, backend API hosting, and managed relational database storage. |

## Goal checklist

| # | Goal | Status | Notes |
|---|---|---|---|
| 1 | Recruiter and interviewer accounts with role-based permissions | Done | Authentication and server-side role checks are implemented. Interviewers are restricted to assigned applications and feedback workflows. |
| 2 | Job opening management, including edit, archive, and restore | Done | Job management workflows are implemented. |
| 3 | Applications linked to jobs, with candidate information and create/edit support | Done | Recruiters can create applications through the frontend. Application management is connected to the backend. |
| 4 | Ordered pipeline stages, rejection, and reinstatement | Done | The backend enforces stage transitions and supports rejection and reinstatement. |
| 5 | Multiple interviewer assignments and restricted interviewer access | Done | Interviewer assignment and assigned-application access are implemented. |
| 6 | Server-side candidate search, filtering, sorting, and pagination | Done | Candidate listing supports backend search, filtering, sorting, and pagination. |
| 7 | Bulk advance/reject with per-candidate outcomes and CSV export | Done | Bulk actions return individual outcomes, and CSV export is implemented. |
| 8 | Recruiter dashboard metrics, job/stage breakdown, and weekly trend | Done | Dashboard API and React visualisations are implemented. |
| 9 | Immutable application event history | Done | Application events are recorded, with database-level protection against history modification. |
| 10 | Stalled-application alerts after more than ten days in a stage | Done | Stalled alerts and recruiter dismissal handling are implemented, including tracking a later stall after a stage change. |

## How much time did you actually spend?

The project was initially planned for approximately 12 hours of development, spread across multiple sessions. However, the actual time spent was not formally tracked.

Development continued across implementation, frontend/backend integration, debugging, testing, GitHub repository management, deployment, and production verification. Therefore, an exact total cannot be stated reliably.

## What would you do next, with another 12 hours?

1. Expand automated end-to-end and integration tests for all recruiter and interviewer workflows.
2. Review production configuration, secrets handling, logging, database backups, and CSV export safety.
3. Improve monitoring and reliability of the deployed services.
4. Further improve responsive layouts, loading states, and error messages.
5. Consider external email notifications, calendar integrations, and a public candidate application portal as future features.

## What are you least happy with in this codebase, and why?

The aspect I am least satisfied with is the level of production hardening and operational reliability. Although the application is deployed and its main workflows have been tested, it uses free-tier hosting, which can introduce cold-start delays. More comprehensive monitoring, automated backups, and additional security testing would improve its reliability.

The project also has scope for further automated end-to-end testing and interface refinement. These improvements would make the application easier to maintain and more suitable for a larger production environment.