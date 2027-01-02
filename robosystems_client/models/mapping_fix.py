from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.mapping_fix_move import MappingFixMove
from ..models.mapping_fix_statement import MappingFixStatement
from ..types import UNSET, Unset

T = TypeVar("T", bound="MappingFix")


@_attrs_define
class MappingFix:
  """How one line of a report is read, in place of what code makes of it, for
  a framework that is a reporting style. It never changes a value.

      Attributes:
          statement (MappingFixStatement): The statement the line is on.
          line (str): The line, as the report names it.
          move (MappingFixMove): `is`: the line is read as the row named in `row`. `is not`: it is not what its name says,
              and is placed as a line with no name the style knows. `no value`: it carries nothing. `answered`: an answer for
              a line code left on the line for what a total's named lines do not take; it moves the line to `row` only where
              no total the report states changes by it, and is ignored otherwise.
          row (None | str | Unset): For `is` and `answered`: the framework's line or total.
  """

  statement: MappingFixStatement
  line: str
  move: MappingFixMove
  row: None | str | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    statement = self.statement.value

    line = self.line

    move = self.move.value

    row: None | str | Unset
    if isinstance(self.row, Unset):
      row = UNSET
    else:
      row = self.row

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "statement": statement,
        "line": line,
        "move": move,
      }
    )
    if row is not UNSET:
      field_dict["row"] = row

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    statement = MappingFixStatement(d.pop("statement"))

    line = d.pop("line")

    move = MappingFixMove(d.pop("move"))

    def _parse_row(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    row = _parse_row(d.pop("row", UNSET))

    mapping_fix = cls(
      statement=statement,
      line=line,
      move=move,
      row=row,
    )

    mapping_fix.additional_properties = d
    return mapping_fix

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
