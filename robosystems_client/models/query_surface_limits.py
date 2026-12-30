from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.surface_limits import SurfaceLimits


T = TypeVar("T", bound="QuerySurfaceLimits")


@_attrs_define
class QuerySurfaceLimits:
  """Limits for each way of querying the graph; their budgets are separate.

  Attributes:
      cypher (SurfaceLimits): What one way of querying the graph allows.
      mcp (SurfaceLimits): What one way of querying the graph allows.
      sql (None | SurfaceLimits | Unset): SQL queries over the staging tables (user graphs only)
  """

  cypher: SurfaceLimits
  mcp: SurfaceLimits
  sql: None | SurfaceLimits | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    from ..models.surface_limits import SurfaceLimits

    cypher = self.cypher.to_dict()

    mcp = self.mcp.to_dict()

    sql: dict[str, Any] | None | Unset
    if isinstance(self.sql, Unset):
      sql = UNSET
    elif isinstance(self.sql, SurfaceLimits):
      sql = self.sql.to_dict()
    else:
      sql = self.sql

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "cypher": cypher,
        "mcp": mcp,
      }
    )
    if sql is not UNSET:
      field_dict["sql"] = sql

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.surface_limits import SurfaceLimits

    d = dict(src_dict)
    cypher = SurfaceLimits.from_dict(d.pop("cypher"))

    mcp = SurfaceLimits.from_dict(d.pop("mcp"))

    def _parse_sql(data: object) -> None | SurfaceLimits | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        sql_type_0 = SurfaceLimits.from_dict(data)

        return sql_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(None | SurfaceLimits | Unset, data)

    sql = _parse_sql(d.pop("sql", UNSET))

    query_surface_limits = cls(
      cypher=cypher,
      mcp=mcp,
      sql=sql,
    )

    query_surface_limits.additional_properties = d
    return query_surface_limits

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
