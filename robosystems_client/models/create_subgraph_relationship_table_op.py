from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.subgraph_relationship_property import SubgraphRelationshipProperty


T = TypeVar("T", bound="CreateSubgraphRelationshipTableOp")


@_attrs_define
class CreateSubgraphRelationshipTableOp:
  """Body for create-subgraph-relationship-table.

  Attributes:
      table_name (str): The relationship table
      from_node (str): Source node table
      to_node (str): Target node table
      properties (list[SubgraphRelationshipProperty] | Unset): Optional properties
  """

  table_name: str
  from_node: str
  to_node: str
  properties: list[SubgraphRelationshipProperty] | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    table_name = self.table_name

    from_node = self.from_node

    to_node = self.to_node

    properties: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.properties, Unset):
      properties = []
      for properties_item_data in self.properties:
        properties_item = properties_item_data.to_dict()
        properties.append(properties_item)

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "table_name": table_name,
        "from_node": from_node,
        "to_node": to_node,
      }
    )
    if properties is not UNSET:
      field_dict["properties"] = properties

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.subgraph_relationship_property import SubgraphRelationshipProperty

    d = dict(src_dict)
    table_name = d.pop("table_name")

    from_node = d.pop("from_node")

    to_node = d.pop("to_node")

    _properties = d.pop("properties", UNSET)
    properties: list[SubgraphRelationshipProperty] | Unset = UNSET
    if _properties is not UNSET:
      properties = []
      for properties_item_data in _properties:
        properties_item = SubgraphRelationshipProperty.from_dict(properties_item_data)

        properties.append(properties_item)

    create_subgraph_relationship_table_op = cls(
      table_name=table_name,
      from_node=from_node,
      to_node=to_node,
      properties=properties,
    )

    create_subgraph_relationship_table_op.additional_properties = d
    return create_subgraph_relationship_table_op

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
