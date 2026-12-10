from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.mapping_rule_absent_type_0 import MappingRuleAbsentType0
from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.mapping_remainder import MappingRemainder
  from ..models.mapping_term import MappingTerm


T = TypeVar("T", bound="MappingRule")


@_attrs_define
class MappingRule:
  """How one framework line is filled for one company.

  Attributes:
      target (str): The framework line's qname.
      terms (list[MappingTerm] | Unset): The as-reported lines summed into it. Their sum is one fact.
      absent (MappingRuleAbsentType0 | None | Unset): For a line with no terms: `none` when the company has none (it
          counts as zero), `elsewhere` when the company states it somewhere not read yet (everything that depends on it is
          not available).
      remainder (MappingRemainder | None | Unset): Fill the line as a remainder of a reported total.
      note (None | str | Unset): Why, where the rule is a judgement.
  """

  target: str
  terms: list[MappingTerm] | Unset = UNSET
  absent: MappingRuleAbsentType0 | None | Unset = UNSET
  remainder: MappingRemainder | None | Unset = UNSET
  note: None | str | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    from ..models.mapping_remainder import MappingRemainder

    target = self.target

    terms: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.terms, Unset):
      terms = []
      for terms_item_data in self.terms:
        terms_item = terms_item_data.to_dict()
        terms.append(terms_item)

    absent: None | str | Unset
    if isinstance(self.absent, Unset):
      absent = UNSET
    elif isinstance(self.absent, MappingRuleAbsentType0):
      absent = self.absent.value
    else:
      absent = self.absent

    remainder: dict[str, Any] | None | Unset
    if isinstance(self.remainder, Unset):
      remainder = UNSET
    elif isinstance(self.remainder, MappingRemainder):
      remainder = self.remainder.to_dict()
    else:
      remainder = self.remainder

    note: None | str | Unset
    if isinstance(self.note, Unset):
      note = UNSET
    else:
      note = self.note

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "target": target,
      }
    )
    if terms is not UNSET:
      field_dict["terms"] = terms
    if absent is not UNSET:
      field_dict["absent"] = absent
    if remainder is not UNSET:
      field_dict["remainder"] = remainder
    if note is not UNSET:
      field_dict["note"] = note

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.mapping_remainder import MappingRemainder
    from ..models.mapping_term import MappingTerm

    d = dict(src_dict)
    target = d.pop("target")

    _terms = d.pop("terms", UNSET)
    terms: list[MappingTerm] | Unset = UNSET
    if _terms is not UNSET:
      terms = []
      for terms_item_data in _terms:
        terms_item = MappingTerm.from_dict(terms_item_data)

        terms.append(terms_item)

    def _parse_absent(data: object) -> MappingRuleAbsentType0 | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, str):
          raise TypeError()
        absent_type_0 = MappingRuleAbsentType0(data)

        return absent_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(MappingRuleAbsentType0 | None | Unset, data)

    absent = _parse_absent(d.pop("absent", UNSET))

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

    def _parse_note(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    note = _parse_note(d.pop("note", UNSET))

    mapping_rule = cls(
      target=target,
      terms=terms,
      absent=absent,
      remainder=remainder,
      note=note,
    )

    mapping_rule.additional_properties = d
    return mapping_rule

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
