from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
  from ..models.subgraph_node_property import SubgraphNodeProperty


T = TypeVar("T", bound="CreateSubgraphNodeTableOp")


@_attrs_define
class CreateSubgraphNodeTableOp:
  """Body for create-subgraph-node-table.

  Attributes:
      table_name (str): The node table
      properties (list[SubgraphNodeProperty]): Its properties, one marked is_primary_key
  """

  table_name: str
  properties: list[SubgraphNodeProperty]
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    table_name = self.table_name

    properties = []
    for properties_item_data in self.properties:
      properties_item = properties_item_data.to_dict()
      properties.append(properties_item)

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "table_name": table_name,
        "properties": properties,
      }
    )

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.subgraph_node_property import SubgraphNodeProperty

    d = dict(src_dict)
    table_name = d.pop("table_name")

    properties = []
    _properties = d.pop("properties")
    for properties_item_data in _properties:
      properties_item = SubgraphNodeProperty.from_dict(properties_item_data)

      properties.append(properties_item)

    create_subgraph_node_table_op = cls(
      table_name=table_name,
      properties=properties,
    )

    create_subgraph_node_table_op.additional_properties = d
    return create_subgraph_node_table_op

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
