from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
  from ..models.mapping_term import MappingTerm


T = TypeVar("T", bound="MappingTie")


@_attrs_define
class MappingTie:
  """A total the framework computes that the company also reported: the two
  must agree.

      Attributes:
          target (str): The framework element's qname.
          reported (list[MappingTerm]): What the company reported for it.
  """

  target: str
  reported: list[MappingTerm]
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    target = self.target

    reported = []
    for reported_item_data in self.reported:
      reported_item = reported_item_data.to_dict()
      reported.append(reported_item)

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "target": target,
        "reported": reported,
      }
    )

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.mapping_term import MappingTerm

    d = dict(src_dict)
    target = d.pop("target")

    reported = []
    _reported = d.pop("reported")
    for reported_item_data in _reported:
      reported_item = MappingTerm.from_dict(reported_item_data)

      reported.append(reported_item)

    mapping_tie = cls(
      target=target,
      reported=reported,
    )

    mapping_tie.additional_properties = d
    return mapping_tie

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
