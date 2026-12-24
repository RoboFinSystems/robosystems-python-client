from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="FactRecord")


@_attrs_define
class FactRecord:
  """
  Attributes:
      element_id (str): Element qname (e.g., 'us-gaap:Assets'). A value added from several standardized rows names
          them all, joined by ' + '.
      element_name (None | str | Unset): Element local name
      period_start (None | str | Unset): Period start date (YYYY-MM-DD); null for instant facts. A duration fact is
          identified by (start, end) — two facts for the same element can share an end date and differ only here (e.g. a
          quarterly and a year-to-date figure from the same 10-Q).
      period_end (None | str | Unset): Period end date (YYYY-MM-DD)
      duration_type (None | str | Unset): Period duration classification (e.g. 'quarterly', 'nine_months', 'annual');
          null for instant facts. Use with period_start to tell overlapping windows apart.
      value (float | None | Unset): Numeric fact value
      unit (None | str | Unset): Unit of measure (e.g., 'USD')
      entity_ticker (None | str | Unset): Entity ticker; present only when an entity filter was applied
      entity_name (None | str | Unset): Entity name; present only when an entity filter was applied
      presentation (None | str | Unset): 'as_closed' when the value is the one the period's close stamped, kept as the
          month closed; null otherwise. A live read of the books (live-financial-statement) can differ from it once a
          mapping is reclassified after the close.
      stamped_at (None | str | Unset): When the close stamped the value (ISO 8601); set with 'as_closed'.
      concept (None | str | Unset): The concept this value answers, as `canonical_concepts` asked for it or as the
          name given there was matched; null for a value asked for by element.
      source (None | str | Unset): Shared repositories only. 'standardized' for a value on a standardized (`rs-gaap`)
          row, 'filed' for the figure as the company tagged it.
      rows_added (list[str] | None | Unset): The standardized rows summed into this value, when it is more than one.
      filed_as (list[str] | None | Unset): The company's own tags behind a standardized value. Null when they could
          not be traced in full, as for a total built from other totals.
      basis (None | str | Unset): How a standardized value was reached (e.g. 'stated', 'placed', 'derived').
      check_status (None | str | Unset): Whether a standardized total agrees with the rows under it (e.g. 'holds');
          null when there was nothing to check.
  """

  element_id: str
  element_name: None | str | Unset = UNSET
  period_start: None | str | Unset = UNSET
  period_end: None | str | Unset = UNSET
  duration_type: None | str | Unset = UNSET
  value: float | None | Unset = UNSET
  unit: None | str | Unset = UNSET
  entity_ticker: None | str | Unset = UNSET
  entity_name: None | str | Unset = UNSET
  presentation: None | str | Unset = UNSET
  stamped_at: None | str | Unset = UNSET
  concept: None | str | Unset = UNSET
  source: None | str | Unset = UNSET
  rows_added: list[str] | None | Unset = UNSET
  filed_as: list[str] | None | Unset = UNSET
  basis: None | str | Unset = UNSET
  check_status: None | str | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    element_id = self.element_id

    element_name: None | str | Unset
    if isinstance(self.element_name, Unset):
      element_name = UNSET
    else:
      element_name = self.element_name

    period_start: None | str | Unset
    if isinstance(self.period_start, Unset):
      period_start = UNSET
    else:
      period_start = self.period_start

    period_end: None | str | Unset
    if isinstance(self.period_end, Unset):
      period_end = UNSET
    else:
      period_end = self.period_end

    duration_type: None | str | Unset
    if isinstance(self.duration_type, Unset):
      duration_type = UNSET
    else:
      duration_type = self.duration_type

    value: float | None | Unset
    if isinstance(self.value, Unset):
      value = UNSET
    else:
      value = self.value

    unit: None | str | Unset
    if isinstance(self.unit, Unset):
      unit = UNSET
    else:
      unit = self.unit

    entity_ticker: None | str | Unset
    if isinstance(self.entity_ticker, Unset):
      entity_ticker = UNSET
    else:
      entity_ticker = self.entity_ticker

    entity_name: None | str | Unset
    if isinstance(self.entity_name, Unset):
      entity_name = UNSET
    else:
      entity_name = self.entity_name

    presentation: None | str | Unset
    if isinstance(self.presentation, Unset):
      presentation = UNSET
    else:
      presentation = self.presentation

    stamped_at: None | str | Unset
    if isinstance(self.stamped_at, Unset):
      stamped_at = UNSET
    else:
      stamped_at = self.stamped_at

    concept: None | str | Unset
    if isinstance(self.concept, Unset):
      concept = UNSET
    else:
      concept = self.concept

    source: None | str | Unset
    if isinstance(self.source, Unset):
      source = UNSET
    else:
      source = self.source

    rows_added: list[str] | None | Unset
    if isinstance(self.rows_added, Unset):
      rows_added = UNSET
    elif isinstance(self.rows_added, list):
      rows_added = self.rows_added

    else:
      rows_added = self.rows_added

    filed_as: list[str] | None | Unset
    if isinstance(self.filed_as, Unset):
      filed_as = UNSET
    elif isinstance(self.filed_as, list):
      filed_as = self.filed_as

    else:
      filed_as = self.filed_as

    basis: None | str | Unset
    if isinstance(self.basis, Unset):
      basis = UNSET
    else:
      basis = self.basis

    check_status: None | str | Unset
    if isinstance(self.check_status, Unset):
      check_status = UNSET
    else:
      check_status = self.check_status

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "element_id": element_id,
      }
    )
    if element_name is not UNSET:
      field_dict["element_name"] = element_name
    if period_start is not UNSET:
      field_dict["period_start"] = period_start
    if period_end is not UNSET:
      field_dict["period_end"] = period_end
    if duration_type is not UNSET:
      field_dict["duration_type"] = duration_type
    if value is not UNSET:
      field_dict["value"] = value
    if unit is not UNSET:
      field_dict["unit"] = unit
    if entity_ticker is not UNSET:
      field_dict["entity_ticker"] = entity_ticker
    if entity_name is not UNSET:
      field_dict["entity_name"] = entity_name
    if presentation is not UNSET:
      field_dict["presentation"] = presentation
    if stamped_at is not UNSET:
      field_dict["stamped_at"] = stamped_at
    if concept is not UNSET:
      field_dict["concept"] = concept
    if source is not UNSET:
      field_dict["source"] = source
    if rows_added is not UNSET:
      field_dict["rows_added"] = rows_added
    if filed_as is not UNSET:
      field_dict["filed_as"] = filed_as
    if basis is not UNSET:
      field_dict["basis"] = basis
    if check_status is not UNSET:
      field_dict["check_status"] = check_status

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    element_id = d.pop("element_id")

    def _parse_element_name(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    element_name = _parse_element_name(d.pop("element_name", UNSET))

    def _parse_period_start(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    period_start = _parse_period_start(d.pop("period_start", UNSET))

    def _parse_period_end(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    period_end = _parse_period_end(d.pop("period_end", UNSET))

    def _parse_duration_type(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    duration_type = _parse_duration_type(d.pop("duration_type", UNSET))

    def _parse_value(data: object) -> float | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(float | None | Unset, data)

    value = _parse_value(d.pop("value", UNSET))

    def _parse_unit(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    unit = _parse_unit(d.pop("unit", UNSET))

    def _parse_entity_ticker(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    entity_ticker = _parse_entity_ticker(d.pop("entity_ticker", UNSET))

    def _parse_entity_name(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    entity_name = _parse_entity_name(d.pop("entity_name", UNSET))

    def _parse_presentation(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    presentation = _parse_presentation(d.pop("presentation", UNSET))

    def _parse_stamped_at(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    stamped_at = _parse_stamped_at(d.pop("stamped_at", UNSET))

    def _parse_concept(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    concept = _parse_concept(d.pop("concept", UNSET))

    def _parse_source(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    source = _parse_source(d.pop("source", UNSET))

    def _parse_rows_added(data: object) -> list[str] | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, list):
          raise TypeError()
        rows_added_type_0 = cast(list[str], data)

        return rows_added_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(list[str] | None | Unset, data)

    rows_added = _parse_rows_added(d.pop("rows_added", UNSET))

    def _parse_filed_as(data: object) -> list[str] | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, list):
          raise TypeError()
        filed_as_type_0 = cast(list[str], data)

        return filed_as_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(list[str] | None | Unset, data)

    filed_as = _parse_filed_as(d.pop("filed_as", UNSET))

    def _parse_basis(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    basis = _parse_basis(d.pop("basis", UNSET))

    def _parse_check_status(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    check_status = _parse_check_status(d.pop("check_status", UNSET))

    fact_record = cls(
      element_id=element_id,
      element_name=element_name,
      period_start=period_start,
      period_end=period_end,
      duration_type=duration_type,
      value=value,
      unit=unit,
      entity_ticker=entity_ticker,
      entity_name=entity_name,
      presentation=presentation,
      stamped_at=stamped_at,
      concept=concept,
      source=source,
      rows_added=rows_added,
      filed_as=filed_as,
      basis=basis,
      check_status=check_status,
    )

    fact_record.additional_properties = d
    return fact_record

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
