# Schema

> This is a high-level implementation summary based on the project's SQLAlchemy models and development history. It describes the known entities, logical field types, relationships, and important constraints. It is not a generated PostgreSQL DDL listing. Exact column names, lengths, nullability, defaults, and database-native types should be verified against the current SQLAlchemy models and Alembic migrations before using this as a formal schema reference.

## Tables, columns, and logical types

The application uses the following SQLAlchemy model tables. The descriptions below summarise the main fields and their logical types.

| Table | Main columns / logical types |
|---|---|
| `users` | `id` (integer primary key), user identity and login fields (strings), password hash (string), role (string/enum-like value), account status (boolean where present), timestamps (datetime where present). |
| `jobs` | `id` (integer primary key), job title (string), department (string), job description (text), status (string), archive metadata (boolean/datetime where present), timestamps (datetime). |
| `applications` | `id` (integer primary key), `job_id` (integer foreign key), candidate name, email, and source (strings), notes (text), current stage and previous stage where applicable (strings), application and stage-update timestamps (datetime). |
| `interview_assignments` | `id` (integer primary key), `application_id` and `interviewer_id` (integer foreign keys), assignment metadata and timestamps (where present). |
| `interviews` | `id` (integer primary key), application and scheduling/assignment references (integer foreign keys), scheduled date/time (datetime), duration (integer), mode, location, or meeting-link fields (strings), status (string), notes (text where present), timestamps (datetime). |
| `feedback` | `id` (integer primary key), interview/application and interviewer references (integer foreign keys as implemented), feedback and rating fields (text and/or numeric), submission timestamp (datetime). |
| `application_history` | `id` (integer primary key), `application_id` and `actor_id` (integer foreign keys), `event_type` (string), `old_stage` and `new_stage` (nullable strings), `description` (text), `created_at` (timezone-aware datetime). |
| `stalled_alert_dismissals` | `id` (integer primary key), `application_id` (integer foreign key), stage-entry timestamp used to identify the dismissed alert (datetime), and any additional model timestamp fields. A uniqueness rule applies to the application and stage-entry timestamp together. |

## Relationships

- **Jobs → applications:** one job can have many applications; each application belongs to one job.
- **Applications ↔ interviewers:** many-to-many through `interview_assignments`. One application can have multiple interviewers, and one interviewer can be assigned to multiple applications.
- **Applications → interviews:** one application can have multiple interview records over time.
- **Applications → feedback:** feedback is associated with the relevant interview/application and interviewer according to the implemented model relationships.
- **Applications → application history:** one application can have multiple history events.
- **Users → application history:** one user can be the actor for multiple history events.
- **Applications → stalled-alert dismissals:** one application can have dismissal records associated with different stage-entry periods.

## Database constraints versus application rules

The implementation separates structural integrity constraints from contextual business rules.

### Database-level enforcement

Database constraints protect data integrity regardless of which application code path performs a write:

- Primary keys uniquely identify records.
- Foreign keys maintain relationships between related records.
- Required fields and column types enforce basic data validity.
- Unique constraints enforce configured uniqueness requirements, including the feedback uniqueness rule and the composite uniqueness of a stalled-alert dismissal for an application and stage-entry timestamp.
- A check constraint on `application_history.event_type` restricts stored event types to the supported event set.
- A database trigger prevents updates and deletes to application history, supporting its immutable audit-trail requirement.

### Application-level enforcement

The API enforces rules that depend on the authenticated user, current application state, or workflow context:

- Recruiter versus interviewer permissions.
- The allowed application-stage sequence.
- Rejection and reinstatement behaviour.
- Interviewer assignment checks before accessing an application or submitting feedback.
- Stalled-alert age calculations and the conditions for showing a new alert after a later stage change.
- Request validation and user-friendly error responses.

The database protects durable structural invariants, while the API enforces contextual business rules that require the authenticated user and current workflow state.

## Deliberate denormalisation

No major deliberate denormalisation is documented in the available project history. The design primarily uses related tables and foreign keys.

Dashboard metrics, stage breakdowns, and weekly totals are calculated from application data rather than maintained in separate manually synchronised summary tables.

## What would become a problem at 100x the data?

At substantially larger scale, the first challenges would likely involve query performance and operational capacity rather than the basic relational design.

- **Candidate search and filtering:** search, filtering, sorting, and pagination would require carefully designed indexes and query-plan reviews as application volume grows.
- **Dashboard aggregations:** calculations over applications and history could become slower. Pre-aggregation or caching may eventually be appropriate.
- **Application history growth:** the audit table grows continuously and may eventually require retention policies, partitioning, or archival.
- **CSV exports:** large exports should be streamed or generated asynchronously rather than loading very large result sets into memory.
- **Concurrent requests:** more users and API traffic may require connection-pool tuning, pagination limits, background jobs, and horizontal API scaling.
- **Database operations:** larger workloads would require stronger backup, monitoring, and recovery procedures.

These are future scaling considerations. The assignment implementation targets a modest-scale recruitment workflow and is not presented as a database architecture already optimised for a 100x production workload.