# Decisions

## Decision 1 — Backend framework

- **Chose:** FastAPI with Python.
- **Rejected:** Building the API with a heavier full-stack framework or using a JavaScript backend.
- **Why:** FastAPI provides clear REST endpoints, request validation, dependency-based authentication, and interactive API documentation. It also allowed the API to be developed and tested independently of the frontend.

## Decision 2 — Frontend framework and build tooling

- **Chose:** React with Vite.
- **Rejected:** A server-rendered frontend or a slower, more complex frontend setup.
- **Why:** React made it straightforward to build separate recruiter and interviewer views, reusable components, and protected routes. Vite provided a fast local development and production-build workflow.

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
- **Why:** The current stage alone cannot explain how an application reached that state. A separate event history records important actions and supports an audit trail. Database-level protection makes the immutability requirement stronger than a UI-only rule.

## Decision 6 — Repository layout

- **Chose:** Maintain the backend and frontend in a single Git repository at the project root.
- **Initially considered:** Separate Git repository metadata for the backend.
- **Why:** A single repository makes the complete application easier to clone, maintain, version, and review. The nested backend repository arrangement was removed so both components could be committed and submitted together.

## Decision 7 — Authentication and password security

- **Chose:** JWT-based authentication with securely hashed passwords and role-based authorization.
- **Rejected:** Storing plain-text passwords or relying exclusively on frontend authentication checks.
- **Why:** Password hashing protects stored credentials, while JWTs allow authenticated API requests. Backend authorization ensures that recruiter and interviewer permissions are enforced independently of the frontend.

## Decision 8 — Applicant creation workflow

- **Chose:** Allow recruiters to create applications through the existing Applications page using the backend application-creation endpoint.
- **Rejected:** Building a separate candidate registration portal for this assignment.
- **Why:** The assignment focuses on recruiter-managed hiring workflows. An integrated applicant creation form allows recruiters to enter candidate details, select an available job, and create an application without introducing an additional public-facing system.

## Decision 9 — Frontend and backend deployment

- **Chose:** Vercel for the React frontend and Render for the FastAPI backend and PostgreSQL database.
- **Rejected:** Keeping the completed application accessible only through local development servers.
- **Why:** Separate hosting services provide a straightforward way to deploy the frontend, API, and relational database. The frontend communicates with the deployed backend through an environment-configured API URL.

## Decision 10 — Environment-based configuration and CORS

- **Chose:** Store deployment-specific settings in environment variables and explicitly configure allowed frontend origins in the backend.
- **Rejected:** Hardcoding production database credentials, secret keys, or frontend URLs in application source code.
- **Why:** Environment-based configuration separates local and production settings. Explicit CORS configuration allows the deployed frontend to communicate with the backend while restricting browser-based cross-origin access to configured origins.

During deployment, the actual Vercel deployment origin was added to the Render backend's `CORS_ORIGINS` setting after browser testing identified a preflight request failure.

## Decision 11 — Free-tier hosting for the assignment

- **Chose:** Use the available free hosting tiers of Vercel and Render.
- **Rejected:** Introducing paid infrastructure for a project of this scale.
- **Why:** Free-tier hosting was sufficient to demonstrate the deployed application and its main workflows. The trade-off is that the backend may experience cold-start delays after inactivity.

## Decision 12 — Testing and verification approach

- **Chose:** Combine backend testing, frontend build and lint checks, API testing, and direct testing through the deployed application.
- **Rejected:** Treating successful code generation or a successful deployment build as proof that every feature works.
- **Why:** A feature must be checked against its actual API and user interface behaviour. Production testing also helped identify deployment-specific problems, such as incorrect CORS configuration and recruiter account credentials.