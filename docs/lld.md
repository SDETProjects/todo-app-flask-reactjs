# Low-Level Design — Advanced Task Organization

## Files to change / create
### Backend
- Change: `backend/flaskr/models/task_model.py`
- Change: `backend/flaskr/schemas/plain_schema.py`
- Change: `backend/flaskr/schemas/schema.py`
- Change: `backend/flaskr/controllers/task_controller.py`
- Change: `backend/flaskr/routes/task_route.py`
- Create: `backend/migrations/versions/xxx_add_priority_to_tasks.py` (new Alembic migration)

### Frontend
- Change: `frontend/src/types/types.ts`
- Change: `frontend/src/services/api/tasks.ts`
- Change: `frontend/src/services/queries/tasks.ts`
- Change: `frontend/src/routes/dashboard/_components/tasks/section.tsx`
- Change: `frontend/src/routes/dashboard/_components/tasks/card.tsx`
- Change: `frontend/src/routes/dashboard/_components/tasks/create-form.tsx`
- Change: `frontend/src/routes/dashboard/_components/tasks/edit-form.tsx`
- (Optional but recommended) Create: `frontend/src/routes/dashboard/_components/tasks/organization-toolbar.tsx`

## Database changes
### Add priority column
Current TaskModel fields: `title`, `content`, `status`, `due_date`, `is_archived`, `created_at`, `user_id`, `tag_id` in `backend/flaskr/models/task_model.py`.

Add:
- `priority` column, nullable = false, default = `MEDIUM`.

Implementation option (recommended for clarity):
- Add enum `TaskPriority(Enum): LOW|MEDIUM|HIGH`
- SQLAlchemy: `SaEnum(TaskPriority)`

#### Migration strategy (Alembic)
Create new migration file under `backend/migrations/versions/`.
- **upgrade()**
  - `op.batch_alter_table('tasks')` add column `priority` with `server_default='MEDIUM'` (or equivalent) and `nullable=False`.
- **downgrade()**
  - drop column `priority`.

Notes:
- SQLite enum handling: SQLAlchemy may represent enum as VARCHAR with CHECK; validate in schema regardless.

## Backend design

### 1) Model updates
**File:** `backend/flaskr/models/task_model.py`
- Add:
  - `class TaskPriority(Enum): LOW='LOW', MEDIUM='MEDIUM', HIGH='HIGH'`
  - `priority: Mapped[TaskPriority] = mapped_column(SaEnum(TaskPriority), nullable=False, default=TaskPriority.MEDIUM, index=True)`

### 2) Schema updates
**File:** `backend/flaskr/schemas/plain_schema.py`
- Extend `PlainTaskSchema` with:
  - `priority = fields.Str(validate=validate.OneOf(['LOW','MEDIUM','HIGH']), required=True)`

**File:** `backend/flaskr/schemas/schema.py`
- Ensure `TaskSchema` includes dump `priority`.
- If create/edit forms should default priority, frontend can set it; backend should also default at model level.

### 3) Route updates: query params
**File:** `backend/flaskr/routes/task_route.py`
- Extend `TasksOnUser.get()` to accept query args.

Because Flask-Smorest is used, simplest approach:
- Use `from flask import request`
- Read `request.args` fields:
  - `q = request.args.get('q')`
  - `status = request.args.get('status')`
  - `tag_id = request.args.get('tagId', type=int)`
  - `due = request.args.get('due')`
  - `sort_by = request.args.get('sortBy')`
  - `sort_dir = request.args.get('sortDir')`
- Validate allowlists; on invalid -> `abort(400, message='...')`
- Pass normalized params dict to controller.

### 4) Controller updates: query builder
**File:** `backend/flaskr/controllers/task_controller.py`

Refactor `get_all_on_user()` signature to `get_all_on_user(params: dict | None = None)`.

Pseudo-implementation details (function-level):

- Always:
  - `user_id = get_jwt_identity()`
  - base query:
    ```python
    q = (
      db.session.query(
        TaskModel.id,
        TaskModel.title,
        TaskModel.content,
        TaskModel.status,
        TaskModel.due_date,
        TaskModel.is_archived,
        TaskModel.created_at,
        TaskModel.priority,
        TagModel.name.label('tag_name'),
      )
      .join(TagModel, TaskModel.tag_id == TagModel.id)
      .where(TaskModel.user_id == user_id)
      .where(TaskModel.is_archived == False)
    )
    ```

- Search (`q` param):
  - If `params['q']` is non-empty after strip:
    - apply `ilike` on title/content:
      - `TaskModel.title.ilike(f"%{term}%")` OR `TaskModel.content.ilike(...)`

