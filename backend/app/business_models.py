from __future__ import annotations

from datetime import date, datetime
import re
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, FiniteFloat, StringConstraints, model_validator

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
ID = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
Note = Annotated[str, StringConstraints(strip_whitespace=True, max_length=4000)]
Unit = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40)]
def require_date(value):
    if (isinstance(value, date) and not isinstance(value, datetime)) or (
        isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value)
    ):
        return value
    raise ValueError("日期必须采用 YYYY-MM-DD")


BusinessDate = Annotated[date, BeforeValidator(require_date)]
Number = Annotated[FiniteFloat, Field(strict=True)]
Stage = Literal["concept", "formula", "pilot", "scaleup"]
STAGES = {"concept": "概念验证", "formula": "配方验证", "pilot": "小试验证", "scaleup": "工艺放大"}
STAGE_BY_LABEL = {label: code for code, label in STAGES.items()}
STAGE_REQUIREMENTS = {
    "concept": ("project",),
    "formula": ("project", "material", "formula"),
    "pilot": ("project", "material", "formula", "batch", "sample", "test"),
    "scaleup": ("project", "material", "formula", "batch", "sample", "test", "characterization"),
}


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class Target(Input):
    name: Name
    unit: Unit
    condition: Note = ""
    operator: Literal["ge", "le", "eq"]
    value: Number


class Metric(Input):
    name: Name
    value: Number
    unit: Unit
    condition: Note = ""


class Project(Input):
    kind: Literal["project"]
    name: Name
    family: Name
    stage: Stage = "concept"
    description: Note = ""
    targets: list[Target] = Field(default_factory=list, max_length=100)

    @model_validator(mode="after")
    def unique_targets(self):
        keys = {(target.name, target.unit, target.condition) for target in self.targets}
        if len(keys) != len(self.targets):
            raise ValueError("项目指标目标重复")
        return self


class Material(Input):
    kind: Literal["material"]
    name: Name
    parent_id: ID
    family: Name
    description: Note = ""


class Formula(Input):
    kind: Literal["formula"]
    name: Name
    parent_id: ID
    recipe: Name
    revision: int = Field(ge=1, le=10000, strict=True)
    composition: dict[Name, Annotated[Number, Field(gt=0)]] = Field(min_length=1, max_length=50)
    description: Note = ""


class Batch(Input):
    kind: Literal["batch"]
    name: Name
    parent_id: ID
    produced_on: BusinessDate
    description: Note = ""


class Sample(Input):
    kind: Literal["sample"]
    name: Name
    parent_id: ID
    description: Note = ""


class Characterization(Input):
    kind: Literal["characterization"]
    name: Name
    parent_id: ID
    method: Name
    source_file_id: ID | None = None
    metrics: list[Metric] = Field(default_factory=list, max_length=100)
    description: Note = ""


class Risk(Input):
    kind: Literal["risk", "deviation"]
    name: Name
    parent_id: ID
    severity: Literal["low", "medium", "high", "critical"]
    description: Note = ""


class RiskUpdate(Input):
    version: int = Field(ge=1, strict=True)
    status: Literal["mitigating", "review", "closed"]
    measure: Annotated[Note, Field(min_length=1)]
    evidence_id: ID | None = None


class Task(Input):
    kind: Literal["task"]
    name: Name
    parent_id: ID
    assignee: ID
    priority: Literal["low", "normal", "high", "urgent"] = "normal"
    due_date: BusinessDate | None = None
    description: Note = ""


class TaskUpdate(Input):
    version: int = Field(ge=1, strict=True)
    status: Literal["open", "in_progress", "completed", "cancelled"]
    priority: Literal["low", "normal", "high", "urgent"]
    assignee: ID
    due_date: BusinessDate | None = None


class Review(Input):
    kind: Literal["review"]
    name: Name
    parent_id: ID
    stage: Stage
    description: Note = ""


class ReviewDecision(Input):
    version: int = Field(ge=1, strict=True)
    decision: Literal["approved", "rejected"]
    rationale: Annotated[Note, Field(min_length=1)]


class EvidenceLink(Input):
    kind: Literal["evidence_link"]
    name: Name
    parent_id: ID
    target_id: ID
    description: Annotated[Note, Field(min_length=1)]


class ProjectMember(Input):
    username: ID
    role: Literal["editor", "viewer"] | None


class ImportMetric(Input):
    column: ID
    name: Name
    source_unit: Unit
    unit: Unit
    factor: Number = Field(default=1, gt=0)
    offset: Number = 0
    condition: Note = ""
    required: bool = True

    @model_validator(mode="after")
    def conversion(self):
        if self.source_unit == self.unit and (self.factor != 1 or self.offset != 0):
            raise ValueError("相同单位无需转换")
        if self.source_unit != self.unit and self.factor == 1 and self.offset == 0:
            raise ValueError("单位变化时需要提供转换系数或偏移量")
        return self


class ImportRequest(Input):
    sample_id: ID
    name: Name
    x_column: ID | None = None
    metrics: list[ImportMetric] = Field(min_length=1, max_length=32)

    @model_validator(mode="after")
    def unique_columns(self):
        if len({item.column for item in self.metrics}) != len(self.metrics):
            raise ValueError("测试列映射重复")
        if len({(item.name, item.unit, item.condition) for item in self.metrics}) != len(self.metrics):
            raise ValueError("测试指标名称、单位和条件重复")
        if self.x_column in {item.column for item in self.metrics}:
            raise ValueError("横轴列不能同时作为指标列")
        return self


class Factor(Input):
    name: Name
    unit: Unit
    levels: list[Number] = Field(min_length=1, max_length=10)


class Constraint(Input):
    factor: Name
    operator: Literal["ge", "le", "eq"]
    value: Number
    unit: Unit


class ExperimentPlan(Input):
    kind: Literal["experiment_plan"]
    name: Name
    parent_id: ID
    date: BusinessDate
    factors: list[Factor] = Field(min_length=1, max_length=6)
    constraints: list[Constraint] = Field(default_factory=list, max_length=20)
    constraints_text: Note = ""


class AdvanceStage(Input):
    version: int = Field(ge=1, strict=True)
    review_id: ID


class ProjectUpdate(Input):
    version: int = Field(ge=1, strict=True)
    description: Note
    targets: list[Target] = Field(default_factory=list, max_length=100)


class RiskAssessment(Input):
    kind: Literal["risk_assessment"]
    name: Name
    parent_id: ID
    description: Annotated[Note, Field(min_length=1)]
