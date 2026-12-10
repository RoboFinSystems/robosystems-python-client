from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="StandardizationCheck")


@_attrs_define
class StandardizationCheck:
  """One check on a standardized period.

  Attributes:
      check (str): `no double count`, `footing` or `tie-back`.
      ok (bool): Whether it holds, rounding allowed.
      detail (str): What was compared.
      exact (bool | None | Unset): False when it holds only within rounding.
      difference (float | None | Unset): Computed less reported, where two values were compared.
  """

  check: str
  ok: bool
  detail: str
  exact: bool | None | Unset = UNSET
  difference: float | None | Unset = UNSET

  def to_dict(self) -> dict[str, Any]:
    check = self.check

    ok = self.ok

    detail = self.detail

    exact: bool | None | Unset
    if isinstance(self.exact, Unset):
      exact = UNSET
    else:
      exact = self.exact

    difference: float | None | Unset
    if isinstance(self.difference, Unset):
      difference = UNSET
    else:
      difference = self.difference

    field_dict: dict[str, Any] = {}

    field_dict.update(
      {
        "check": check,
        "ok": ok,
        "detail": detail,
      }
    )
    if exact is not UNSET:
      field_dict["exact"] = exact
    if difference is not UNSET:
      field_dict["difference"] = difference

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    check = d.pop("check")

    ok = d.pop("ok")

    detail = d.pop("detail")

    def _parse_exact(data: object) -> bool | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(bool | None | Unset, data)

    exact = _parse_exact(d.pop("exact", UNSET))

    def _parse_difference(data: object) -> float | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(float | None | Unset, data)

    difference = _parse_difference(d.pop("difference", UNSET))

    standardization_check = cls(
      check=check,
      ok=ok,
      detail=detail,
      exact=exact,
      difference=difference,
    )

    return standardization_check