- Filters:
  - `status`: validate in route; apply `TaskModel.status == TaskStatus[status]` or compare string depending on enum mapping.
  - `tagId`: apply `TaskModel.tag_id == tag_id`
  - `due` buckets:
    - `today`: `due_date >= start_of_today AND due_date < start_of_tomorrow`
    - `overdue`: `due_date < start_of_today AND status != COMPLETED`
    - `none`: `due_date IS NULL`
    - `all`: no additional filter

- Sorting allowlist:
  - Map `sortBy` to SQLAlchemy column:
    ```python
    SORT_MAP = {
      'created_at': TaskModel.created_at,
      'due_date': TaskModel.due_date,
      'priority': TaskModel.priority,
    }
    ```
  - Direction:
    - `asc` => `col.asc()`
    - `desc` => `col.desc()`
  - Default: `created_at desc`
  - Never use raw user-provided string in `order_by`.

- Execute `.all()` and return.

### 5) Create/update endpoints
**Files:** `backend/flaskr/controllers/task_controller.py`, schemas
- `create(data)` should accept priority in payload and pass through `TaskModel(**create_data)`.
- `update(data, task_id)` should set `task.priority = data['priority']`.

## Frontend design

### 1) Types
**File:** `frontend/src/types/types.ts`
- Add:
  - `export type Priority = 'LOW' | 'MEDIUM' | 'HIGH';`
  - Update `Task` to include `priority: Priority;`

### 2) API client
**File:** `frontend/src/services/api/tasks.ts`
- Modify `getTasksOnUserAPI` to accept params:
  - `q?: string`
  - `status?: string`
  - `tagId?: number`
  - `due?: 'all'|'today'|'overdue'|'none'`
  - `sortBy?: 'created_at'|'due_date'|'priority'`
  - `sortDir?: 'asc'|'desc'`
- Use axios params:
  ```ts
  axios.get<Task[]>(url, { headers, params })
  ```
- Keep token usage via `useAuthStore.getState().token` (current pattern).

### 3) React Query keys
**File:** `frontend/src/services/queries/tasks.ts`
- Change query key to include params:
  - `queryKey: ['tasks', params]`
- Ensure `params` is stable (useMemo or serialize) in calling component to avoid refetch loops.

### 4) UI: toolbar + wiring
**File:** `frontend/src/routes/dashboard/_components/tasks/section.tsx`
- Replace current client-only `Tabs` filter with:
  - Search input
  - Status select
  - Tag select (reuse tags query `frontend/src/services/queries/tags.ts`)
  - Due filter tabs (keep labels)
  - Sort select + direction toggle

When any control changes, update local state `params` and pass to query hook.

### 5) UI: card + badge
**File:** `frontend/src/routes/dashboard/_components/tasks/card.tsx`
- Display priority badge (e.g., HIGH red, MEDIUM yellow, LOW gray).

### 6) Forms: create/edit
**Files:** `frontend/src/routes/dashboard/_components/tasks/create-form.tsx`, `edit-form.tsx`
- Add priority select with default `MEDIUM`.
- Update zod schema in `frontend/src/schemas/task-schema.ts` to include priority.

## Edge cases
- **Null due dates**:
  - `due=today|overdue` must exclude null due dates.
  - `due=none` returns only null due dates.
- **Combined filters**:
  - `q + status + tagId + due` should all apply (AND semantics), except search is OR across title/content.
- **Sort allowlist**:
  - Reject unknown `sortBy` in backend route layer with 400.
- **Invalid inputs**:
  - `tagId` non-int -> 400.
  - invalid `status` -> 400.

## Sequence diagram (primary flow: user searches and sorts)
```mermaid
sequenceDiagram
  participant U as User
  participant FE as React UI (TasksSection)
  participant RQ as React Query
  participant API as Flask /api/v1
  participant C as TaskController
  participant DB as SQLite

  U->>FE: Type in search box + choose sort
  FE->>RQ: setParams({q, sortBy, sortDir, ...})
  RQ->>API: GET /tasks/user?q=...&sortBy=priority&sortDir=desc (JWT)
  API->>C: get_all_on_user(params)
  C->>DB: SELECT ... WHERE user_id=? AND is_archived=0 AND ... ORDER BY ...
  DB-->>C: rows
  C-->>API: list of tasks
  API-->>RQ: 200 TaskSchema[]
  RQ-->>FE: data
  FE-->>U: Render filtered/sorted task cards with priority badge
```

