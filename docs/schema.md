# Schema

> This is a high-level implementation summary based on the project structure and development history available while preparing the documentation. It records the known entities and important fields/relationships; it is not a generated PostgreSQL DDL listing. Exact optional columns and database-native type declarations should be checked against the current Alembic migrations before treating this as a formal schema reference.

## Tables, columns, and types

The application uses the following SQLAlchemy model tables. The types below describe the logical types used by the application; exact lengths, nullability, defaults, and optional columns may vary by migration.

| Table | Main columns / logical types |
|---|---|
| `users` | `id` (integer primary key), user identity and login fields (strings), password hash (string), role (string/enum-like value), timestamps (datetime where present). |
| `jobs` | `id` (integer primary key), job title (string), department (string), job description (text), status (string), archive/status metadata and timestamps (boolean/datetime where present). |
| `applications` | `id` (integer primary key), `job_id` (integer foreign key), candidate name/email/source (strings), notes (text), current stage and prior stage where applicable (strings), applied/stage-updated timestamps (datetime). |
| `interview_assignments` | `id` (integer primary key), `application_id` and `interviewer_id` (integer foreign keys), assignment metadata/timestamp (datetime where present). |
| `interviews` | `id` (integer primary key), application and scheduling/assignment references (integer foreign keys), scheduled date/time (datetime), duration (integer), mode/location or meeting-link fields (strings), status (string), notes (text where present), timestamps (datetime). |
| `feedback` | `id` (integer primary key), interview/application and interviewer references (integer foreign keys as implemented), feedback/rating fields (text and/or numeric), submission timestamp (datetime). |
| `application_history` | `id` (integer primary key), `application_id` and `actor_id` (integer foreign keys), `event_type` (string), `old_stage` and `new_stage` (nullable strings), `description` (text), `created_at` (timezone-aware datetime). |
| `stalled_alert_dismissals` | `id` (integer primary key), `application_id` (integer foreign key), stage-entry timestamp used to identify the dismissed alert (datetime), plus any model timestamp fields. A uniqueness rule applies to the application and stage-entry timestamp together. |

## Relationships

- **Jobs → applications:** one job can have many applications; each application belongs to one job.
- **Applications ↔ interviewers:** many-to-many through `interview_assignments`. One application can have multiple interviewers, and one interviewer can be assigned to multiple applications.
- **Applications → interviews:** an application can have multiple interview records over time.
- **Applications → feedback:** feedback records are associated with the relevant interview/application and interviewer according to the implemented model relationships.
- **Applications → application history:** one application can have many history events.
- **Users → application history:** one user can be the actor for many history events.
- **Applications → stalled-alert dismissals:** an application can have dismissal records associated with particular stage-entry periods.

## Database constraints versus application rules

**Database-level enforcement** is used for structural integrity that should hold regardless of which code path writes the data:

- Primary keys and foreign keys protect record identity and relationships.
- Required fields and column types protect basic data validity.
- Unique constraints protect uniqueness requirements, including the feedback uniqueness rule and the composite uniqueness of an alert dismissal for an application/stage-entry period.
- A check constraint on `application_history.event_type` limits stored event types to the supported event set.
- A database trigger protects application history from updates/deletes, supporting its immutable audit-trail requirement.

**Application-level enforcement** is used for rules that depend on workflow context or the current user:

- Recruiter versus interviewer permissions.
- The allowed stage sequence and rejection/reinstatement behaviour.
- Whether an interviewer is assigned to a particular application before accessing it or submitting feedback.
- Stalled-alert age calculations and the rule for showing a new alert after a later stage change.
- Request validation and user-friendly error responses.

The database enforces durable structural invariants; the API enforces contextual business rules that require the authenticated user and current workflow state.

## Deliberate denormalisation

No major deliberate denormalisation is documented in the available project history. The design primarily uses related tables and foreign keys. Dashboard breakdowns and weekly totals are calculated from application data rather than maintained as separate manually synchronised summary tables.

## What would become a problem at 100x the data

The first pressure points would likely be query performance and operational capacity rather than the basic relational model:

- Candidate search, filtering, sorting, and pagination would need carefully designed indexes and query-plan review as applications grow.
- Dashboard aggregations over applications and history could become slower; pre-aggregation or caching may eventually be appropriate.
- Application history grows continuously and may need retention, partitioning, or archival policies at much larger scale.
- Large CSV exports should be streamed or generated asynchronously rather than loading very large result sets into memory.
- More concurrent users and API requests may require connection-pool tuning, pagination limits, background jobs, and horizontal scaling of the API.

These are future scaling considerations; the assignment implementation was designed for a local, modest-scale deployment rather than a 100x production workload.
