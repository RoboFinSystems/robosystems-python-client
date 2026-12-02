from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.alter_subgraph_table_op_action import AlterSubgraphTableOpAction
from ..models.alter_subgraph_table_op_property_type_type_0 import (
  AlterSubgraphTableOpPropertyTypeType0,
)
from ..types import UNSET, Unset

T = TypeVar("T", bound="AlterSubgraphTableOp")


@_attrs_define
class AlterSubgraphTableOp:
  """Body for alter-subgraph-table: one property added, dropped or renamed.

  Attributes:
      table_name (str): The table to change
      action (AlterSubgraphTableOpAction):
      property_name (str): The property to add, drop or rename
      property_type (AlterSubgraphTableOpPropertyTypeType0 | None | Unset): Type of the property to add (add_property
          only)
      new_property_name (None | str | Unset): The new name (rename_property only)
  """

  table_name: str
  action: AlterSubgraphTableOpAction
  property_name: str
  property_type: AlterSubgraphTableOpPropertyTypeType0 | None | Unset = UNSET
  new_property_name: None | str | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    table_name = self.table_name

    action = self.action.value

    property_name = self.property_name

    property_type: None | str | Unset
    if isinstance(self.property_type, Unset):
      property_type = UNSET
    elif isinstance(self.property_type, AlterSubgraphTableOpPropertyTypeType0):
      property_type = self.property_type.value
    else:
      property_type = self.property_type

    new_property_name: None | str | Unset
    if isinstance(self.new_property_name, Unset):
      new_property_name = UNSET
    else:
      new_property_name = self.new_property_name

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "table_name": table_name,
        "action": action,
        "property_name": property_name,
      }
    )
    if property_type is not UNSET:
      field_dict["property_type"] = property_type
    if new_property_name is not UNSET:
      field_dict["new_property_name"] = new_property_name

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    table_name = d.pop("table_name")

    action = AlterSubgraphTableOpAction(d.pop("action"))

    property_name = d.pop("property_name")

    def _parse_property_type(
      data: object,
    ) -> AlterSubgraphTableOpPropertyTypeType0 | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, str):
          raise TypeError()
        property_type_type_0 = AlterSubgraphTableOpPropertyTypeType0(data)

        return property_type_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(AlterSubgraphTableOpPropertyTypeType0 | None | Unset, data)

    property_type = _parse_property_type(d.pop("property_type", UNSET))

    def _parse_new_property_name(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    new_property_name = _parse_new_property_name(d.pop("new_property_name", UNSET))

    alter_subgraph_table_op = cls(
      table_name=table_name,
      action=action,
      property_name=property_name,
      property_type=property_type,
      new_property_name=new_property_name,
    )

    alter_subgraph_table_op.additional_properties = d
    return alter_subgraph_table_op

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
