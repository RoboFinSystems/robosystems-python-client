from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.subgraph_node_property_type import SubgraphNodePropertyType
from ..types import UNSET, Unset

T = TypeVar("T", bound="SubgraphNodeProperty")


@_attrs_define
class SubgraphNodeProperty:
  """One property of a subgraph node table.

  Attributes:
      name (str): Lowercase letters, numbers and underscores; starts with a letter
      type_ (SubgraphNodePropertyType): The property's type
      is_primary_key (bool | Unset): Mark exactly the property that keys the node Default: False.
  """

  name: str
  type_: SubgraphNodePropertyType
  is_primary_key: bool | Unset = False
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    name = self.name

    type_ = self.type_.value

    is_primary_key = self.is_primary_key

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "name": name,
        "type": type_,
      }
    )
    if is_primary_key is not UNSET:
      field_dict["is_primary_key"] = is_primary_key

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    name = d.pop("name")

    type_ = SubgraphNodePropertyType(d.pop("type"))

    is_primary_key = d.pop("is_primary_key", UNSET)

    subgraph_node_property = cls(
      name=name,
      type_=type_,
      is_primary_key=is_primary_key,
    )

    subgraph_node_property.additional_properties = d
    return subgraph_node_property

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
