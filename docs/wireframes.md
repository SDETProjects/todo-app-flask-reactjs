# Wireframes — Advanced Task Organization

## Desktop (Dashboard / Active Tasks)

```
+----------------------------------------------------------------------------------+
| Navbar: [Todo]                               [Tags] [Archived] [Logout]          |
+----------------------------------------------------------------------------------+
|                                  (Create Task Button)                             |
|                                [ + Create Task ]                                  |
+----------------------------------------------------------------------------------+
| Search: [ 🔍 Search title/content...______________ ]  Status: [All v]  Tag: [All v]|
| Due: [ 全部 ] [ 今天 ] [ 逾期 ] [ 无日期 ]          Sort: [ Priority v ] [⬍ asc/desc] |
+----------------------------------------------------------------------------------+
| Loading State (when fetching):                                                    |
|  [Skeleton Card]  [Skeleton Card]  [Skeleton Card]                                |
+----------------------------------------------------------------------------------+
| Task Grid (cards):                                                                |
| +--------------------------+  +--------------------------+  +------------------+   |
| | Buy milk                 |  | Finish report            |  | Dentist appt     |   |
| | [HIGH] [PENDING]         |  | [MEDIUM] [IN_PROGRESS]   |  | [LOW] [PENDING]  |   |
| | Tag: Groceries           |  | Tag: Work                |  | Tag: Health      |   |
| | Due: 2026-08-11          |  | Due: (none)              |  | Due: 2026-08-12  |   |
| | [View] [Edit] [Archive]  |  | [View] [Edit] [Archive]  |  | [View] [Edit]... |   |
| +--------------------------+  +--------------------------+  +------------------+   |
+----------------------------------------------------------------------------------+
| Empty State (when no results):                                                    |
|  No tasks match your search/filter. [Clear filters]                               |
+----------------------------------------------------------------------------------+
| Error State:                                                                      |
|  Could not load tasks. [Retry]                                                    |
+----------------------------------------------------------------------------------+
```

### Priority badge styles
- HIGH: strong contrast (e.g., dark/red) + text "HIGH"
- MEDIUM: medium emphasis
- LOW: subtle

## Narrow screen (mobile)

```
+-----------------------------------+
| Navbar (hamburger)      [Logout]  |
+-----------------------------------+
|           [ + Create Task ]       |
+-----------------------------------+
| [Search____________________]      |
| [Status: All v]  [Tag: All v]     |
| Due: [全部] [今天] [逾期] [无日期] |
| Sort: [Priority v] [asc/desc]     |
+-----------------------------------+
| Task Card (stacked):              |
| Buy milk                          |
| [HIGH] [PENDING]                  |
| Tag: Groceries                    |
| Due: 2026-08-11                   |
| [View] [Edit] [Archive]           |
+-----------------------------------+
| ...                               |
+-----------------------------------+
```

## Create/Edit Task dialog (priority input)

```
+----------------------------------------+
| Create Task                              |
+----------------------------------------+
| Title:    [________________________]    |
| Content:  [________________________]    |
| Status:   [PENDING v]                   |
| Tag:      [Groceries v]                 |
| Due Date: [ yyyy-mm-dd ] (optional)     |
| Priority: [ MEDIUM v ]                  |
|                                        |
|                [Cancel] [Save]          |
+----------------------------------------+
```

## Accessibility notes
- Search input must have an associated label (visible or `aria-label`).
- All selects (Status/Tag/Sort/Priority) must be keyboard accessible and announce current value.
- Due filter tabs must be reachable via keyboard (left/right) and have clear focus outline.
- Sort direction toggle must have `aria-pressed` or an accessible label (e.g., "Sort ascending").
- Priority badge should not rely on color alone; always include text (HIGH/MEDIUM/LOW).

