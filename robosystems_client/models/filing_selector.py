from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.filing_selector_period_type import FilingSelectorPeriodType
from ..types import UNSET, Unset

T = TypeVar("T", bound="FilingSelector")


@_attrs_define
class FilingSelector:
  """A listed company's filing, as the platform published it.

  Attributes:
      ticker (str): The filer's ticker symbol, e.g. `KHC`.
      accession (None | str | Unset): One filing by its accession number (`0001637459-25-000015`); `fiscal_year` and
          `period_type` are then not used. Without it, the latest annual report.
      fiscal_year (int | None | Unset): The fiscal year wanted.
      period_type (FilingSelectorPeriodType | Unset): `annual` takes the latest 10-K, 20-F or 40-F; `quarterly` the
          latest of those or a 10-Q, whichever was filed last. Default: FilingSelectorPeriodType.ANNUAL.
  """

  ticker: str
  accession: None | str | Unset = UNSET
  fiscal_year: int | None | Unset = UNSET
  period_type: FilingSelectorPeriodType | Unset = FilingSelectorPeriodType.ANNUAL
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    ticker = self.ticker

    accession: None | str | Unset
    if isinstance(self.accession, Unset):
      accession = UNSET
    else:
      accession = self.accession

    fiscal_year: int | None | Unset
    if isinstance(self.fiscal_year, Unset):
      fiscal_year = UNSET
    else:
      fiscal_year = self.fiscal_year

    period_type: str | Unset = UNSET
    if not isinstance(self.period_type, Unset):
      period_type = self.period_type.value

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "ticker": ticker,
      }
    )
    if accession is not UNSET:
      field_dict["accession"] = accession
    if fiscal_year is not UNSET:
      field_dict["fiscal_year"] = fiscal_year
    if period_type is not UNSET:
      field_dict["period_type"] = period_type

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    ticker = d.pop("ticker")

    def _parse_accession(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    accession = _parse_accession(d.pop("accession", UNSET))

    def _parse_fiscal_year(data: object) -> int | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(int | None | Unset, data)

    fiscal_year = _parse_fiscal_year(d.pop("fiscal_year", UNSET))

    _period_type = d.pop("period_type", UNSET)
    period_type: FilingSelectorPeriodType | Unset
    if isinstance(_period_type, Unset):
      period_type = UNSET
    else:
      period_type = FilingSelectorPeriodType(_period_type)

    filing_selector = cls(
      ticker=ticker,
      accession=accession,
      fiscal_year=fiscal_year,
      period_type=period_type,
    )

    filing_selector.additional_properties = d
    return filing_selector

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
