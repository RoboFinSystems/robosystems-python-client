from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="ConceptMatch")


@_attrs_define
class ConceptMatch:
  """What a name given in `canonical_concepts` was read as.

  Attributes:
      asked (str): The name as it was given
      concept (str): The concept it was read as
      match (str): 'alias' when the name is one the concept goes by; 'nearest' when it was the closest concept by
          meaning, which is worth checking
      similarity (float | None | Unset): How close the name is to the concept, 0 to 1; set with 'nearest'.
  """

  asked: str
  concept: str
  match: str
  similarity: float | None | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    asked = self.asked

    concept = self.concept

    match = self.match

    similarity: float | None | Unset
    if isinstance(self.similarity, Unset):
      similarity = UNSET
    else:
      similarity = self.similarity

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "asked": asked,
        "concept": concept,
        "match": match,
      }
    )
    if similarity is not UNSET:
      field_dict["similarity"] = similarity

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    asked = d.pop("asked")

    concept = d.pop("concept")

    match = d.pop("match")

    def _parse_similarity(data: object) -> float | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(float | None | Unset, data)

    similarity = _parse_similarity(d.pop("similarity", UNSET))

    concept_match = cls(
      asked=asked,
      concept=concept,
      match=match,
      similarity=similarity,
    )

    concept_match.additional_properties = d
    return concept_match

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
