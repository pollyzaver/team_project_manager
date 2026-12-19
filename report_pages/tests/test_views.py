"""Тесты страниц отчётов (они открыты и для неавторизованных)."""
import pytest
from django.urls import reverse

from conftest import future_day


@pytest.mark.parametrize(
    "name", ["stats", "projects", "tasks", "deadlines", "workload"]
)
def test_reports_public(client, db, name):
    assert client.get(reverse(f"reports:{name}")).status_code == 200


def test_stats_counts(client, task, done_task):
    response = client.get(reverse("reports:stats"))
    assert response.context["totals"]["total"] == 2
    assert response.context["totals"]["done"] == 1
    assert response.context["members_count"] == 1


def test_deadlines_free_members(client, task, another_user):
    response = client.get(
        reverse("reports:deadlines"), {"date": task.due_date.isoformat()}
    )
    free = list(response.context["free_members"])
    assert another_user in free
    assert task.assignee not in free


def test_deadlines_bad_date(client, db):
    response = client.get(reverse("reports:deadlines"), {"date": "bad"})
    assert response.status_code == 200
    assert response.context["error"]


def test_workload_minimum(client, task):
    response = client.get(reverse("reports:workload"), {"min": 2})
    assert list(response.context["members"]) == []
    response = client.get(reverse("reports:workload"), {"min": 1})
    assert len(response.context["members"]) == 1


def test_stats_nearest_future_date(client, task):
    assert task.due_date >= future_day(0)
    response = client.get(reverse("reports:stats"))
    assert task in list(response.context["nearest"])
