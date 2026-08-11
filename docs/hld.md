# High-Level Design — Advanced Task Organization

## Feature overview (user-facing behavior)
Users can organize their active tasks with:
- **Priority** (e.g., High / Medium / Low) shown as a badge on task cards and editable in create/edit dialogs.
- **Search** by title/content (and optionally tag name).
- **Filters** for:
  - Status: PENDING / IN_PROGRESS / COMPLETED
  - Tag
  - Due-date buckets: all / today / overdue (existing UX)
- **Sorting** by:
  - Created date
  - Due date
  - Priority

### Existing behavior to preserve
- Active tasks shown on dashboard (`frontend/src/routes/dashboard/page.tsx` + tasks section)
- Tabs for `全部 / 今天 / 逾期` currently filter client-side (`frontend/src/routes/dashboard/_components/tasks/section.tsx`)
- Archive behavior and separate archived view (`frontend/src/routes/dashboard/archived/page.tsx`)

## Module & responsibility breakdown
### Backend (Flask)
- **Route layer** (`backend/flaskr/routes/task_route.py`)
  - Extend `GET /tasks/user` to accept query params and pass them to controller.
- **Controller layer** (`backend/flaskr/controllers/task_controller.py`)
  - Build SQLAlchemy query:
    - Always scope to `user_id` and `is_archived == False`.
    - Apply optional search/filter.
    - Apply allowlisted sort.
- **Model** (`backend/flaskr/models/task_model.py`)
  - Add `priority` column with default.
- **Schema** (`backend/flaskr/schemas/plain_schema.py`, `backend/flaskr/schemas/schema.py`)
  - Add priority to payload.
  - Validate incoming `priority`.

### Frontend (React)
- **API client** (`frontend/src/services/api/tasks.ts`)
  - Add optional params and build `axios.get(url, { params })`.
- **React Query** (`frontend/src/services/queries/tasks.ts`)
  - Query key includes params so caching works per combination.
- **UI** (`frontend/src/routes/dashboard/_components/tasks/section.tsx`)
  - Replace/augment client filter with toolbar that updates query params.
- **Forms**
  - Create/edit forms add priority selection (`create-form.tsx`, `edit-form.tsx`).

## REST API contract
Base prefix is currently used as `http://localhost:5000/api/v1/...` on frontend (`frontend/src/services/api/tasks.ts`).

### 1) Create task
**POST** `/api/v1/tasks`

Request JSON (add `priority`):
```json
{
  "title": "Buy milk",
  "content": "2 liters",
  "status": "PENDING",
  "dueDate": "2026-08-11T00:00:00Z",
  "tagId": 1,
  "priority": "MEDIUM"
}
```
Response: **201** (existing) with created resource or empty body (current implementation returns controller result; controller currently returns None).

### 2) List active tasks on user (enhanced)
**GET** `/api/v1/tasks/user`

Query params (all optional):
- `q`: string search across `title` and `content`.
- `status`: one of `PENDING|IN_PROGRESS|COMPLETED`.
- `tagId`: integer.
- `due`: one of `all|today|overdue|none` (none = tasks with null dueDate).
- `sortBy`: allowlist: `created_at|due_date|priority`.
- `sortDir`: `asc|desc`.

Response: **200** `TaskSchema[]`
```json
[
  {
    "id": 123,
    "title": "Buy milk",
    "content": "2 liters",
    "status": "PENDING",
    "dueDate": "2026-08-11T00:00:00Z",
    "isArchived": false,
    "createdAt": "2026-08-01T10:00:00Z",
    "tagName": "Groceries",
    "priority": "MEDIUM"
  }
]
```

### 3) Sorting rules
- If `sortBy` missing: default `created_at desc` (consistent with common UX; explicit order_by will be added because current query has none in `backend/flaskr/controllers/task_controller.py`).
- If `sortBy=due_date`, null due dates should be sorted last (implementation-dependent; in SQLite use `nulls_last`-like behavior via expression if needed; otherwise document current behavior).

### 4) Error handling
- **400** for invalid query param values (e.g., unsupported `sortBy`).
- **401** if missing/invalid JWT (already handled by `@jwt_required()` in `backend/flaskr/routes/task_route.py`).
- **500** for DB errors (current controller aborts with message).

## Data flow (Mermaid)
```mermaid
flowchart LR
  UI[Dashboard Task Toolbar] -->|updates params| RQ[React Query\nqueryKey=['tasks', params]]
  RQ -->|GET /tasks/user?params| API[Flask task_route.py]
  API --> CTRL[TaskController.get_all_on_user(params)]
  CTRL -->|SQLAlchemy query + filters + order_by| DB[(SQLite)]
  DB --> CTRL
  CTRL --> API
  API -->|TaskSchema[]| RQ
  RQ --> UI
```

## Authorization rules
- All endpoints involved remain **JWT-protected**.
- All list queries MUST filter `TaskModel.user_id == get_jwt_identity()` (pattern already present in `TaskController.get_all_on_user()` in `backend/flaskr/controllers/task_controller.py`).
- Tags remain global in DB (`backend/flaskr/models/tag_model.py`); task filtering by tag uses `TaskModel.tag_id`.

## Error-handling strategy
- Backend uses `flask_smorest.abort(code, message=...)` already (`backend/flaskr/controllers/task_controller.py`).
- For query param validation:
  - Route layer parses and validates `sortBy/sortDir/due/status` and aborts 400 with message.
  - Controller validates derived values again defensively.
- Frontend:
  - React Query surfaces errors; show inline error state near toolbar/task list.

