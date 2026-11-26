from typing import Annotated, Literal

from pydantic import AwareDatetime, Field, SecretStr

from .business_models import ID, Input, Metric, Name, Note


class Budget(Input):
    kind: Literal["budget_request"]
    name: Name
    parent_id: ID
    amount_minor: int = Field(gt=0, le=10**12, strict=True)
    currency: Literal["CNY", "USD", "EUR"]
    description: Note


class ProcessFreeze(Input):
    kind: Literal["process_freeze"]
    name: Name
    parent_id: ID
    parameters: list[Metric] = Field(min_length=1, max_length=100)
    description: Note = ""


class QualityRelease(Input):
    kind: Literal["quality_release"]
    name: Name
    parent_id: ID
    review_id: ID
    description: Note


class SamplePackage(Input):
    kind: Literal["sample_package"]
    name: Name
    parent_id: ID
    sample_ids: list[ID] = Field(min_length=1, max_length=100)
    file_ids: list[ID] = Field(default_factory=list, max_length=100)
    description: Note = ""


class Notebook(Input):
    kind: Literal["lab_note"]
    name: Name
    parent_id: ID
    steps: list[Name] = Field(min_length=1, max_length=100)
    file_ids: list[ID] = Field(default_factory=list, max_length=100)
    description: Note = ""


class NotebookRevision(Input):
    version: int = Field(ge=1, strict=True)
    steps: list[Name] = Field(min_length=1, max_length=100)
    description: Note = ""


class Simulation(Input):
    kind: Literal["simulation"]
    name: Name
    parent_id: ID
    parameters: list[Metric] = Field(min_length=1, max_length=100)
    description: Note = ""


class SimulationResult(Input):
    version: int = Field(ge=1, strict=True)
    status: Literal["completed", "failed"]
    log: Annotated[Note, Field(min_length=1)]
    result_file_id: ID | None = None


class VersionedDecision(Input):
    version: int = Field(ge=1, strict=True)
    decision: Literal["approved", "rejected", "adopted"]
    rationale: Annotated[Note, Field(min_length=1)]


class SignNote(Input):
    version: int = Field(ge=1, strict=True)


class ReportRequest(Input):
    project_id: ID
    object_ids: list[ID] = Field(default_factory=list, max_length=100)
    mode: Literal["report", "export"] = "report"
    watermark: Annotated[Note, Field(max_length=160)] = ""
    redact: bool = False
    password: SecretStr | None = Field(default=None, min_length=12, max_length=128)


class Window(Input):
    start: AwareDatetime
    end: AwareDatetime


class ResourceAvailability(Input):
    resource: ID
    windows: list[Window] = Field(min_length=1, max_length=100)


class TaskSlot(Input):
    task_id: ID
    version: int = Field(ge=1, strict=True)
    duration_minutes: int = Field(gt=0, le=10_080, strict=True)
    dependencies: list[ID] = Field(default_factory=list, max_length=50)
    equipment: ID


class ScheduleRequest(Input):
    project_id: ID
    tasks: list[TaskSlot] = Field(min_length=1, max_length=50)
    availability: list[ResourceAvailability] = Field(min_length=1, max_length=100)
    occupied: list[ResourceAvailability] = Field(default_factory=list, max_length=100)


class Subscription(Input):
    kind: Literal["report_subscription"]
    name: Name
    parent_id: ID
    interval_days: int = Field(ge=1, le=365, strict=True)
    recipients: list[ID] = Field(min_length=1, max_length=30)
    description: Note = ""
