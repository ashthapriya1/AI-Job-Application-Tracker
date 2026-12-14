"""Test the in-memory job manager's operations and errors."""

from uuid import uuid4

import pytest

from app.models import job as job_module
from app.models.job import JobApplication
from app.services.job_manager import JobManager


def test_add_list_and_count_jobs():
    manager = JobManager()
    first_job = JobApplication("Northwind Labs", "Developer")
    second_job = JobApplication("Contoso", "Engineer")

    assert manager.count_jobs() == 0
    manager.add_job(first_job)
    manager.add_job(second_job)

    jobs = manager.get_all_jobs()
    assert jobs == [first_job, second_job]
    assert manager.count_jobs() == 2
    jobs.clear()
    assert manager.get_all_jobs() == [first_job, second_job]


def test_rejects_duplicate_job_ids(monkeypatch):
    manager = JobManager()
    first_job = JobApplication("Northwind Labs", "Developer")
    monkeypatch.setattr(job_module, "uuid4", lambda: first_job.job_id)
    second_job = JobApplication("Contoso", "Engineer")
    manager.add_job(first_job)

    with pytest.raises(ValueError, match="already exists"):
        manager.add_job(second_job)

    assert manager.get_all_jobs() == [first_job]


def test_rejects_non_job_objects():
    manager = JobManager()

    with pytest.raises(TypeError, match="Job must be a JobApplication"):
        manager.add_job("Developer")

    assert manager.count_jobs() == 0


def test_find_job_by_uuid_or_serialized_id():
    manager = JobManager()
    job = JobApplication("Northwind Labs", "Developer")
    manager.add_job(job)

    assert manager.find_job_by_id(job.job_id) is job
    assert manager.find_job_by_id(str(job.job_id)) is job


@pytest.mark.parametrize(
    ("job_id", "error", "message"),
    [
        ("bad-id", ValueError, "valid UUID"),
        (123, TypeError, "UUID or a UUID string"),
    ],
)
def test_rejects_invalid_lookup_ids(job_id, error, message):
    with pytest.raises(error, match=message):
        JobManager().find_job_by_id(job_id)


def test_find_update_and_delete_report_missing_jobs():
    manager = JobManager()
    missing_id = uuid4()

    with pytest.raises(KeyError, match=str(missing_id)):
        manager.find_job_by_id(missing_id)
    with pytest.raises(KeyError, match=str(missing_id)):
        manager.update_job_status(missing_id, "Applied")
    with pytest.raises(KeyError, match=str(missing_id)):
        manager.delete_job(missing_id)


def test_search_by_company_matches_partial_names_ignoring_case():
    manager = JobManager()
    first_job = JobApplication("Northwind Labs", "Developer")
    second_job = JobApplication("Northwind Studio", "Engineer")
    manager.add_job(first_job)
    manager.add_job(second_job)
    manager.add_job(JobApplication("Contoso", "Developer"))

    assert manager.search_by_company("  NORTHWIND ") == [first_job, second_job]
    assert manager.search_by_company("labs") == [first_job]
    assert manager.search_by_company("unknown") == []


@pytest.mark.parametrize(
    ("query", "error"), [("  ", ValueError), (None, TypeError)]
)
def test_rejects_invalid_company_searches(query, error):
    with pytest.raises(error, match="Company search"):
        JobManager().search_by_company(query)


def test_filter_by_status_and_update_status():
    manager = JobManager()
    first_job = JobApplication("Northwind Labs", "Developer")
    second_job = JobApplication("Contoso", "Engineer", status="Applied")
    manager.add_job(first_job)
    manager.add_job(second_job)

    assert manager.filter_by_status("Applied") == [second_job]
    assert manager.filter_by_status("Interview") == []
    updated_job = manager.update_job_status(first_job.job_id, "Interview")
    assert updated_job is first_job
    assert first_job.status == "Interview"
    assert manager.filter_by_status("Interview") == [first_job]
    assert manager.filter_by_status("Saved") == []


def test_rejects_invalid_status_for_filter_and_update():
    manager = JobManager()
    job = JobApplication("Northwind Labs", "Developer")
    manager.add_job(job)

    with pytest.raises(ValueError, match="Status must be one of"):
        manager.filter_by_status("Unknown")
    with pytest.raises(ValueError, match="Status must be one of"):
        manager.update_job_status(job.job_id, "Unknown")

    assert job.status == "Saved"


def test_delete_job_leaves_other_jobs_in_place():
    manager = JobManager()
    first_job = JobApplication("Northwind Labs", "Developer")
    second_job = JobApplication("Contoso", "Engineer")
    manager.add_job(first_job)
    manager.add_job(second_job)

    manager.delete_job(str(first_job.job_id))

    assert manager.count_jobs() == 1
    assert manager.get_all_jobs() == [second_job]
    with pytest.raises(KeyError, match=str(first_job.job_id)):
        manager.find_job_by_id(first_job.job_id)
