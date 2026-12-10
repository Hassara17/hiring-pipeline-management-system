# AI prompts

AI assistance was used during planning, implementation, debugging, testing, frontend integration, and Git setup. The entries below are representative summaries of significant prompts, arranged in development order. They are reconstructed from the available development conversation history and are not a verbatim export of every prompt.

## 1. Planning the system and choosing a stack

### Prompt

Help me plan and build a Hiring Pipeline Management System with a React frontend, Python backend, and PostgreSQL database. Suggest an architecture, technology stack, implementation order, and practical development plan.

### What you got

A proposed React/Vite frontend, FastAPI backend, PostgreSQL database, SQLAlchemy ORM, Alembic migrations, JWT authentication, and role-based access control. The work was divided into authentication, jobs, applications, interviews, search, dashboard, alerts, testing, and documentation.

### What you corrected

The plan was narrowed to the assignment requirements and prioritised around a backend-first implementation. Optional integrations and production infrastructure were left out to keep the work manageable.

## 2. Building backend models and APIs

### Prompt

Help me implement the backend using FastAPI and PostgreSQL, including SQLAlchemy models, Pydantic schemas, routers, authentication, and recruiter/interviewer permissions.

### What you got

Guidance and code examples for the database models, API routes, authentication dependencies, request/response schemas, and migrations.

### What you corrected

Generated suggestions were adapted to the actual project structure and existing names. Imports, model relationships, and fields were checked against the code rather than copied blindly.

## 3. Implementing application stages and history

### Prompt

Help me implement the candidate workflow: Applied → Screening → Interview → Offer → Hired, with rejection from any stage and reinstatement to the exact stage before rejection. Prevent illegal stage skipping and record application history.

### What you got

Guidance for transition validation, rejection/reinstatement handling, event recording, and the immutable history design.

### What you corrected

The rules were checked against the assignment's exact stage sequence. Backend validation was used so invalid transitions could not be performed merely by bypassing the frontend.

## 4. Implementing interviewer and interview workflows

### Prompt

Help me implement interviewer assignment, interview scheduling/rescheduling/cancellation, and feedback. Interviewers should only see applications assigned to them and must not change candidate stages.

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

Some suggested import paths did not match the existing project. For example, the authentication hook needed to use the project's actual context path rather than an assumed `AuthContext` path. A suggested job form also used fields that did not match the implemented API; it was corrected to use job title, department, job description, and initial status.

## 6. Debugging and testing

### Prompt

The backend and frontend are implemented. Help me decide what to test next and verify authentication, role permissions, jobs, application workflows, interviews, bulk actions, dashboard, and alerts.

### What you got

A feature-oriented testing checklist and help interpreting test output, API responses, frontend behaviour, lint results, and production-build output.

### What you corrected

Suggestions were treated as test ideas, not proof that a feature worked. The application was run and tested directly, and issues were fixed based on actual API and UI behaviour.

## 7. Git and GitHub setup

### Prompt

Help me upload the complete project, including backend and frontend, to GitHub while excluding environment files, virtual environments, and `node_modules`.

### What you got

Commands and guidance for Git initialisation, `.gitignore`, staging, committing, adding a remote, and pushing the project.

### What you corrected

A Git command failed because it was run outside the repository. A nested `backend/.git` directory also caused repository confusion. The repository was consolidated at the project root so both backend and frontend could be committed together. One command suggestion used PowerShell syntax while the terminal was Command Prompt, so the commands were changed to match the active terminal.

## Overall use of AI

AI was used as a development assistant. Suggested code and commands were reviewed, adapted to the actual project, and tested. Incorrect assumptions about fields, import paths, terminal commands, and repository structure were corrected during development.
