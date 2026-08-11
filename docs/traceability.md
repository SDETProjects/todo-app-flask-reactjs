<!-- docs/traceability.md -->
# Traceability Matrix — Advanced Task Organization

## Scope
Maps **Gaps → Enhancements → Jira Stories → Target Files** for Epic **EPMCDMETST-56433**.

**Stories:**
- **EPMCDMETST-56434** Add Task Priority (DB + API + UI)
- **EPMCDMETST-56435** Backend Search and Filter Parameters for GET `/tasks/user`
- **EPMCDMETST-56436** Backend Sorting for GET `/tasks/user`
- **EPMCDMETST-56437** Frontend Search/Filter/Sort Controls and Wiring

> Evidence paths below refer to *current brownfield implementation* locations where the gap is observable.

---

## Gaps → Enhancements → Jira → Target Files

| Gap ID | Genuine Functional Gap (Current State) | Repository Evidence (paths) | Enhancement ID | Jira Story | Target Files / Modules (LLD) |
|---|---|---|---|---|---|
| GAP-DATA-PRIORITY-001 | Tasks have no persisted priority field; cannot display or sort by priority | `backend/flaskr/models/task_model.py` (no `priority`); `backend/migrations/versions/` (no priority migration); `frontend/src/types/types.ts` (no `priority` field) | ENH-PRIORITY-001 | **EPMCDMETST-56434** | `backend/flaskr/models/task_model.py`; `backend/migrations/versions/*_add_priority_to_tasks.py`; `backend/flaskr/schemas/plain_schema.py`; `backend/flaskr/schemas/schema.py`; `backend/flaskr/controllers/task_controller.py`; `frontend/src/types/types.ts`; `frontend/src/routes/dashboard/_components/tasks/{card,create-form,edit-form}.tsx`; `frontend/src/schemas/task-schema.ts` |
| GAP-FUNC-SEARCH-001 | No server-side search for tasks (title/content); list returns all tasks for user | `backend/flaskr/routes/task_route.py` (GET `/tasks/user` exists without search params); `backend/flaskr/controllers/task_controller.py` (`get_all_on_user()` no search term); `frontend/src/services/api/tasks.ts` (GET without params) | ENH-SEARCH-001 | **EPMCDMETST-56435** | `backend/flaskr/routes/task_route.py`; `backend/flaskr/controllers/task_controller.py` |
| GAP-FUNC-FILTER-001 | Filtering is client-only and limited (today/overdue); cannot filter by status/tag via API | `frontend/src/routes/dashboard/_components/tasks/section.tsx` (client filter logic); `backend/flaskr/controllers/task_controller.py` (no filter composition) | ENH-FILTER-001 | **EPMCDMETST-56435** | `backend/flaskr/routes/task_route.py`; `backend/flaskr/controllers/task_controller.py` |
| GAP-FUNC-SORT-001 | No explicit, allowlisted server-side sorting; ordering is implicit/undefined | `backend/flaskr/controllers/task_controller.py` (no `order_by` in list query); `frontend/src/services/api/tasks.ts` (no sort params) | ENH-SORT-001 | **EPMCDMETST-56436** | `backend/flaskr/routes/task_route.py`; `backend/flaskr/controllers/task_controller.py` |
| GAP-UX-ORG-001 | No search/filter/sort toolbar; user cannot interactively organize tasks beyond basic tabs | `frontend/src/routes/dashboard/_components/tasks/section.tsx` (tabs only; no search box / sort select) | ENH-UX-ORG-001 | **EPMCDMETST-56437** | `frontend/src/routes/dashboard/_components/tasks/section.tsx`; `frontend/src/routes/dashboard/_components/tasks/organization-toolbar.tsx` (new) |
| GAP-INTEGRATION-QUERY-001 | Task query layer does not support parameterized fetching/caching by query state | `frontend/src/services/api/tasks.ts` (no params); `frontend/src/services/queries/tasks.ts` (query key not parameterized) | ENH-FE-QUERY-001 | **EPMCDMETST-56437** | `frontend/src/services/api/tasks.ts`; `frontend/src/services/queries/tasks.ts` |

---

## Story → Acceptance Criteria → Target File Index

### EPMCDMETST-56434 — Add Task Priority (DB + API + UI)
- **AC-56434-01/02 (API + persistence):**
  - `backend/flaskr/models/task_model.py`
  - `backend/migrations/versions/*_add_priority_to_tasks.py`
  - `backend/flaskr/schemas/plain_schema.py`
  - `backend/flaskr/controllers/task_controller.py`
  - `backend/flaskr/routes/task_route.py`
- **AC-56434-03 (UI badge + forms):**
  - `frontend/src/types/types.ts`
  - `frontend/src/routes/dashboard/_components/tasks/card.tsx`
  - `frontend/src/routes/dashboard/_components/tasks/create-form.tsx`
  - `frontend/src/routes/dashboard/_components/tasks/edit-form.tsx`
  - `frontend/src/schemas/task-schema.ts`

### EPMCDMETST-56435 — Backend Search + Filters for GET `/tasks/user`
- **AC-56435-01/02/03:**
  - `backend/flaskr/routes/task_route.py`
  - `backend/flaskr/controllers/task_controller.py`

### EPMCDMETST-56436 — Backend Sorting for GET `/tasks/user`
- **AC-56436-01/02/03:**
  - `backend/flaskr/routes/task_route.py`
  - `backend/flaskr/controllers/task_controller.py`

### EPMCDMETST-56437 — Frontend Toolbar + Wiring
- **AC-56437-01/02/03/04:**
  - `frontend/src/services/api/tasks.ts`
  - `frontend/src/services/queries/tasks.ts`
  - `frontend/src/routes/dashboard/_components/tasks/section.tsx`
  - `frontend/src/routes/dashboard/_components/tasks/organization-toolbar.tsx` (new)

---

## Notes for downstream publisher
- Commit paths expected by publisher:
  - `docs/implementation-manifest.yaml`
  - `docs/traceability.md`
- If repo scripts differ, update `build_and_test_commands` to match `frontend/package.json` and backend README.
