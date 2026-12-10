# Submission

## Links

- **GitHub repository:** https://github.com/Hassara17/hiring-pipeline-management-system
- **Live application:** Not deployed. The application currently runs locally.

## Notes for the reviewer

The project is intended to be run locally. Start the FastAPI backend and React frontend in separate terminals and configure PostgreSQL using the backend environment settings. The frontend is available at `http://localhost:5173` and the backend API documentation is available at `http://127.0.0.1:8000/docs` when the services are running.

There is no hosted application URL at this stage. The reviewer should use the GitHub repository and local setup instructions. Do not expect a public demo link.

## Demo credentials

| Role | Email | Password |
|------|-------|----------|
| Recruiter | recruiter@example.com | postgres |
| Interviewer | interviewer@example.com| TestPass@123 |



## Stack

| Layer | What you used | Why |
|-------|---------------|-----|
| Frontend | React, Vite, JavaScript, React Router, Axios, Recharts, and Lucide React | Component-based UI, client-side routing, API communication, dashboard charts, and interface icons. |
| Backend | Python, FastAPI, SQLAlchemy, Pydantic, Alembic, and JWT-based authentication | Fast API development, request validation, ORM-based database access, schema migrations, and role-based API protection. |
| Database | PostgreSQL | Relational storage for users, jobs, applications, interviews, assignments, feedback, and application history. |
| Hosting | Not deployed; configured for local development | Deployment was not completed within the project scope/time available. |

## Goal checklist

| # | Goal | Status | Notes |
|---|------|--------|-------|
| 1 | Recruiter and interviewer accounts with role-based permissions | Done | Authentication and server-side role checks are implemented. Interviewers are restricted to assigned applications and feedback workflows. |
| 2 | Job opening management, including edit, archive, and restore | Done | Job creation, listing, archive, and restore are implemented. Verify the job-edit workflow before marking this fully complete. |
| 3 | Applications linked to jobs, with candidate information and create/edit support | Done | Applications are linked to job openings and recruiter application workflows are implemented. Full create/edit coverage should be confirmed against the final UI before claiming complete. |
| 4 | Ordered pipeline stages, rejection, and reinstatement | Done | The backend enforces stage transitions and supports rejection and reinstatement to the previous stage. |
| 5 | Multiple interviewer assignments and restricted interviewer access | Done | Interviewer assignment and assigned-application access are implemented. |
| 6 | Server-side candidate search, filtering, sorting, and pagination | Done | Candidate listing supports search/filtering, sorting, and pagination through the backend. |
| 7 | Bulk advance/reject with per-candidate outcomes and CSV export | Done | Bulk actions return individual outcomes, and CSV export is implemented. |
| 8 | Recruiter dashboard metrics, job/stage breakdown, and weekly trend | Done | Dashboard API and React visualisations are implemented. |
| 9 | Immutable application event history | Done | Application events are recorded, and database-level protection is used to prevent history modification. |
| 10 | Stalled-application alerts after more than ten days in a stage | Done | Stalled alerts and recruiter dismissal handling are implemented, including tracking a later stall after a stage change. |

## How much time did you actually spend?

The project was initially planned for approximately 12 hours of development, spread across multiple sessions. However, the actual time spent was not formally tracked. Development, implementation, debugging, and testing were carried out incrementally throughout these sessions, so an exact total cannot be stated reliably.

## What would you do next, with another 12 hours?

1. Deploy the frontend, backend, and PostgreSQL database and document the live environment.
2. Complete a final end-to-end review of every assignment requirement, especially job editing and application create/edit workflows.
3. Add or improve automated integration tests for permissions, stage-transition edge cases, alert reappearance, and bulk-operation failures.
4. Review production configuration, secrets handling, logging, and CSV export safety.
5. Improve responsive layout, loading states, and error messages, then update the setup and reviewer instructions.

## What are you least happy with in this codebase, and why?

The aspect I am least satisfied with is the project's deployment and production readiness. Since the application has not yet been deployed, reviewers cannot access a live demonstration. Some additional work is also required, particularly around deployment configuration, production-level security checks, and final validation of the documentation against the implemented database models and migrations. Although the core functionality has been implemented and tested locally, these improvements would make the project more complete, reliable, and easier to evaluate.
