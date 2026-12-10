from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="MappingRemainder")


@_attrs_define
class MappingRemainder:
  """A line taken as what a reported total leaves once the other lines under
  the same framework total are taken out. A plug, and marked as one.

      Attributes:
          reported (str): The total the company reported, by qname.
          of (str): The framework total it is the remainder of.
  """

  reported: str
  of: str
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    reported = self.reported

    of = self.of

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "reported": reported,
        "of": of,
      }
    )

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    reported = d.pop("reported")

    of = d.pop("of")

    mapping_remainder = cls(
      reported=reported,
      of=of,
    )

    mapping_remainder.additional_properties = d
    return mapping_remainder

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
