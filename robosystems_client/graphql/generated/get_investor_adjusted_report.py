from typing import Optional

from pydantic import Field

from .base_model import BaseModel


class GetInvestorAdjustedReport(BaseModel):
  adjusted_report: Optional["GetInvestorAdjustedReportAdjustedReport"] = Field(
    alias="adjustedReport"
  )


class GetInvestorAdjustedReportAdjustedReport(BaseModel):
  report_id: str = Field(alias="reportId")
  entity_id: str = Field(alias="entityId")
  period_end: str = Field(alias="periodEnd")
  scenario_id: Optional[str] = Field(alias="scenarioId")
  adjustment_id: Optional[str] = Field(alias="adjustmentId")
  adjustments: list["GetInvestorAdjustedReportAdjustedReportAdjustments"]
  lines: list["GetInvestorAdjustedReportAdjustedReportLines"]
  not_applied: list[str] = Field(alias="notApplied")
  metrics: list["GetInvestorAdjustedReportAdjustedReportMetrics"]


class GetInvestorAdjustedReportAdjustedReportAdjustments(BaseModel):
  id: str
  element: str
  amount: float
  reason: Optional[str]
  category: Optional[str]
  period_start: Optional[str] = Field(alias="periodStart")
  created_by: Optional[str] = Field(alias="createdBy")
  created_at: Optional[str] = Field(alias="createdAt")
  suggested_by: Optional[str] = Field(alias="suggestedBy")
  supersedes: Optional[str]
  superseded_by: Optional[str] = Field(alias="supersededBy")
  withdrawn_at: Optional[str] = Field(alias="withdrawnAt")
  withdrawn_by: Optional[str] = Field(alias="withdrawnBy")
  accepted_by: Optional[str] = Field(alias="acceptedBy")
  accepted_at: Optional[str] = Field(alias="acceptedAt")


class GetInvestorAdjustedReportAdjustedReportLines(BaseModel):
  element: str
  name: Optional[str]
  kind: str
  reported: float
  adjustment: float
  adjusted: float
  fact_id: Optional[str] = Field(alias="factId")
  reported_fact_id: str = Field(alias="reportedFactId")
  adjustment_ids: list[str] = Field(alias="adjustmentIds")
  weights: list[float]


class GetInvestorAdjustedReportAdjustedReportMetrics(BaseModel):
  element: Optional[str]
  name: Optional[str]
  reported: Optional[float]
  adjusted: float
  fact_id: str = Field(alias="factId")
  reported_fact_id: Optional[str] = Field(alias="reportedFactId")
  formula: Optional[str]
  source_fact_ids: list[str] = Field(alias="sourceFactIds")


GetInvestorAdjustedReport.model_rebuild()
GetInvestorAdjustedReportAdjustedReport.model_rebuild()
