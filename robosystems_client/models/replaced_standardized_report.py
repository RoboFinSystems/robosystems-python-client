from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="ReplacedStandardizedReport")


@_attrs_define
class ReplacedStandardizedReport:
  """A standardized report named with the mapping it was made through.

  Attributes:
      report_id (str): The standardized report's id.
      period_end (datetime.date | None | Unset): The period it is for.
      mapping_id (None | str | Unset): The mapping it was made through.
      mapping_version (int | None | Unset): That mapping's version.
      mapping_status (None | str | Unset): That mapping version's standing, `draft` or `reviewed`: its own while the
          version is held, and once it has been replaced, what it was when it went.
  """

  report_id: str
  period_end: datetime.date | None | Unset = UNSET
  mapping_id: None | str | Unset = UNSET
  mapping_version: int | None | Unset = UNSET
  mapping_status: None | str | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    report_id = self.report_id

    period_end: None | str | Unset
    if isinstance(self.period_end, Unset):
      period_end = UNSET
    elif isinstance(self.period_end, datetime.date):
      period_end = self.period_end.isoformat()
    else:
      period_end = self.period_end

    mapping_id: None | str | Unset
    if isinstance(self.mapping_id, Unset):
      mapping_id = UNSET
    else:
      mapping_id = self.mapping_id

    mapping_version: int | None | Unset
    if isinstance(self.mapping_version, Unset):
      mapping_version = UNSET
    else:
      mapping_version = self.mapping_version

    mapping_status: None | str | Unset
    if isinstance(self.mapping_status, Unset):
      mapping_status = UNSET
    else:
      mapping_status = self.mapping_status

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "report_id": report_id,
      }
    )
    if period_end is not UNSET:
      field_dict["period_end"] = period_end
    if mapping_id is not UNSET:
      field_dict["mapping_id"] = mapping_id
    if mapping_version is not UNSET:
      field_dict["mapping_version"] = mapping_version
    if mapping_status is not UNSET:
      field_dict["mapping_status"] = mapping_status

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    report_id = d.pop("report_id")

    def _parse_period_end(data: object) -> datetime.date | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, str):
          raise TypeError()
        period_end_type_0 = datetime.date.fromisoformat(data)

        return period_end_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(datetime.date | None | Unset, data)

    period_end = _parse_period_end(d.pop("period_end", UNSET))

    def _parse_mapping_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    mapping_id = _parse_mapping_id(d.pop("mapping_id", UNSET))

    def _parse_mapping_version(data: object) -> int | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(int | None | Unset, data)

    mapping_version = _parse_mapping_version(d.pop("mapping_version", UNSET))

    def _parse_mapping_status(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    mapping_status = _parse_mapping_status(d.pop("mapping_status", UNSET))

    replaced_standardized_report = cls(
      report_id=report_id,
      period_end=period_end,
      mapping_id=mapping_id,
      mapping_version=mapping_version,
      mapping_status=mapping_status,
    )

    replaced_standardized_report.additional_properties = d
    return replaced_standardized_report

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
