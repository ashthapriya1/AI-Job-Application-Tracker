"""Manage job applications in memory."""

from uuid import UUID

from app.models.job import JobApplication


class JobManager:
    """Keep a list of applications for the lifetime of this manager."""

    def __init__(self) -> None:
        self._jobs: list[JobApplication] = []

    def add_job(self, job: JobApplication) -> None:
        """Add a new application and reject duplicate IDs."""
        if not isinstance(job, JobApplication):
            raise TypeError("Job must be a JobApplication.")
        if any(existing.job_id == job.job_id for existing in self._jobs):
            raise ValueError(f"A job with ID {job.job_id} already exists.")
        self._jobs.append(job)

    def get_all_jobs(self) -> list[JobApplication]:
        """Return a copy of the application list in insertion order."""
        return self._jobs.copy()

    def find_job_by_id(self, job_id: UUID | str) -> JobApplication:
        """Return an application by UUID or raise KeyError if it is missing."""
        if isinstance(job_id, str):
            try:
                job_id = UUID(job_id)
            except ValueError as error:
                raise ValueError("Job ID must be a valid UUID.") from error
        if not isinstance(job_id, UUID):
            raise TypeError("Job ID must be a UUID or a UUID string.")

        for job in self._jobs:
            if job.job_id == job_id:
                return job
        raise KeyError(f"No job found with ID {job_id}.")

    def search_by_company(self, company_name: str) -> list[JobApplication]:
        """Return case-insensitive partial matches for the company name."""
        if not isinstance(company_name, str):
            raise TypeError("Company search must be a string.")
        query = company_name.strip().casefold()
        if not query:
            raise ValueError("Company search must not be blank.")
        return [job for job in self._jobs if query in job.company.casefold()]

    def filter_by_status(self, status: str) -> list[JobApplication]:
        """Return applications with the requested status."""
        JobApplication.validate_status(status)
        return [job for job in self._jobs if job.status == status]

    def count_jobs(self) -> int:
        """Return the number of stored applications."""
        return len(self._jobs)

    def update_job_status(
        self, job_id: UUID | str, status: str
    ) -> JobApplication:
        """Update the status and return the affected application."""
        job = self.find_job_by_id(job_id)
        job.status = status
        return job

    def delete_job(self, job_id: UUID | str) -> None:
        """Remove the application with the given ID."""
        self._jobs.remove(self.find_job_by_id(job_id))
