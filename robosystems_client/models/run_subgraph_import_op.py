from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="RunSubgraphImportOp")


@_attrs_define
class RunSubgraphImportOp:
  """Body for run-subgraph-import (copy the uploaded files into their tables).

  Attributes:
      import_id (str): The import_id create-subgraph-import returned
      tables (list[str]): The tables to copy, as named in create-subgraph-import; while a result says `done` is false,
          the `remaining` it lists.
  """

  import_id: str
  tables: list[str]
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    import_id = self.import_id

    tables = self.tables

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "import_id": import_id,
        "tables": tables,
      }
    )

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    import_id = d.pop("import_id")

    tables = cast(list[str], d.pop("tables"))

    run_subgraph_import_op = cls(
      import_id=import_id,
      tables=tables,
    )

    run_subgraph_import_op.additional_properties = d
    return run_subgraph_import_op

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
