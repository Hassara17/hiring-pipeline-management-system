# AI Prompts

AI assistance was used throughout the planning, implementation, debugging, testing, frontend integration, Git/GitHub setup, and deployment of the Hiring Pipeline Management System.

The prompts below are representative summaries of significant prompts, arranged in development order. They are reconstructed from the available development conversation history and are not a verbatim export of every prompt.

## 1. Planning the system and choosing a technology stack

### Prompt

Help me plan and build a Hiring Pipeline Management System with a React frontend, Python backend, and PostgreSQL database. Suggest an architecture, technology stack, implementation order, and practical development plan.

### What you got

A proposed React/Vite frontend, FastAPI backend, PostgreSQL database, SQLAlchemy ORM, Alembic migrations, JWT authentication, and role-based access control. The implementation was divided into authentication, jobs, applications, interviews, search, dashboard, alerts, testing, and documentation.

### What you corrected

The plan was narrowed to the assignment requirements and prioritised around a backend-first implementation. Optional integrations were excluded to keep the development scope manageable.

## 2. Building backend models and APIs

### Prompt

Help me implement the backend using FastAPI and PostgreSQL, including SQLAlchemy models, Pydantic schemas, routers, authentication, and recruiter/interviewer permissions.

### What you got

Guidance and code examples for database models, API routes, authentication dependencies, request/response schemas, and database migrations.

### What you corrected

Generated suggestions were adapted to the actual project structure and naming conventions. Imports, model relationships, and fields were checked against the existing code instead of being copied blindly.

## 3. Implementing application stages and history

### Prompt

Help me implement the candidate workflow: Applied → Screening → Interview → Offer → Hired, with rejection from any stage and reinstatement to the exact stage before rejection. Prevent illegal stage skipping and record application history.

### What you got

Guidance for transition validation, rejection and reinstatement handling, event recording, and the immutable application history design.

### What you corrected

The rules were checked against the assignment's exact stage sequence. Backend validation was used to prevent invalid transitions even when requests bypassed the frontend.

## 4. Implementing interviewer and interview workflows

### Prompt

Help me implement interviewer assignment, interview scheduling, rescheduling, cancellation, and feedback. Interviewers should only see applications assigned to them and must not change candidate stages.

### What you got

Suggestions for interview-related models and endpoints, assignment checks, feedback submission, and role-specific frontend views.

### What you corrected

The implementation was tested with recruiter and interviewer accounts. Access checks and available actions were adjusted to match the actual role permissions and API behaviour.

## 5. Building the React frontend

### Prompt

Help me connect the React frontend to the FastAPI backend and implement the recruiter dashboard, jobs page, applications page, application details, interview management, and interviewer dashboard.

### What you got

React component examples, Axios integration guidance, route protection, authentication-context usage, and UI suggestions.

### What you corrected

Some suggested import paths did not match the existing project. For example, the authentication hook needed to use the project's actual context path rather than an assumed `AuthContext` path. A suggested job form also used fields that did not match the implemented API. It was corrected to use job title, department, job description, and initial status.

## 6. Implementing applicant creation

### Prompt

Help me add an Add Applicant feature to the recruiter Applications page. The recruiter should be able to enter candidate details, select an available job, and submit the application through the existing FastAPI endpoint.

### What you got

Guidance and updated React code for an applicant creation form containing candidate name, email, job selection, source, and notes. The frontend was connected to the existing `POST /applications/` endpoint.

### What you corrected

The existing backend endpoint and Pydantic schema were checked before making frontend changes. The job selection was restricted to open, non-archived jobs. The existing search, filtering, bulk operations, CSV export, and pagination functionality was retained.

## 7. Debugging and testing

### Prompt

The backend and frontend are implemented. Help me decide what to test next and verify authentication, role permissions, jobs, application workflows, interviews, bulk actions, dashboard, and alerts.

### What you got

A feature-oriented testing checklist and help interpreting test output, API responses, frontend behaviour, lint results, and production-build output.

### What you corrected

Suggestions were treated as test ideas rather than proof that a feature worked. The application was run and tested directly, and issues were addressed based on actual API and UI behaviour.

## 8. Git and GitHub setup

### Prompt

Help me upload the complete project, including backend and frontend, to GitHub while excluding environment files, virtual environments, and `node_modules`.

### What you got

Commands and guidance for Git initialisation, `.gitignore`, staging, committing, configuring a remote repository, and pushing the project.

### What you corrected

A Git command failed because it was run outside the repository. A nested `backend/.git` directory also caused repository confusion. The repository was consolidated at the project root so both backend and frontend could be committed together. Some command suggestions used PowerShell syntax while the active terminal was Command Prompt, so the commands were adjusted.

## 9. Deploying the application

### Prompt

Help me deploy the React frontend, FastAPI backend, and PostgreSQL database so that the Hiring Pipeline Management System can be accessed online.

### What you got

Deployment guidance for hosting the React frontend on Vercel, the FastAPI backend on Render, and PostgreSQL using Render's managed database service. Guidance was also provided for environment variables, production API URLs, database migrations, and deployment configuration.

### What you corrected

The deployment configuration was adapted to the actual repository structure and hosting environment. The Vercel frontend was configured to communicate with the deployed Render API through `VITE_API_URL`. Database migrations were executed against the production database, and the backend health endpoint was used to verify database connectivity.

## 10. Troubleshooting production authentication and CORS

### Prompt

The deployed application is showing a login error even though the recruiter account exists and the password has been reset. Help me identify the cause using browser console errors and backend configuration.

### What you got

Guidance for inspecting the browser Network tab, checking API responses, and diagnosing authentication and cross-origin request failures.

### What you corrected

The browser console revealed that the deployed Vercel domain was missing from the backend's `CORS_ORIGINS` configuration. The Render environment variable was updated to include the actual frontend deployment origins. The existing recruiter account was also updated securely through the local account-management script rather than creating a duplicate account.

The login workflow was tested again after the CORS configuration was corrected.

## Overall use of AI

AI was used as a development assistant throughout the project, including planning, coding, debugging, testing, documentation, and deployment.

Suggested code and commands were reviewed, adapted to the actual project, and tested. Incorrect assumptions about database fields, import paths, terminal commands, and repository structure were corrected during development.

The final implementation and deployment were verified through direct application testing rather than relying solely on AI-generated suggestions.