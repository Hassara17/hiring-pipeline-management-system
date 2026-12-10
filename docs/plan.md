# Plan

## How the work was divided into sessions

The work was approached as a sequence of focused development sessions rather than attempting to build the whole application at once.

The original working estimate was approximately 12 hours, spread across roughly two hours per day over one week. Actual development continued across multiple sessions, including debugging, deployment, and production verification. Exact per-session hours were not tracked consistently, so a precise total is not claimed.

## Build order and rationale

1. **Project setup and database planning:** established the backend/frontend structure, database connection, and core entities first so later features could share a consistent foundation.
2. **Authentication and roles:** implemented registration, login, and recruiter/interviewer permissions before exposing protected features.
3. **Jobs and applications:** built job management and application creation/listing because the rest of the workflow depends on these records.
4. **Pipeline operations:** implemented stage transitions, rejection/reinstatement, and application history to enforce the central recruitment workflow.
5. **Interviewer assignments and interviews:** added assignment, scheduling, rescheduling, cancellation, and feedback after applications and roles were available.
6. **Search, bulk actions, and CSV export:** implemented recruiter productivity features once the application listing and workflow were available.
7. **Dashboard and stalled alerts:** built summary metrics, charts, and alerts using the data and stage timestamps created by earlier modules.
8. **Frontend integration and applicant creation:** connected the React pages to the API and added the recruiter-facing applicant creation form. Existing search, filtering, bulk actions, CSV export, and pagination were retained.
9. **Testing and debugging:** verified role-specific behaviour, API responses, application workflows, and frontend functionality. Backend tests and frontend lint/build checks were used to identify and resolve issues.
10. **GitHub and documentation:** consolidated the repository, pushed the complete project to GitHub, and prepared the supporting documentation.
11. **Production deployment:** deployed the React frontend on Vercel and the FastAPI backend and PostgreSQL database on Render. Configured production environment variables, database migrations, and frontend/backend communication.
12. **Production verification:** tested the deployed application, resolved recruiter account and CORS configuration issues, and verified login and applicant creation through the live frontend.

This order reduced rework: authentication and data models came before protected business features, while dashboard and alert functionality came after the underlying application data was available. Deployment was performed after the main application workflows had been implemented and tested locally.

## Estimated versus actual time

- **Initial estimate:** approximately 12 hours, planned as about two hours per day over one week.
- **Actual:** development extended across more sessions than initially planned. Exact actual hours were not tracked consistently, so a precise estimate-versus-actual total would be misleading.
- **Main sources of additional work:** frontend/backend integration, debugging role-specific routes and API responses, interview workflow testing, dashboard presentation, Git repository consolidation, applicant creation, deployment configuration, and production authentication troubleshooting.

## What was cut or kept out when time was limited

The implementation prioritised the assignment's core requirements and a working deployed application.

The following features were not included:

- **Public candidate self-application portal:** applications are managed through the recruiter interface.
- **External email/SMS notifications:** the application manages recruitment workflows internally without external notification services.
- **Calendar integrations:** interview scheduling is handled within the application without synchronisation with external calendar providers.
- **Enterprise integrations:** single sign-on, HR/payroll integrations, and external job-board synchronisation were outside the assignment scope.
- **Advanced deployment automation:** the application is deployed using Vercel and Render, but a more comprehensive CI/CD pipeline and infrastructure-as-code setup were not implemented.
- **Always-on production infrastructure:** the backend uses Render's free hosting tier, which can introduce cold-start delays after inactivity.

Additional production hardening, monitoring, and interface polish remain possible areas for future improvement.