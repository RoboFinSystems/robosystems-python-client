from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="CreateSubgraphImportOp")


@_attrs_define
class CreateSubgraphImportOp:
  """Body for create-subgraph-import (bulk rows into a subgraph's tables).

  Attributes:
      tables (list[str]): The tables to import into, each already in the subgraph. One Parquet file is uploaded per
          table.
  """

  tables: list[str]
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    tables = self.tables

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "tables": tables,
      }
    )

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    tables = cast(list[str], d.pop("tables"))

    create_subgraph_import_op = cls(
      tables=tables,
    )

    create_subgraph_import_op.additional_properties = d
    return create_subgraph_import_op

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
