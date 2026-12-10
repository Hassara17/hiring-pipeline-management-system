# Plan

## How the work was divided into sessions

The work was approached as a sequence of focused development sessions rather than attempting to build the whole application at once. The original working estimate was approximately 12 hours, spread across roughly two hours per day over one week. The actual work continued across multiple development sessions, and there is no reliable per-session time log, so exact actual hours are not claimed here.

## Build order and rationale

1. **Project setup and database planning:** establish the backend/frontend structure, database connection, and core entities first so later features share a consistent foundation.
2. **Authentication and roles:** implement registration/login and recruiter/interviewer permissions before exposing protected features.
3. **Jobs and applications:** build job management and application creation/listing because the rest of the workflow depends on these records.
4. **Pipeline operations:** add stage transitions, rejection/reinstatement, and application history to enforce the central recruitment workflow.
5. **Interviewer assignments and interviews:** add assignment, scheduling, rescheduling, cancellation, and feedback after applications and roles exist.
6. **Search, bulk actions, and CSV export:** implement recruiter productivity features once the application list and workflow are available.
7. **Dashboard and stalled alerts:** build summary metrics, charts, and alerts using the data and stage timestamps created by earlier modules.
8. **Frontend integration and verification:** connect the React pages to the API, test role-specific behaviour, fix integration issues, and run lint/build and backend tests.
9. **GitHub and documentation:** consolidate the repository, push the project, and prepare the supporting documentation.

This order reduced rework: authentication and data models came before protected business features, while dashboard and alert functionality came after the underlying application data was available.

## Estimated versus actual time

- **Initial estimate:** approximately 12 hours, planned as about two hours per day over one week.
- **Actual:** development extended across more sessions than the initial schedule. Exact actual hours were not tracked consistently, so a precise estimate-versus-actual total would be misleading.
- **Main sources of extra work:** frontend/backend integration, debugging role-specific routes and API responses, interview workflow testing, dashboard presentation, and Git repository consolidation.

## What was cut or kept out when time was limited

The implementation prioritised the assignment's core requirements. Production deployment and infrastructure automation, a public candidate self-application portal, external email/SMS notifications, calendar integrations, and enterprise integrations were not built. Additional hardening and polish beyond the required workflows were also kept secondary to completing and testing the main features.
