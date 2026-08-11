# Architecture — Advanced Task Organization (Priority, Search, Filter, Sort)

## Purpose & scope
This feature adds **task priority** and **server-driven task organization** capabilities:
- **Priority** persisted in DB and exposed via REST/JSON.
- **Search** (text) and **filtering** (status, tag, due-date buckets) via query parameters on `GET /tasks/user`.
- **Sorting** via an allowlist (`created_at`, `due_date`, `priority`) with direction.
- Frontend adds **search/filter/sort controls**, wiring them to the API, and keeps authenticated-user isolation.

In-scope Jira stories:
- **EPMCDMETST-56434** Add Task Priority (DB + API + UI)
- **EPMCDMETST-56435** Backend Search and Filter Parameters for GET /tasks/user
- **EPMCDMETST-56436** Backend Sorting for GET /tasks/user
- **EPMCDMETST-56437** Frontend Search/Filter/Sort Controls and Wiring

## Evidence of current state (brownfield)
- Current task model lacks priority: `backend/flaskr/models/task_model.py`
- Current list endpoint: `GET /api/v1/tasks/user` in `backend/flaskr/routes/task_route.py` calls `TaskController.get_all_on_user()` in `backend/flaskr/controllers/task_controller.py`
- Current frontend task fetching does not pass query params: `frontend/src/services/api/tasks.ts`
- Current frontend filtering (today/overdue) is **client-only**: `frontend/src/routes/dashboard/_components/tasks/section.tsx`

## Current-state architecture
### Context diagram (current)
```mermaid
flowchart LR
  User((User)) -->|Browser| FE[React SPA (Vite)]
  FE -->|REST/JSON + JWT| BE[Flask API /api/v1]
  BE --> DB[(SQLite)]

  subgraph FE_FILES[Frontend evidence]
    FE1[frontend/src/services/api/tasks.ts\nGET /tasks/user no query params]
    FE2[frontend/src/routes/dashboard/_components/tasks/section.tsx\nclient-only filters]
  end

  subgraph BE_FILES[Backend evidence]
    BE1[backend/flaskr/routes/task_route.py\nGET /tasks/user]
    BE2[backend/flaskr/controllers/task_controller.py\nget_all_on_user()]
    BE3[backend/flaskr/models/task_model.py\nno priority]
  end
```

### Container/component diagram (current)
```mermaid
flowchart TB
  subgraph Frontend[Frontend: React + TS]
    TasksSection[TasksSection\n(section.tsx)] --> Queries[React Query\n(useGetTasksOnUserQuery)]
    Queries --> ApiClient[tasks API\n(frontend/src/services/api/tasks.ts)]
  end

  subgraph Backend[Backend: Flask]
    Routes[Task routes\n(task_route.py)] --> Controller[TaskController\n(task_controller.py)]
    Controller --> ORM[SQLAlchemy models]\n
    ORM --> SQLite[(SQLite DB)]
  end

  ApiClient -->|GET /api/v1/tasks/user| Routes
```

## Target-state architecture
### Context diagram (target)
```mermaid
flowchart LR
  User((User)) -->|Browser| FE[React SPA]
  FE -->|REST/JSON + JWT\nGET /tasks/user?q&status&tagId&due&sortBy&sortDir| BE[Flask API]
  BE --> DB[(SQLite)]

  FE -->|Create/Edit includes priority| BE

  subgraph Additions[New/changed capabilities]
    P[Priority persisted + displayed]
    Q[Server-side query: search/filter/sort]
    S[Sort allowlist enforced]
  end
  P --- BE
  Q --- BE
  S --- BE
```

