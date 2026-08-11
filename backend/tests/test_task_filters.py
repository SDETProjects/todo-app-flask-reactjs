"""Regression tests: overdue due-date filter correctness.

The ?due=overdue filter must exclude tasks whose status is COMPLETED,
regardless of their due_date.  These tests prove the fix for the bug
where the comparison was against the literal string 'TaskStatus.COMPLETED'
(which never matched) so completed tasks leaked into overdue results.
"""
from datetime import datetime, timedelta

import pytest

from flaskr.db import db as _db
from flaskr.models.task_model import TaskModel, TaskStatus, TaskPriority


@pytest.fixture
def overdue_tasks(app, user_a, tag):
    """Seed three tasks for user_a: overdue+pending, overdue+completed, future+pending."""
    yesterday = datetime.utcnow() - timedelta(days=1)
    tomorrow = datetime.utcnow() + timedelta(days=1)

    pending_overdue = TaskModel(
        title="Pending Overdue",
        content="C",
        status=TaskStatus.PENDING,
        priority=TaskPriority.MEDIUM,
        due_date=yesterday,
        user_id=user_a.id,
        tag_id=tag.id,
    )
    completed_overdue = TaskModel(
        title="Completed Overdue",
        content="C",
        status=TaskStatus.COMPLETED,
        priority=TaskPriority.MEDIUM,
        due_date=yesterday,
        user_id=user_a.id,
        tag_id=tag.id,
    )
    future_pending = TaskModel(
        title="Future Pending",
        content="C",
        status=TaskStatus.PENDING,
        priority=TaskPriority.MEDIUM,
        due_date=tomorrow,
        user_id=user_a.id,
        tag_id=tag.id,
    )
    _db.session.add_all([pending_overdue, completed_overdue, future_pending])
    _db.session.commit()
    return pending_overdue, completed_overdue, future_pending


class TestOverdueFilter:
    def test_overdue_excludes_completed_tasks(self, client, token_a, overdue_tasks):
        """Completed overdue tasks must not appear in ?due=overdue results."""
        resp = client.get(
            "/api/v1/tasks/user?due=overdue",
            headers={"Authorization": f"Bearer {token_a}"},
        )
        assert resp.status_code == 200
        titles = [t["title"] for t in resp.get_json()]
        assert "Completed Overdue" not in titles

    def test_overdue_includes_pending_overdue_tasks(self, client, token_a, overdue_tasks):
        """Pending overdue tasks must appear in ?due=overdue results."""
        resp = client.get(
            "/api/v1/tasks/user?due=overdue",
            headers={"Authorization": f"Bearer {token_a}"},
        )
        assert resp.status_code == 200
        titles = [t["title"] for t in resp.get_json()]
        assert "Pending Overdue" in titles

    def test_overdue_excludes_future_tasks(self, client, token_a, overdue_tasks):
        """Tasks due in the future must not appear in ?due=overdue results."""
        resp = client.get(
            "/api/v1/tasks/user?due=overdue",
            headers={"Authorization": f"Bearer {token_a}"},
        )
        assert resp.status_code == 200
        titles = [t["title"] for t in resp.get_json()]
        assert "Future Pending" not in titles

    def test_overdue_result_set_is_exactly_pending_overdue(self, client, token_a, overdue_tasks):
        """Exactly one task must be returned: the pending+overdue one."""
        resp = client.get(
            "/api/v1/tasks/user?due=overdue",
            headers={"Authorization": f"Bearer {token_a}"},
        )
        assert resp.status_code == 200
        data = resp.get_json()
        assert len(data) == 1
        assert data[0]["title"] == "Pending Overdue"
