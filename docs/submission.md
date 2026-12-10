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
| Recruiter | Add a working recruiter account before submission | Do not commit a password here; share securely with the reviewer if required |
| Interviewer | Add a working interviewer account before submission | Do not commit a password here; share securely with the reviewer if required |

> Replace the email placeholders with the actual test-account emails before submitting. Do not put real or reusable passwords in a public repository. Provide demo passwords through the submission platform or another private channel if required.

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
| 2 | Job opening management, including edit, archive, and restore | Partial | Job creation, listing, archive, and restore are implemented. Verify the job-edit workflow before marking this fully complete. |
| 3 | Applications linked to jobs, with candidate information and create/edit support | Partial | Applications are linked to job openings and recruiter application workflows are implemented. Full create/edit coverage should be confirmed against the final UI before claiming complete. |
| 4 | Ordered pipeline stages, rejection, and reinstatement | Done | The backend enforces stage transitions and supports rejection and reinstatement to the previous stage. |
| 5 | Multiple interviewer assignments and restricted interviewer access | Done | Interviewer assignment and assigned-application access are implemented. |
| 6 | Server-side candidate search, filtering, sorting, and pagination | Done | Candidate listing supports search/filtering, sorting, and pagination through the backend. |
| 7 | Bulk advance/reject with per-candidate outcomes and CSV export | Done | Bulk actions return individual outcomes, and CSV export is implemented. |
| 8 | Recruiter dashboard metrics, job/stage breakdown, and weekly trend | Done | Dashboard API and React visualisations are implemented. |
| 9 | Immutable application event history | Done | Application events are recorded, and database-level protection is used to prevent history modification. |
| 10 | Stalled-application alerts after more than ten days in a stage | Done | Stalled alerts and recruiter dismissal handling are implemented, including tracking a later stall after a stage change. |

## How much time did you actually spend?

The original development target was approximately 12 hours, planned across several sessions. Exact actual hours were not tracked, so I cannot provide a reliable total. Development and testing were completed incrementally across multiple sessions.

## What would you do next, with another 12 hours?

1. Deploy the frontend, backend, and PostgreSQL database and document the live environment.
2. Complete a final end-to-end review of every assignment requirement, especially job editing and application create/edit workflows.
3. Add or improve automated integration tests for permissions, stage-transition edge cases, alert reappearance, and bulk-operation failures.
4. Review production configuration, secrets handling, logging, and CSV export safety.
5. Improve responsive layout, loading states, and error messages, then update the setup and reviewer instructions.

## What are you least happy with in this codebase, and why?

The project is not deployed, so a reviewer cannot open a live demo directly. Some production-readiness work also remains, including deployment configuration and a final security review. In addition, the documentation and schema description should be checked against the final migrations and models before being treated as a complete technical reference.
