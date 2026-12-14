"""Test application validation, timestamps and serialization."""

import json
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock
from uuid import UUID, uuid4

import pytest

from app.models import job as job_module
from app.models.job import JobApplication


def test_new_job_has_defaults_and_normalized_text():
    job = JobApplication("  Northwind Labs  ", " Python Developer ")

    assert job.company == "Northwind Labs"
    assert job.role == "Python Developer"
    assert job.salary is None
    assert job.status == "Saved"
    assert job.created_at.tzinfo is timezone.utc
    assert job.updated_at == job.created_at


def test_job_ids_are_unique_read_only_uuid4_values():
    first_job = JobApplication("Northwind Labs", "Developer")
    second_job = JobApplication("Northwind Labs", "Developer")

    assert isinstance(first_job.job_id, UUID)
    assert first_job.job_id.version == second_job.job_id.version == 4
    assert first_job.job_id != second_job.job_id
    with pytest.raises(AttributeError):
        first_job.job_id = uuid4()


@pytest.mark.parametrize(
    "status", ["Saved", "Applied", "Interview", "Offer", "Rejected"]
)
def test_accepts_each_status(status):
    job = JobApplication("Northwind Labs", "Developer", status=status)
    assert job.status == status


@pytest.mark.parametrize("salary", [None, 0, 75000, 75000.50])
def test_accepts_optional_non_negative_salaries(salary):
    job = JobApplication("Northwind Labs", "Developer", salary=salary)
    assert job.salary == salary


@pytest.mark.parametrize(
    ("field", "value", "error", "message"),
    [
        ("company", "", ValueError, "Company must not be blank"),
        ("company", " \t", ValueError, "Company must not be blank"),
        ("company", 123, TypeError, "Company must be a string"),
        ("role", " ", ValueError, "Role must not be blank"),
        ("role", None, TypeError, "Role must be a string"),
        ("salary", -1, ValueError, "finite and non-negative"),
        ("salary", float("nan"), ValueError, "finite and non-negative"),
        ("salary", float("inf"), ValueError, "finite and non-negative"),
        ("salary", "75000", TypeError, "Salary must be a number or None"),
        ("salary", True, TypeError, "Salary must be a number or None"),
        ("status", "Hired", ValueError, "Status must be one of"),
        ("status", "saved", ValueError, "Status must be one of"),
        ("status", None, TypeError, "Status must be a string"),
    ],
)
def test_invalid_values_fail_on_create_and_edit(field, value, error, message):
    fields = {"company": "Northwind Labs", "role": "Developer"}
    job = JobApplication(**fields)
    original_data = job.to_dict()

    with pytest.raises(error, match=message):
        JobApplication(**{**fields, field: value})
    with pytest.raises(error, match=message):
        setattr(job, field, value)

    assert job.to_dict() == original_data


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("company", "Contoso"),
        ("role", "Engineer"),
        ("salary", 0),
        ("status", "Applied"),
    ],
)
def test_updates_timestamp_only_when_data_changes(monkeypatch, field, value):
    created_at = datetime(2026, 1, 1, tzinfo=timezone.utc)
    updated_at = created_at + timedelta(seconds=1)
    clock = Mock()
    clock.now.side_effect = [created_at, updated_at]
    monkeypatch.setattr(job_module, "datetime", clock)
    job = JobApplication("Northwind Labs", "Developer")

    setattr(job, field, value)
    setattr(job, field, value)

    assert getattr(job, field) == value
    assert job.created_at == created_at
    assert job.updated_at == updated_at
    assert job.updated_at.tzinfo is timezone.utc


def test_timestamp_advances_when_edits_share_a_clock_tick(monkeypatch):
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    clock = Mock()
    clock.now.return_value = now
    monkeypatch.setattr(job_module, "datetime", clock)
    job = JobApplication("Northwind Labs", "Developer")

    job.status = "Applied"
    first_update = job.updated_at
    job.status = "Interview"

    assert job.created_at < first_update < job.updated_at


def test_to_dict_can_be_encoded_as_json():
    job = JobApplication("Northwind Labs", "Developer", status="Offer")

    data = json.loads(json.dumps(job.to_dict(), allow_nan=False))

    assert data == {
        "job_id": str(job.job_id),
        "company": "Northwind Labs",
        "role": "Developer",
        "salary": None,
        "status": "Offer",
        "created_at": job.created_at.isoformat(),
        "updated_at": job.updated_at.isoformat(),
    }
