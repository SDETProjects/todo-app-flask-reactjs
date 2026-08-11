"""Regression tests: IDOR ownership enforcement on task mutations.

A second authenticated user must not be able to update, delete, or archive
a task they do not own.  All such attempts must return 404, not 200/204.
"""
import json


UPDATE_PAYLOAD = {
    "title": "Attempted Hijack",
    "content": "Content",
    "status": "PENDING",
    "priority": "MEDIUM",
}


class TestUpdateIDOR:
    def test_cross_user_update_returns_404(self, client, token_b, task_owned_by_a):
        """User B cannot update User A's task."""
        resp = client.put(
            f"/api/v1/tasks/{task_owned_by_a.id}",
            data=json.dumps(UPDATE_PAYLOAD),
            content_type="application/json",
            headers={"Authorization": f"Bearer {token_b}"},
        )
        assert resp.status_code == 404

    def test_own_task_update_succeeds(self, client, token_a, task_owned_by_a):
        """User A can update their own task."""
        resp = client.put(
            f"/api/v1/tasks/{task_owned_by_a.id}",
            data=json.dumps(UPDATE_PAYLOAD),
            content_type="application/json",
            headers={"Authorization": f"Bearer {token_a}"},
        )
        assert resp.status_code == 200

    def test_cross_user_update_leaves_task_intact(self, client, token_b, token_a, task_owned_by_a):
        """After a rejected cross-user update, the task is unchanged."""
        client.put(
            f"/api/v1/tasks/{task_owned_by_a.id}",
            data=json.dumps({**UPDATE_PAYLOAD, "title": "Stolen"}),
            content_type="application/json",
            headers={"Authorization": f"Bearer {token_b}"},
        )
        # Owner can still see original title via the archive endpoint (task is active)
        resp = client.get(
            "/api/v1/tasks/user",
            headers={"Authorization": f"Bearer {token_a}"},
        )
        assert resp.status_code == 200
        titles = [t["title"] for t in resp.get_json()]
        assert "User A Task" in titles
        assert "Stolen" not in titles


class TestDeleteIDOR:
    def test_cross_user_delete_returns_404(self, client, token_b, task_owned_by_a):
        """User B cannot delete User A's task."""
        resp = client.delete(
            f"/api/v1/tasks/{task_owned_by_a.id}",
            headers={"Authorization": f"Bearer {token_b}"},
        )
        assert resp.status_code == 404

    def test_own_task_delete_succeeds(self, client, token_a, task_owned_by_a):
        """User A can delete their own task."""
        resp = client.delete(
            f"/api/v1/tasks/{task_owned_by_a.id}",
            headers={"Authorization": f"Bearer {token_a}"},
        )
        assert resp.status_code == 204

    def test_cross_user_delete_leaves_task_in_db(self, client, token_b, token_a, task_owned_by_a):
        """After a rejected cross-user delete, the task still exists for its owner."""
        client.delete(
            f"/api/v1/tasks/{task_owned_by_a.id}",
            headers={"Authorization": f"Bearer {token_b}"},
        )
        resp = client.get(
            "/api/v1/tasks/user",
            headers={"Authorization": f"Bearer {token_a}"},
        )
        assert resp.status_code == 200
        ids = [t["id"] for t in resp.get_json()]
        assert task_owned_by_a.id in ids


class TestArchiveIDOR:
    def test_cross_user_archive_returns_404(self, client, token_b, task_owned_by_a):
        """User B cannot toggle archive on User A's task."""
        resp = client.patch(
            f"/api/v1/tasks/{task_owned_by_a.id}/toggle-archive",
            headers={"Authorization": f"Bearer {token_b}"},
        )
        assert resp.status_code == 404

    def test_own_task_archive_succeeds(self, client, token_a, task_owned_by_a):
        """User A can toggle archive on their own task."""
        resp = client.patch(
            f"/api/v1/tasks/{task_owned_by_a.id}/toggle-archive",
            headers={"Authorization": f"Bearer {token_a}"},
        )
        assert resp.status_code == 200

    def test_cross_user_archive_does_not_mutate_state(self, client, token_b, token_a, task_owned_by_a):
        """Archive state is unchanged after a rejected cross-user toggle."""
        client.patch(
            f"/api/v1/tasks/{task_owned_by_a.id}/toggle-archive",
            headers={"Authorization": f"Bearer {token_b}"},
        )
        # Task must still appear in the active (non-archived) list for owner
        resp = client.get(
            "/api/v1/tasks/user",
            headers={"Authorization": f"Bearer {token_a}"},
        )
        assert resp.status_code == 200
        ids = [t["id"] for t in resp.get_json()]
        assert task_owned_by_a.id in ids
