"""Demonstrate the in-memory tracker with `python -m app.main`."""

from json import dumps

from app.models.job import JobApplication
from app.services.job_manager import JobManager


def main() -> None:
    """Create, read, update and delete sample applications."""
    manager = JobManager()
    first_job = JobApplication("Northwind Labs", "Developer", salary=75000)
    second_job = JobApplication("Contoso", "Engineer", status="Applied")
    manager.add_job(first_job)
    manager.add_job(second_job)
    print(f"Added {manager.count_jobs()} applications.")

    for job in manager.get_all_jobs():
        print(f"{job.role} at {job.company} ({job.status})")

    found_job = manager.find_job_by_id(first_job.job_id)
    print("Found this application by ID.")
    print(dumps(found_job.to_dict(), indent=2))

    company_matches = manager.search_by_company("northwind")
    print(f"Matches for 'northwind' = {len(company_matches)}")

    updated_job = manager.update_job_status(first_job.job_id, "Interview")
    print(f"Updated {updated_job.company} to {updated_job.status}.")
    interview_jobs = manager.filter_by_status("Interview")
    print(f"Applications at the Interview stage = {len(interview_jobs)}")

    manager.delete_job(second_job.job_id)
    print(f"Deleted the application for {second_job.company}.")
    print(f"Remaining applications = {manager.count_jobs()}")


if __name__ == "__main__":
    main()
