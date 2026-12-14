"""Represent a single job application."""

from datetime import datetime, timedelta, timezone
from math import isfinite
from uuid import UUID, uuid4


class JobApplication:
    """Store validated application data and track when it changes."""

    _STATUSES = ("Saved", "Applied", "Interview", "Offer", "Rejected")

    def __init__(
        self,
        company: str,
        role: str,
        salary: int | float | None = None,
        status: str = "Saved",
    ) -> None:
        self._company = self._validate_text(company, "Company")
        self._role = self._validate_text(role, "Role")
        self._salary = self._validate_salary(salary)
        self._status = self.validate_status(status)
        self._job_id = uuid4()
        self._created_at = datetime.now(timezone.utc)
        self._updated_at = self._created_at

    @property
    def job_id(self) -> UUID:
        return self._job_id

    @property
    def company(self) -> str:
        return self._company

    @company.setter
    def company(self, company: str) -> None:
        company = self._validate_text(company, "Company")
        if company != self._company:
            self._company = company
            self._mark_updated()

    @property
    def role(self) -> str:
        return self._role

    @role.setter
    def role(self, role: str) -> None:
        role = self._validate_text(role, "Role")
        if role != self._role:
            self._role = role
            self._mark_updated()

    @property
    def salary(self) -> int | float | None:
        return self._salary

    @salary.setter
    def salary(self, salary: int | float | None) -> None:
        salary = self._validate_salary(salary)
        if salary != self._salary:
            self._salary = salary
            self._mark_updated()

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, status: str) -> None:
        status = self.validate_status(status)
        if status != self._status:
            self._status = status
            self._mark_updated()

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def updated_at(self) -> datetime:
        return self._updated_at

    def to_dict(self) -> dict[str, str | int | float | None]:
        """Return application data with the UUID and timestamps as strings."""
        return {
            "job_id": str(self.job_id),
            "company": self.company,
            "role": self.role,
            "salary": self.salary,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @staticmethod
    def _validate_text(value: str, field: str) -> str:
        if not isinstance(value, str):
            raise TypeError(f"{field} must be a string.")
        value = value.strip()
        if not value:
            raise ValueError(f"{field} must not be blank.")
        return value

    @staticmethod
    def _validate_salary(salary: int | float | None) -> int | float | None:
        if salary is None:
            return None
        if isinstance(salary, bool) or not isinstance(salary, (int, float)):
            raise TypeError("Salary must be a number or None.")
        if salary < 0 or (isinstance(salary, float) and not isfinite(salary)):
            raise ValueError("Salary must be finite and non-negative.")
        return salary

    @classmethod
    def validate_status(cls, status: str) -> str:
        """Return a valid status or raise an error with the allowed values."""
        if not isinstance(status, str):
            raise TypeError("Status must be a string.")
        if status not in cls._STATUSES:
            allowed_statuses = ", ".join(cls._STATUSES)
            raise ValueError(f"Status must be one of: {allowed_statuses}.")
        return status

    def _mark_updated(self) -> None:
        now = datetime.now(timezone.utc)
        # Separate edits that occur within the same clock tick.
        next_timestamp = self._updated_at + timedelta(microseconds=1)
        self._updated_at = max(now, next_timestamp)
