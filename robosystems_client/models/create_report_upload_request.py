from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="CreateReportUploadRequest")


@_attrs_define
class CreateReportUploadRequest:
  """CQRS body for `POST /operations/create-report-upload`.

  Attributes:
      file_name (str): The report file's name, which says what it is: a holon (`.holon.jsonld`) or a Tavi model
          (`.tavi.json`), gzipped (`.gz`) or not.
      file_size_bytes (int | None | Unset): The file's size. When given, an upload of another size is refused.
      local_path (None | str | Unset): Where the file is on the caller's disk. Used only to write `upload_command`;
          nothing is read from it.
  """

  file_name: str
  file_size_bytes: int | None | Unset = UNSET
  local_path: None | str | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    file_name = self.file_name

    file_size_bytes: int | None | Unset
    if isinstance(self.file_size_bytes, Unset):
      file_size_bytes = UNSET
    else:
      file_size_bytes = self.file_size_bytes

    local_path: None | str | Unset
    if isinstance(self.local_path, Unset):
      local_path = UNSET
    else:
      local_path = self.local_path

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "file_name": file_name,
      }
    )
    if file_size_bytes is not UNSET:
      field_dict["file_size_bytes"] = file_size_bytes
    if local_path is not UNSET:
      field_dict["local_path"] = local_path

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    file_name = d.pop("file_name")

    def _parse_file_size_bytes(data: object) -> int | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(int | None | Unset, data)

    file_size_bytes = _parse_file_size_bytes(d.pop("file_size_bytes", UNSET))

    def _parse_local_path(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    local_path = _parse_local_path(d.pop("local_path", UNSET))

    create_report_upload_request = cls(
      file_name=file_name,
      file_size_bytes=file_size_bytes,
      local_path=local_path,
    )

    create_report_upload_request.additional_properties = d
    return create_report_upload_request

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
