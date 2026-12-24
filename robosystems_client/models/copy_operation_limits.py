from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="CopyOperationLimits")


@_attrs_define
class CopyOperationLimits:
  """File upload limits.

  Attributes:
      max_file_size_gb (float): Maximum upload file size in GB
      supported_formats (list[str]): Supported file formats
      max_columns_per_file (int | None | Unset): Most columns a table file may have, counting each field of a nested
          column
      max_footer_mb (int | None | Unset): Largest footer a table file may have, in MB; a Parquet footer grows with
          columns times row groups
  """

  max_file_size_gb: float
  supported_formats: list[str]
  max_columns_per_file: int | None | Unset = UNSET
  max_footer_mb: int | None | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    max_file_size_gb = self.max_file_size_gb

    supported_formats = self.supported_formats

    max_columns_per_file: int | None | Unset
    if isinstance(self.max_columns_per_file, Unset):
      max_columns_per_file = UNSET
    else:
      max_columns_per_file = self.max_columns_per_file

    max_footer_mb: int | None | Unset
    if isinstance(self.max_footer_mb, Unset):
      max_footer_mb = UNSET
    else:
      max_footer_mb = self.max_footer_mb

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "max_file_size_gb": max_file_size_gb,
        "supported_formats": supported_formats,
      }
    )
    if max_columns_per_file is not UNSET:
      field_dict["max_columns_per_file"] = max_columns_per_file
    if max_footer_mb is not UNSET:
      field_dict["max_footer_mb"] = max_footer_mb

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    max_file_size_gb = d.pop("max_file_size_gb")

    supported_formats = cast(list[str], d.pop("supported_formats"))

    def _parse_max_columns_per_file(data: object) -> int | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(int | None | Unset, data)

    max_columns_per_file = _parse_max_columns_per_file(
      d.pop("max_columns_per_file", UNSET)
    )

    def _parse_max_footer_mb(data: object) -> int | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(int | None | Unset, data)

    max_footer_mb = _parse_max_footer_mb(d.pop("max_footer_mb", UNSET))

    copy_operation_limits = cls(
      max_file_size_gb=max_file_size_gb,
      supported_formats=supported_formats,
      max_columns_per_file=max_columns_per_file,
      max_footer_mb=max_footer_mb,
    )

    copy_operation_limits.additional_properties = d
    return copy_operation_limits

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
