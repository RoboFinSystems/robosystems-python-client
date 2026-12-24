from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="ReportMappingRef")


@_attrs_define
class ReportMappingRef:
  """One version of a company's mapping, named with its review.

  Attributes:
      mapping_id (str): The id that version had.
      version (int): Its version.
      status (str): `draft` or `reviewed`.
      reviewed_by (None | str | Unset): Who reviewed it.
      reviewed_at (None | str | Unset): When it was reviewed.
      standardized_report_ids (list[str] | Unset): The standardized reports made through that version. Each still
          records it, though once replaced its id names no mapping.
  """

  mapping_id: str
  version: int
  status: str
  reviewed_by: None | str | Unset = UNSET
  reviewed_at: None | str | Unset = UNSET
  standardized_report_ids: list[str] | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    mapping_id = self.mapping_id

    version = self.version

    status = self.status

    reviewed_by: None | str | Unset
    if isinstance(self.reviewed_by, Unset):
      reviewed_by = UNSET
    else:
      reviewed_by = self.reviewed_by

    reviewed_at: None | str | Unset
    if isinstance(self.reviewed_at, Unset):
      reviewed_at = UNSET
    else:
      reviewed_at = self.reviewed_at

    standardized_report_ids: list[str] | Unset = UNSET
    if not isinstance(self.standardized_report_ids, Unset):
      standardized_report_ids = self.standardized_report_ids

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "mapping_id": mapping_id,
        "version": version,
        "status": status,
      }
    )
    if reviewed_by is not UNSET:
      field_dict["reviewed_by"] = reviewed_by
    if reviewed_at is not UNSET:
      field_dict["reviewed_at"] = reviewed_at
    if standardized_report_ids is not UNSET:
      field_dict["standardized_report_ids"] = standardized_report_ids

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    mapping_id = d.pop("mapping_id")

    version = d.pop("version")

    status = d.pop("status")

    def _parse_reviewed_by(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    reviewed_by = _parse_reviewed_by(d.pop("reviewed_by", UNSET))

    def _parse_reviewed_at(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    reviewed_at = _parse_reviewed_at(d.pop("reviewed_at", UNSET))

    standardized_report_ids = cast(list[str], d.pop("standardized_report_ids", UNSET))

    report_mapping_ref = cls(
      mapping_id=mapping_id,
      version=version,
      status=status,
      reviewed_by=reviewed_by,
      reviewed_at=reviewed_at,
      standardized_report_ids=standardized_report_ids,
    )

    report_mapping_ref.additional_properties = d
    return report_mapping_ref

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
