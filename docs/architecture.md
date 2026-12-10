# Architecture

## Moving pieces and communication

The system is a three-layer web application consisting of a frontend, backend API, and relational database.

1. **React frontend (Vite):** provides recruiter and interviewer interfaces, forms, dashboards, application lists, interview management, and navigation.
2. **FastAPI backend:** exposes REST API endpoints, validates requests, authenticates users, enforces role permissions and workflow rules, and coordinates database operations.
3. **PostgreSQL database:** stores users, jobs, applications, assignments, interviews, feedback, application history, and alert-dismissal data.

The frontend communicates with the backend over HTTP using Axios. The backend uses SQLAlchemy to communicate with PostgreSQL. Alembic manages database schema migrations.

JWT-based authentication is used for protected API requests. Backend dependencies identify the authenticated user and enforce role-based access control before allowing protected operations.

## Where each piece runs

The application is deployed using the following infrastructure:

- **Frontend:** hosted on Vercel. The deployed React application is accessible at:
  https://hiring-pipeline-management-system-dpo6nmlmz-hassan-20f1.vercel.app/
- **Backend:** hosted on Render using FastAPI and Uvicorn. The backend API is accessible at:
  https://hiring-pipeline-api-fyxm.onrender.com
- **API documentation:** FastAPI Swagger UI is available at:
  https://hiring-pipeline-api-fyxm.onrender.com/docs
- **Database:** hosted PostgreSQL instance provided by Render. The backend connects to it using environment-based database configuration.

The application can also be run locally during development:

- **Frontend:** `http://localhost:5173`
- **Backend:** `http://127.0.0.1:8000`
- **Local API documentation:** `http://127.0.0.1:8000/docs`

The frontend uses the `VITE_API_URL` environment variable to identify the backend API. The backend uses environment variables for database credentials, secret keys, and allowed CORS origins.

The deployed backend uses Render's free hosting tier, so the first request after a period of inactivity may take longer because the service can experience a cold start.

## Representative request: moving an application to the next stage

1. A recruiter opens an application in the React frontend and selects the next pipeline stage.
2. The frontend sends an authenticated HTTP request to the relevant FastAPI application endpoint, including the requested stage and JWT authorization information.
3. FastAPI validates the request, identifies the current user, and checks that the user has the recruiter role.
4. The backend loads the application from PostgreSQL through SQLAlchemy and validates the permitted transition. A normal transition must follow the defined sequence: Applied → Screening → Interview → Offer → Hired. Rejection and reinstatement have their own rules.
5. If the transition is valid, the backend updates the application and records the corresponding event in application history, including the actor and relevant old/new stage information.
6. The transaction is committed to PostgreSQL. The API returns the updated result, and the frontend refreshes the displayed application state and history.
7. If validation or authorization fails, the API returns an appropriate error response and the frontend displays the failure rather than treating the operation as successful.

## Deployment and configuration

The application uses separate hosting environments for the frontend, backend, and database.

- Vercel hosts the frontend and automatically deploys updates when changes are pushed to the connected GitHub repository's production branch.
- Render hosts the FastAPI backend.
- Render PostgreSQL provides persistent relational database storage.
- Alembic is used to apply database migrations.
- Environment variables keep deployment-specific configuration and credentials outside the source code.
- CORS configuration allows the deployed frontend origin to communicate with the backend API.

The source code is maintained in a single GitHub repository containing both the frontend and backend.

## What was deliberately not built

- **Public candidate self-service portal:** applications are managed through the recruiter workflow. A separate public-facing candidate registration and application experience was not included.
- **Email/SMS notifications and calendar-provider integration:** interview and pipeline actions are managed within the application without external notification or calendar services.
- **Advanced enterprise integrations:** single sign-on, HR/payroll integrations, and external job-board synchronisation were not required for the assignment.
- **Large-scale distributed infrastructure:** the project uses a conventional frontend/API/database architecture rather than microservices, message queues, or multi-region infrastructure. This keeps the implementation manageable for the assignment's scale.
- **Always-on production infrastructure:** the backend currently uses free-tier hosting, which can introduce cold-start delays after inactivity. An always-on production service could be considered for a larger deployment.