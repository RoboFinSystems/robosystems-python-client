from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="MappingTerm")


@_attrs_define
class MappingTerm:
  """One as-reported line and the sign it enters at.

  Attributes:
      element (str): The as-reported element's qname.
      weight (float | Unset): 1 adds, -1 subtracts. Never 0. It applies to the value as the report states it.
          `information-block` shows a `negated` row with its sign reversed, so take a line's direction from the block's
          calculation weights, not from the sign a negated row is shown with. Default: 1.0.
  """

  element: str
  weight: float | Unset = 1.0
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    element = self.element

    weight = self.weight

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "element": element,
      }
    )
    if weight is not UNSET:
      field_dict["weight"] = weight

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    element = d.pop("element")

    weight = d.pop("weight", UNSET)

    mapping_term = cls(
      element=element,
      weight=weight,
    )

    mapping_term.additional_properties = d
    return mapping_term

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
