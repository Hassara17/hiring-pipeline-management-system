# Architecture

## Moving pieces and communication

The system is a three-layer web application:

1. **React frontend (Vite):** provides the recruiter and interviewer interfaces, forms, dashboards, application lists, interview management, and navigation.
2. **FastAPI backend:** exposes REST API endpoints, validates requests, authenticates users, enforces role permissions and workflow rules, and coordinates database operations.
3. **PostgreSQL database:** stores users, jobs, applications, assignments, interviews, feedback, history, and alert-dismissal data.

The frontend communicates with the backend over HTTP using Axios. The backend uses SQLAlchemy to communicate with PostgreSQL. Alembic manages database schema migrations. JWTs are used for authenticated requests, and backend dependencies check the current user's role before allowing protected operations.

## Where each piece runs

- **Frontend:** runs locally during development through the Vite development server, normally at `http://localhost:5173`.
- **Backend:** runs locally through Uvicorn, normally at `http://127.0.0.1:8000`.
- **API documentation:** FastAPI's Swagger UI is available at `http://127.0.0.1:8000/docs` while the backend is running.
- **Database:** PostgreSQL runs as a local database service and is accessed by the backend using its configured connection settings.

The project was developed and tested locally. A production deployment environment was not part of the completed implementation.

## Representative request: moving an application to the next stage

1. A recruiter opens an application in the React frontend and chooses the next pipeline stage.
2. The frontend sends an authenticated HTTP request to the relevant FastAPI application endpoint, including the requested stage and JWT authorization information.
3. FastAPI validates the request, identifies the current user, and checks that the user has the recruiter role.
4. The backend loads the application from PostgreSQL through SQLAlchemy and checks the permitted transition. A normal transition must follow the defined sequence: Applied → Screening → Interview → Offer → Hired. Rejection and reinstatement have their own rules.
5. If the transition is valid, the backend updates the application and records the corresponding event in application history, including the actor and relevant old/new stage information.
6. The transaction is committed to PostgreSQL. The API returns the updated result, and the frontend refreshes the displayed application state and history.
7. If validation or authorization fails, the API returns an error response and the frontend displays the failure rather than treating the operation as successful.

## What was deliberately not built

- **Production hosting and deployment automation:** the application was developed and tested locally; production infrastructure was outside the assignment's immediate scope.
- **A public candidate self-service portal:** applications are managed through the recruiter workflow; a separate public-facing candidate registration and application experience was not included.
- **Email/SMS notifications and calendar-provider integration:** interview and pipeline actions are managed in the application, without external notification or calendar services.
- **Advanced enterprise integrations:** single sign-on, HR/payroll integrations, and external job-board synchronisation were not required for the assignment.
- **Large-scale distributed infrastructure:** the project uses a conventional frontend/API/database architecture rather than microservices, queues, or a multi-region deployment. This keeps the implementation manageable for the assignment's scale.
