from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.disposition_entry import DispositionEntry
  from ..models.failing_check_differences import FailingCheckDifferences


T = TypeVar("T", bound="FailingCheck")


@_attrs_define
class FailingCheck:
  """A total of a received report that does not foot.

  Attributes:
      total (None | str | Unset): The total, by qname.
      calc_group (str | Unset): The calculation group, where the total is stated two ways. Default: ''.
      section (None | str | Unset): The section it is in.
      message (None | str | Unset): The check's own message.
      tolerance (float | None | Unset): The rounding the check allowed.
      differences (FailingCheckDifferences | Unset): Reported less computed, by period end.
      disposition (DispositionEntry | None | Unset): The disposition standing on it, if any.
      holds (bool | None | Unset): Whether the disposition was judged on the difference shown now.
  """

  total: None | str | Unset = UNSET
  calc_group: str | Unset = ""
  section: None | str | Unset = UNSET
  message: None | str | Unset = UNSET
  tolerance: float | None | Unset = UNSET
  differences: FailingCheckDifferences | Unset = UNSET
  disposition: DispositionEntry | None | Unset = UNSET
  holds: bool | None | Unset = UNSET

  def to_dict(self) -> dict[str, Any]:
    from ..models.disposition_entry import DispositionEntry

    total: None | str | Unset
    if isinstance(self.total, Unset):
      total = UNSET
    else:
      total = self.total

    calc_group = self.calc_group

    section: None | str | Unset
    if isinstance(self.section, Unset):
      section = UNSET
    else:
      section = self.section

    message: None | str | Unset
    if isinstance(self.message, Unset):
      message = UNSET
    else:
      message = self.message

    tolerance: float | None | Unset
    if isinstance(self.tolerance, Unset):
      tolerance = UNSET
    else:
      tolerance = self.tolerance

    differences: dict[str, Any] | Unset = UNSET
    if not isinstance(self.differences, Unset):
      differences = self.differences.to_dict()

    disposition: dict[str, Any] | None | Unset
    if isinstance(self.disposition, Unset):
      disposition = UNSET
    elif isinstance(self.disposition, DispositionEntry):
      disposition = self.disposition.to_dict()
    else:
      disposition = self.disposition

    holds: bool | None | Unset
    if isinstance(self.holds, Unset):
      holds = UNSET
    else:
      holds = self.holds

    field_dict: dict[str, Any] = {}

    field_dict.update({})
    if total is not UNSET:
      field_dict["total"] = total
    if calc_group is not UNSET:
      field_dict["calc_group"] = calc_group
    if section is not UNSET:
      field_dict["section"] = section
    if message is not UNSET:
      field_dict["message"] = message
    if tolerance is not UNSET:
      field_dict["tolerance"] = tolerance
    if differences is not UNSET:
      field_dict["differences"] = differences
    if disposition is not UNSET:
      field_dict["disposition"] = disposition
    if holds is not UNSET:
      field_dict["holds"] = holds

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.disposition_entry import DispositionEntry
    from ..models.failing_check_differences import FailingCheckDifferences

    d = dict(src_dict)

    def _parse_total(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    total = _parse_total(d.pop("total", UNSET))

    calc_group = d.pop("calc_group", UNSET)

    def _parse_section(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    section = _parse_section(d.pop("section", UNSET))

    def _parse_message(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    message = _parse_message(d.pop("message", UNSET))

    def _parse_tolerance(data: object) -> float | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(float | None | Unset, data)

    tolerance = _parse_tolerance(d.pop("tolerance", UNSET))

    _differences = d.pop("differences", UNSET)
    differences: FailingCheckDifferences | Unset
    if isinstance(_differences, Unset):
      differences = UNSET
    else:
      differences = FailingCheckDifferences.from_dict(_differences)

    def _parse_disposition(data: object) -> DispositionEntry | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        disposition_type_0 = DispositionEntry.from_dict(data)

        return disposition_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(DispositionEntry | None | Unset, data)

    disposition = _parse_disposition(d.pop("disposition", UNSET))

    def _parse_holds(data: object) -> bool | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(bool | None | Unset, data)

    holds = _parse_holds(d.pop("holds", UNSET))

    failing_check = cls(
      total=total,
      calc_group=calc_group,
      section=section,
      message=message,
      tolerance=tolerance,
      differences=differences,
      disposition=disposition,
      holds=holds,
    )

    return failing_check
