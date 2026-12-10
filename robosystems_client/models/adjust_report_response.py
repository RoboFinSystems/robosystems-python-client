from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.adjusted_line import AdjustedLine
  from ..models.adjusted_metric import AdjustedMetric
  from ..models.adjustment_entry import AdjustmentEntry


T = TypeVar("T", bound="AdjustReportResponse")


@_attrs_define
class AdjustReportResponse:
  """A period's adjustments and what they move.

  Attributes:
      report_id (str): The standardized report.
      entity_id (str): The company.
      period_end (datetime.date): The period the adjustments are on.
      scenario_id (None | str | Unset): The adjusted view: the slice the adjusted values and the metrics computed over
          them are kept in. Null until the framework has an adjustment.
      adjustment_id (None | str | Unset): The adjustment this call recorded, when it did.
      adjustments (list[AdjustmentEntry] | Unset): Every adjustment recorded for the period, those replaced included.
      lines (list[AdjustedLine] | Unset): Each line and total an adjustment moves: reported, adjustment and adjusted,
          with the adjustments that move it and the weight each enters at.
      not_applied (list[str] | Unset): Standing adjustments that move nothing: the report gives the line no value for
          the period, or gives it for another window than the one the adjustment was made on.
      metrics (list[AdjustedMetric] | Unset): Each of the framework's metrics computed over the adjusted view, beside
          its reported value.
  """

  report_id: str
  entity_id: str
  period_end: datetime.date
  scenario_id: None | str | Unset = UNSET
  adjustment_id: None | str | Unset = UNSET
  adjustments: list[AdjustmentEntry] | Unset = UNSET
  lines: list[AdjustedLine] | Unset = UNSET
  not_applied: list[str] | Unset = UNSET
  metrics: list[AdjustedMetric] | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    report_id = self.report_id

    entity_id = self.entity_id

    period_end = self.period_end.isoformat()

    scenario_id: None | str | Unset
    if isinstance(self.scenario_id, Unset):
      scenario_id = UNSET
    else:
      scenario_id = self.scenario_id

    adjustment_id: None | str | Unset
    if isinstance(self.adjustment_id, Unset):
      adjustment_id = UNSET
    else:
      adjustment_id = self.adjustment_id

    adjustments: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.adjustments, Unset):
      adjustments = []
      for adjustments_item_data in self.adjustments:
        adjustments_item = adjustments_item_data.to_dict()
        adjustments.append(adjustments_item)

    lines: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.lines, Unset):
      lines = []
      for lines_item_data in self.lines:
        lines_item = lines_item_data.to_dict()
        lines.append(lines_item)

    not_applied: list[str] | Unset = UNSET
    if not isinstance(self.not_applied, Unset):
      not_applied = self.not_applied

    metrics: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.metrics, Unset):
      metrics = []
      for metrics_item_data in self.metrics:
        metrics_item = metrics_item_data.to_dict()
        metrics.append(metrics_item)

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "report_id": report_id,
        "entity_id": entity_id,
        "period_end": period_end,
      }
    )
    if scenario_id is not UNSET:
      field_dict["scenario_id"] = scenario_id
    if adjustment_id is not UNSET:
      field_dict["adjustment_id"] = adjustment_id
    if adjustments is not UNSET:
      field_dict["adjustments"] = adjustments
    if lines is not UNSET:
      field_dict["lines"] = lines
    if not_applied is not UNSET:
      field_dict["not_applied"] = not_applied
    if metrics is not UNSET:
      field_dict["metrics"] = metrics

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.adjusted_line import AdjustedLine
    from ..models.adjusted_metric import AdjustedMetric
    from ..models.adjustment_entry import AdjustmentEntry

    d = dict(src_dict)
    report_id = d.pop("report_id")

    entity_id = d.pop("entity_id")

    period_end = datetime.date.fromisoformat(d.pop("period_end"))

    def _parse_scenario_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    scenario_id = _parse_scenario_id(d.pop("scenario_id", UNSET))

    def _parse_adjustment_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    adjustment_id = _parse_adjustment_id(d.pop("adjustment_id", UNSET))

    _adjustments = d.pop("adjustments", UNSET)
    adjustments: list[AdjustmentEntry] | Unset = UNSET
    if _adjustments is not UNSET:
      adjustments = []
      for adjustments_item_data in _adjustments:
        adjustments_item = AdjustmentEntry.from_dict(adjustments_item_data)

        adjustments.append(adjustments_item)

    _lines = d.pop("lines", UNSET)
    lines: list[AdjustedLine] | Unset = UNSET
    if _lines is not UNSET:
      lines = []
      for lines_item_data in _lines:
        lines_item = AdjustedLine.from_dict(lines_item_data)

        lines.append(lines_item)

    not_applied = cast(list[str], d.pop("not_applied", UNSET))

    _metrics = d.pop("metrics", UNSET)
    metrics: list[AdjustedMetric] | Unset = UNSET
    if _metrics is not UNSET:
      metrics = []
      for metrics_item_data in _metrics:
        metrics_item = AdjustedMetric.from_dict(metrics_item_data)

        metrics.append(metrics_item)

    adjust_report_response = cls(
      report_id=report_id,
      entity_id=entity_id,
      period_end=period_end,
      scenario_id=scenario_id,
      adjustment_id=adjustment_id,
      adjustments=adjustments,
      lines=lines,
      not_applied=not_applied,
      metrics=metrics,
    )

    adjust_report_response.additional_properties = d
    return adjust_report_response

  @property
  def additional_keys(self) -> list[str]:
    return list(self.additional_properties.keys())

  def __getitem__(self, key: str) -> Any:
    return self.additional_properties[key]

  def __setitem__(self, key: str, value: Any) -> None:
    self.additional_properties[key] = value

  def __delitem__(self, key: str) -> None:
    del self.additional_properties[key]

  def __contains__(self, key: str) -> bool:
    return key in self.additional_properties