### Container/component diagram (target)
```mermaid
flowchart TB
  subgraph Frontend[Frontend]
    Toolbar[Task Organization Toolbar\nSearch + Filters + Sort]
    TasksSection[TasksSection\n(section.tsx)]
    Toolbar --> TasksSection

    TasksSection --> Query[React Query queryKey = ['tasks', params]]
    Query --> ApiClient[tasks API\ngetTasksOnUserAPI(params)]

    CreateForm[Create/Edit Forms\n(add priority field)] --> Mutations[React Query mutations\n(invalidate ['tasks', *])]
  end

  subgraph Backend[Backend]
    Routes[task_route.py\nGET /tasks/user accepts query params]
    Controller[task_controller.py\nquery builder]
    Schemas[Marshmallow schemas\nTaskSchema includes priority]
    Model[task_model.py\npriority column]
    DB[(SQLite + Alembic migration)]

    Routes --> Controller
    Routes --> Schemas
    Controller --> Model
    Model --> DB
  end

  ApiClient --> Routes
  Mutations --> Routes
```

## Affected components
### Backend
- Routes: `backend/flaskr/routes/task_route.py` (extend `GET /tasks/user` signature)
- Controller: `backend/flaskr/controllers/task_controller.py` (compose SQLAlchemy query with filters/search/sort)
- Model: `backend/flaskr/models/task_model.py` (add `priority`)
- Schemas: `backend/flaskr/schemas/plain_schema.py`, `backend/flaskr/schemas/schema.py` (add `priority`, validate sort inputs at route level)
- Migration: `backend/migrations/versions/*_add_priority_to_tasks.py` (new)

### Frontend
- Types: `frontend/src/types/types.ts` (extend `Task` with `priority`)
- API: `frontend/src/services/api/tasks.ts` (add query params)
- Queries: `frontend/src/services/queries/tasks.ts` (queryKey includes params)
- UI: `frontend/src/routes/dashboard/_components/tasks/section.tsx` (replace/augment client-only filtering)
- Forms: `frontend/src/routes/dashboard/_components/tasks/create-form.tsx`, `edit-form.tsx` (priority input)
- Card display: `frontend/src/routes/dashboard/_components/tasks/card.tsx` (priority badge)

### Database
- Table `tasks` add column `priority` with default.
- Potential index: consider index for `priority` and/or `(user_id, is_archived, priority)` depending on scope; keep minimal to avoid unnecessary changes.

## Key architectural decisions
1. **Server-side query composition** for search/filter/sort.
   - Rationale: current frontend fetch returns all tasks and applies only a small filter (`today`, `overdue`) client-side (`frontend/src/routes/dashboard/_components/tasks/section.tsx`). Server-side supports scalable querying and consistent results.

2. **Sort allowlist** enforced in backend.
   - Rationale: prevent SQL injection / unsafe dynamic `order_by`. Allow only `created_at`, `due_date`, `priority` (per system rule).

3. **Keep REST endpoint stable**: enhance `GET /tasks/user` with optional query params instead of new endpoints.
   - Rationale: minimal surface-area changes; aligns with existing route structure (`backend/flaskr/routes/task_route.py`).

4. **Priority as enum-like integer** (1..3) or string enum (`LOW|MEDIUM|HIGH`) with validation.
   - Preferred: **string enum** for readability in JSON, validated by Marshmallow.

## Rejected alternatives
- **Client-only search/filter/sort**: rejected due to poor scalability and inability to query server-side.
- **Raw SQL string concatenation for sorting**: rejected due to security concerns; use SQLAlchemy attribute mapping with allowlist.
- **Separate endpoints** such as `/tasks/search`: rejected to keep API simpler; query params are sufficient.

## Non-functional considerations
### Security
- JWT already required for `/tasks/user` (`backend/flaskr/routes/task_route.py`). Preserve **user isolation** by always filtering on `TaskModel.user_id == get_jwt_identity()` (existing pattern in `TaskController.get_all_on_user()` in `backend/flaskr/controllers/task_controller.py`).
- Sort allowlist: never accept raw column names.

### Auditability
- No explicit audit log exists today; keep scope limited. Ensure `created_at` remains consistent (`backend/flaskr/models/task_model.py`).

### Maintainability
- Centralize query parsing and allowlist mapping within controller or helper function.
- Keep schema changes localized in `backend/flaskr/schemas/*`.

### Testability
- Controller query builder can be unit-tested; E2E tests (Playwright) can validate API integration.

