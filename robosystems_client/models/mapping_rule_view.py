from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.framework_term import FrameworkTerm
  from ..models.mapping_remainder import MappingRemainder
  from ..models.mapping_rule_view_values import MappingRuleViewValues
  from ..models.mapping_term_values import MappingTermValues


T = TypeVar("T", bound="MappingRuleView")


@_attrs_define
class MappingRuleView:
  """One framework line or total in a mapping read for review.

  Attributes:
      target (str): The framework element's qname.
      kind (str): `line` or `total`.
      name (None | str | Unset): Its label.
      values (MappingRuleViewValues | Unset): Its value by period end.
      terms (list[MappingTermValues] | Unset): The reported lines summed into it.
      absent (None | str | Unset): For a line with no terms: `none` or `elsewhere` (see `MappingRule`).
      note (None | str | Unset): Why, where the rule is a judgement.
      remainder (MappingRemainder | None | Unset): Set when the line is a remainder of a reported total.
      computed_from (list[FrameworkTerm] | None | Unset): For a total: the terms the framework sums.
  """

  target: str
  kind: str
  name: None | str | Unset = UNSET
  values: MappingRuleViewValues | Unset = UNSET
  terms: list[MappingTermValues] | Unset = UNSET
  absent: None | str | Unset = UNSET
  note: None | str | Unset = UNSET
  remainder: MappingRemainder | None | Unset = UNSET
  computed_from: list[FrameworkTerm] | None | Unset = UNSET

  def to_dict(self) -> dict[str, Any]:
    from ..models.mapping_remainder import MappingRemainder

    target = self.target

    kind = self.kind

    name: None | str | Unset
    if isinstance(self.name, Unset):
      name = UNSET
    else:
      name = self.name

    values: dict[str, Any] | Unset = UNSET
    if not isinstance(self.values, Unset):
      values = self.values.to_dict()

    terms: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.terms, Unset):
      terms = []
      for terms_item_data in self.terms:
        terms_item = terms_item_data.to_dict()
        terms.append(terms_item)

    absent: None | str | Unset
    if isinstance(self.absent, Unset):
      absent = UNSET
    else:
      absent = self.absent

    note: None | str | Unset
    if isinstance(self.note, Unset):
      note = UNSET
    else:
      note = self.note

    remainder: dict[str, Any] | None | Unset
    if isinstance(self.remainder, Unset):
      remainder = UNSET
    elif isinstance(self.remainder, MappingRemainder):
      remainder = self.remainder.to_dict()
    else:
      remainder = self.remainder

    computed_from: list[dict[str, Any]] | None | Unset
    if isinstance(self.computed_from, Unset):
      computed_from = UNSET
    elif isinstance(self.computed_from, list):
      computed_from = []
      for computed_from_type_0_item_data in self.computed_from:
        computed_from_type_0_item = computed_from_type_0_item_data.to_dict()
        computed_from.append(computed_from_type_0_item)

    else:
      computed_from = self.computed_from

    field_dict: dict[str, Any] = {}

    field_dict.update(
      {
        "target": target,
        "kind": kind,
      }
    )
    if name is not UNSET:
      field_dict["name"] = name
    if values is not UNSET:
      field_dict["values"] = values
    if terms is not UNSET:
      field_dict["terms"] = terms
    if absent is not UNSET:
      field_dict["absent"] = absent
    if note is not UNSET:
      field_dict["note"] = note
    if remainder is not UNSET:
      field_dict["remainder"] = remainder
    if computed_from is not UNSET:
      field_dict["computed_from"] = computed_from

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.framework_term import FrameworkTerm
    from ..models.mapping_remainder import MappingRemainder
    from ..models.mapping_rule_view_values import MappingRuleViewValues
    from ..models.mapping_term_values import MappingTermValues

    d = dict(src_dict)
    target = d.pop("target")

    kind = d.pop("kind")

    def _parse_name(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    name = _parse_name(d.pop("name", UNSET))

    _values = d.pop("values", UNSET)
    values: MappingRuleViewValues | Unset
    if isinstance(_values, Unset):
      values = UNSET
    else:
      values = MappingRuleViewValues.from_dict(_values)

    _terms = d.pop("terms", UNSET)
    terms: list[MappingTermValues] | Unset = UNSET
    if _terms is not UNSET:
      terms = []
      for terms_item_data in _terms:
        terms_item = MappingTermValues.from_dict(terms_item_data)

        terms.append(terms_item)

    def _parse_absent(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    absent = _parse_absent(d.pop("absent", UNSET))

    def _parse_note(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    note = _parse_note(d.pop("note", UNSET))

    def _parse_remainder(data: object) -> MappingRemainder | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        remainder_type_0 = MappingRemainder.from_dict(data)

        return remainder_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(MappingRemainder | None | Unset, data)

    remainder = _parse_remainder(d.pop("remainder", UNSET))

    def _parse_computed_from(data: object) -> list[FrameworkTerm] | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, list):
          raise TypeError()
        computed_from_type_0 = []
        _computed_from_type_0 = data
        for computed_from_type_0_item_data in _computed_from_type_0:
          computed_from_type_0_item = FrameworkTerm.from_dict(
            computed_from_type_0_item_data
          )

          computed_from_type_0.append(computed_from_type_0_item)

        return computed_from_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(list[FrameworkTerm] | None | Unset, data)

    computed_from = _parse_computed_from(d.pop("computed_from", UNSET))

    mapping_rule_view = cls(
      target=target,
      kind=kind,
      name=name,
      values=values,
      terms=terms,
      absent=absent,
      note=note,
      remainder=remainder,
      computed_from=computed_from,
    )

    return mapping_rule_view
