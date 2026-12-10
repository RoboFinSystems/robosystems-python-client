from typing import Optional

from pydantic import Field

from .base_model import BaseModel


class ListInvestorFrameworks(BaseModel):
  frameworks: Optional["ListInvestorFrameworksFrameworks"]


class ListInvestorFrameworksFrameworks(BaseModel):
  frameworks: list["ListInvestorFrameworksFrameworksFrameworks"]


class ListInvestorFrameworksFrameworksFrameworks(BaseModel):
  id: str
  name: str
  version: Optional[str]
  statements: list["ListInvestorFrameworksFrameworksFrameworksStatements"]
  metric_blocks: list["ListInvestorFrameworksFrameworksFrameworksMetricBlocks"] = Field(
    alias="metricBlocks"
  )
  line_count: int = Field(alias="lineCount")
  total_count: int = Field(alias="totalCount")
  mapping_count: int = Field(alias="mappingCount")


class ListInvestorFrameworksFrameworksFrameworksStatements(BaseModel):
  id: str
  name: str
  block_type: str = Field(alias="blockType")
  element_count: int = Field(alias="elementCount")


class ListInvestorFrameworksFrameworksFrameworksMetricBlocks(BaseModel):
  id: str
  name: str
  block_type: str = Field(alias="blockType")
  element_count: int = Field(alias="elementCount")


ListInvestorFrameworks.model_rebuild()
ListInvestorFrameworksFrameworks.model_rebuild()
ListInvestorFrameworksFrameworksFrameworks.model_rebuild()
