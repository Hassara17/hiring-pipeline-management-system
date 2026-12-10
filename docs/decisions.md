# Decisions

## Decision 1 — Backend framework

- **Chose:** FastAPI with Python.
- **Rejected:** Building the API with a heavier full-stack framework or using a JavaScript backend.
- **Why:** FastAPI provides clear REST endpoints, request validation, dependency-based authentication, and interactive API documentation. It also fit the Python backend requirement and allowed the API to be developed and tested independently of the frontend.

## Decision 2 — Frontend framework and build tooling

- **Chose:** React with Vite.
- **Rejected:** A server-rendered frontend or a slower, more complex frontend setup.
- **Why:** React made it straightforward to build separate recruiter and interviewer views, reusable components, and protected routes. Vite provided a quick local development and production-build workflow.

## Decision 3 — Relational database and ORM

- **Chose:** PostgreSQL with SQLAlchemy and Alembic.
- **Rejected:** Storing the main application data in flat files or using a document database.
- **Why:** Jobs, applications, users, assignments, interviews, and feedback have clear relationships and integrity requirements. PostgreSQL supports foreign keys and constraints, while SQLAlchemy and Alembic make database access and schema changes manageable.

## Decision 4 — Server-side role and workflow enforcement

- **Chose:** Enforce recruiter/interviewer permissions and application-stage rules in FastAPI endpoints and dependencies.
- **Rejected:** Relying only on hiding buttons or disabling controls in React.
- **Why:** Frontend restrictions can be bypassed by calling an API directly. The backend therefore remains the authority for access control and valid workflow transitions; the frontend only presents the appropriate controls.

## Decision 5 — Immutable application history

- **Chose:** Store application events in a separate history table and protect the history against modification at the database level.
- **Rejected:** Keeping only the application's current stage or allowing history entries to be edited through ordinary application operations.
- **Why:** The current stage alone cannot explain how an application reached that state. A separate event history records important actions and supports an audit trail. Database protection makes the immutability requirement stronger than a UI-only rule.

## Decision 6 — Repository layout (later reversed)

- **Chose:** The backend initially had its own Git repository metadata.
- **Rejected:** At first, a single repository at the project root was not used.
- **Why:** The backend had been worked on separately during early development, so it retained its own `.git` directory.
- **Later reversed:** When the complete submission needed to be visible together on GitHub, the nested repository arrangement was removed from the project workflow and the backend and frontend were committed from one root-level repository. This made the submitted project easier to clone and review as a single application.
