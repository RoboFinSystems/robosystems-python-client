from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="IngestReportResponseTotalsChecked")


@_attrs_define
class IngestReportResponseTotalsChecked:
  """The totals the report states, each checked against its terms as a rule on its section, counted by result: pass,
  fail, skipped (nothing to compare). A total is allowed the rounding of its own precision.

  """

  additional_properties: dict[str, int] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    ingest_report_response_totals_checked = cls()

    ingest_report_response_totals_checked.additional_properties = d
    return ingest_report_response_totals_checked

  @property
  def additional_keys(self) -> list[str]:
    return list(self.additional_properties.keys())

  def __getitem__(self, key: str) -> int:
    return self.additional_properties[key]

  def __setitem__(self, key: str, value: int) -> None:
    self.additional_properties[key] = value

  def __delitem__(self, key: str) -> None:
    del self.additional_properties[key]

  def __contains__(self, key: str) -> bool:
    return key in self.additional_properties
