from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="CreateReportUploadResponse")


@_attrs_define
class CreateReportUploadResponse:
  """
  Attributes:
      upload_id (str): Pass it to `ingest-report` as `upload_id`.
      upload_url (str): PUT the file's bytes here, with `content_type` as the type.
      content_type (str): The `Content-Type` the URL is signed for.
      expires_in (int): Seconds the URL stays valid.
      upload_command (str): A shell command that uploads the file. Nothing passes through you.
  """

  upload_id: str
  upload_url: str
  content_type: str
  expires_in: int
  upload_command: str
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    upload_id = self.upload_id

    upload_url = self.upload_url

    content_type = self.content_type

    expires_in = self.expires_in

    upload_command = self.upload_command

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "upload_id": upload_id,
        "upload_url": upload_url,
        "content_type": content_type,
        "expires_in": expires_in,
        "upload_command": upload_command,
      }
    )

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    upload_id = d.pop("upload_id")

    upload_url = d.pop("upload_url")

    content_type = d.pop("content_type")

    expires_in = d.pop("expires_in")

    upload_command = d.pop("upload_command")

    create_report_upload_response = cls(
      upload_id=upload_id,
      upload_url=upload_url,
      content_type=content_type,
      expires_in=expires_in,
      upload_command=upload_command,
    )

    create_report_upload_response.additional_properties = d
    return create_report_upload_response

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
