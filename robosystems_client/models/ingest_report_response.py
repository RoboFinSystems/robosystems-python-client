from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.ingest_report_response_footing_differences_item import (
    IngestReportResponseFootingDifferencesItem,
  )
  from ..models.ingest_report_response_source_filing_type_0 import (
    IngestReportResponseSourceFilingType0,
  )
  from ..models.ingest_report_response_totals_checked import (
    IngestReportResponseTotalsChecked,
  )
  from ..models.ingest_report_response_totals_failed_item import (
    IngestReportResponseTotalsFailedItem,
  )
  from ..models.report_departure import ReportDeparture


T = TypeVar("T", bound="IngestReportResponse")


@_attrs_define
class IngestReportResponse:
  """What an ingest loaded, or on a dry run what it would load.

  Attributes:
      dry_run (bool): True when nothing was written.
      entity_id (str): The entity the report hangs on.
      period_end (datetime.date): The last day the report covers.
      kind (str): What the report is.
      fact_count (int): Values loaded as facts.
      section_count (int): Statements and tables loaded.
      calculations_checked (int): Totals that were compared with their terms; all agreed.
      balance_checked (bool): Whether total assets were compared with liabilities and equity.
      source_filing (IngestReportResponseSourceFilingType0 | None | Unset): For a report loaded with `filing`: which
          filing it was (`ticker`, `accession`, `form`, `filing_date`, `fiscal_year`).
      report_id (None | str | Unset): The report's ID in this graph; null on a dry run.
      members_checked (int | Unset): Members compared with the members beneath them, when `sum_member_axes` asked for
          it; all agreed. Default: 0.
      concepts_added (list[str] | Unset): Concepts the graph did not have, added to its received-reports vocabulary.
      breakdown_fact_count (int | Unset): Of `fact_count`, the values that belong to a breakdown: a member of an axis
          (a fund, a segment, governmental activities) or a name on a typed one. In the graph each is a fact with
          `has_dimensions` true and its `Dimension` nodes; the totals are the facts with it false. Default: 0.
      dimensional_facts_not_loaded (int | Unset): Breakdown values left in the stored file and not loaded: one
          reported as nil, or a second statement of a value already loaded. Default: 0.
      replaced_report_ids (list[str] | Unset): Earlier ingests for the same entity, period end and kind, now replaced.
          On a dry run, the ones a load would replace.
      stale_standardized_report_ids (list[str] | Unset): Standardized reports made from a report this ingest replaced.
          They keep the values of the replaced report until it is standardized again. On a dry run, the ones a load would
          leave so.
      unplaced_concepts (list[str] | Unset): Library concepts with a value that no section places, for a report sent
          as rows. Their values load, but appear on no statement or table.
      conforms_to_library (bool | None | Unset): For a report sent as rows: true when its balance sheet and income
          statement are arranged as the library arranges them, so their lines mean what the same lines mean in any other
          report. Null for a holon or a Tavi model, which is not compared.
      departures (list[ReportDeparture] | Unset): Each place the report departs from the library's arrangement. The
          report still loads; the list is kept with it.
      footing_differences (list[IngestReportResponseFootingDifferencesItem] | Unset): Totals that differ from their
          terms, where `record_footing_differences` was set: the concept, the period, the value reported and the sum of
          its terms, as the file's own check found them.
      totals_checked (IngestReportResponseTotalsChecked | Unset): The totals the report states, each checked against
          its terms as a rule on its section, counted by result: pass, fail, skipped (nothing to compare). A total is
          allowed the rounding of its own precision.
      totals_failed (list[IngestReportResponseTotalsFailedItem] | Unset): Each total that does not foot: its section,
          whether that is a primary statement, the total, and for each period the value reported, the sum of its terms and
          the difference.
  """

  dry_run: bool
  entity_id: str
  period_end: datetime.date
  kind: str
  fact_count: int
  section_count: int
  calculations_checked: int
  balance_checked: bool
  source_filing: IngestReportResponseSourceFilingType0 | None | Unset = UNSET
  report_id: None | str | Unset = UNSET
  members_checked: int | Unset = 0
  concepts_added: list[str] | Unset = UNSET
  breakdown_fact_count: int | Unset = 0
  dimensional_facts_not_loaded: int | Unset = 0
  replaced_report_ids: list[str] | Unset = UNSET
  stale_standardized_report_ids: list[str] | Unset = UNSET
  unplaced_concepts: list[str] | Unset = UNSET
  conforms_to_library: bool | None | Unset = UNSET
  departures: list[ReportDeparture] | Unset = UNSET
  footing_differences: list[IngestReportResponseFootingDifferencesItem] | Unset = UNSET
  totals_checked: IngestReportResponseTotalsChecked | Unset = UNSET
  totals_failed: list[IngestReportResponseTotalsFailedItem] | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    from ..models.ingest_report_response_source_filing_type_0 import (
      IngestReportResponseSourceFilingType0,
    )

    dry_run = self.dry_run

    entity_id = self.entity_id

    period_end = self.period_end.isoformat()

    kind = self.kind

    fact_count = self.fact_count

    section_count = self.section_count

    calculations_checked = self.calculations_checked

    balance_checked = self.balance_checked

    source_filing: dict[str, Any] | None | Unset
    if isinstance(self.source_filing, Unset):
      source_filing = UNSET
    elif isinstance(self.source_filing, IngestReportResponseSourceFilingType0):
      source_filing = self.source_filing.to_dict()
    else:
      source_filing = self.source_filing

    report_id: None | str | Unset
    if isinstance(self.report_id, Unset):
      report_id = UNSET
    else:
      report_id = self.report_id

    members_checked = self.members_checked

    concepts_added: list[str] | Unset = UNSET
    if not isinstance(self.concepts_added, Unset):
      concepts_added = self.concepts_added

    breakdown_fact_count = self.breakdown_fact_count

    dimensional_facts_not_loaded = self.dimensional_facts_not_loaded

    replaced_report_ids: list[str] | Unset = UNSET
    if not isinstance(self.replaced_report_ids, Unset):
      replaced_report_ids = self.replaced_report_ids

    stale_standardized_report_ids: list[str] | Unset = UNSET
    if not isinstance(self.stale_standardized_report_ids, Unset):
      stale_standardized_report_ids = self.stale_standardized_report_ids

    unplaced_concepts: list[str] | Unset = UNSET
    if not isinstance(self.unplaced_concepts, Unset):
      unplaced_concepts = self.unplaced_concepts

    conforms_to_library: bool | None | Unset
    if isinstance(self.conforms_to_library, Unset):
      conforms_to_library = UNSET
    else:
      conforms_to_library = self.conforms_to_library

    departures: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.departures, Unset):
      departures = []
      for departures_item_data in self.departures:
        departures_item = departures_item_data.to_dict()
        departures.append(departures_item)

    footing_differences: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.footing_differences, Unset):
      footing_differences = []
      for footing_differences_item_data in self.footing_differences:
        footing_differences_item = footing_differences_item_data.to_dict()
        footing_differences.append(footing_differences_item)

    totals_checked: dict[str, Any] | Unset = UNSET
    if not isinstance(self.totals_checked, Unset):
      totals_checked = self.totals_checked.to_dict()

    totals_failed: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.totals_failed, Unset):
      totals_failed = []
      for totals_failed_item_data in self.totals_failed:
        totals_failed_item = totals_failed_item_data.to_dict()
        totals_failed.append(totals_failed_item)

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "dry_run": dry_run,
        "entity_id": entity_id,
        "period_end": period_end,
        "kind": kind,
        "fact_count": fact_count,
        "section_count": section_count,
        "calculations_checked": calculations_checked,
        "balance_checked": balance_checked,
      }
    )
    if source_filing is not UNSET:
      field_dict["source_filing"] = source_filing
    if report_id is not UNSET:
      field_dict["report_id"] = report_id
    if members_checked is not UNSET:
      field_dict["members_checked"] = members_checked
    if concepts_added is not UNSET:
      field_dict["concepts_added"] = concepts_added
    if breakdown_fact_count is not UNSET:
      field_dict["breakdown_fact_count"] = breakdown_fact_count
    if dimensional_facts_not_loaded is not UNSET:
      field_dict["dimensional_facts_not_loaded"] = dimensional_facts_not_loaded
    if replaced_report_ids is not UNSET:
      field_dict["replaced_report_ids"] = replaced_report_ids
    if stale_standardized_report_ids is not UNSET:
      field_dict["stale_standardized_report_ids"] = stale_standardized_report_ids
    if unplaced_concepts is not UNSET:
      field_dict["unplaced_concepts"] = unplaced_concepts
    if conforms_to_library is not UNSET:
      field_dict["conforms_to_library"] = conforms_to_library
    if departures is not UNSET:
      field_dict["departures"] = departures
    if footing_differences is not UNSET:
      field_dict["footing_differences"] = footing_differences
    if totals_checked is not UNSET:
      field_dict["totals_checked"] = totals_checked
    if totals_failed is not UNSET:
      field_dict["totals_failed"] = totals_failed

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.ingest_report_response_footing_differences_item import (
      IngestReportResponseFootingDifferencesItem,
    )
    from ..models.ingest_report_response_source_filing_type_0 import (
      IngestReportResponseSourceFilingType0,
    )
    from ..models.ingest_report_response_totals_checked import (
      IngestReportResponseTotalsChecked,
    )
    from ..models.ingest_report_response_totals_failed_item import (
      IngestReportResponseTotalsFailedItem,
    )
    from ..models.report_departure import ReportDeparture

    d = dict(src_dict)
    dry_run = d.pop("dry_run")

    entity_id = d.pop("entity_id")

    period_end = datetime.date.fromisoformat(d.pop("period_end"))

    kind = d.pop("kind")

    fact_count = d.pop("fact_count")

    section_count = d.pop("section_count")

    calculations_checked = d.pop("calculations_checked")

    balance_checked = d.pop("balance_checked")

    def _parse_source_filing(
      data: object,
    ) -> IngestReportResponseSourceFilingType0 | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        source_filing_type_0 = IngestReportResponseSourceFilingType0.from_dict(data)

        return source_filing_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(IngestReportResponseSourceFilingType0 | None | Unset, data)

    source_filing = _parse_source_filing(d.pop("source_filing", UNSET))

    def _parse_report_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    report_id = _parse_report_id(d.pop("report_id", UNSET))

    members_checked = d.pop("members_checked", UNSET)

    concepts_added = cast(list[str], d.pop("concepts_added", UNSET))

    breakdown_fact_count = d.pop("breakdown_fact_count", UNSET)

    dimensional_facts_not_loaded = d.pop("dimensional_facts_not_loaded", UNSET)

    replaced_report_ids = cast(list[str], d.pop("replaced_report_ids", UNSET))

    stale_standardized_report_ids = cast(
      list[str], d.pop("stale_standardized_report_ids", UNSET)
    )

    unplaced_concepts = cast(list[str], d.pop("unplaced_concepts", UNSET))

    def _parse_conforms_to_library(data: object) -> bool | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(bool | None | Unset, data)

    conforms_to_library = _parse_conforms_to_library(
      d.pop("conforms_to_library", UNSET)
    )

    _departures = d.pop("departures", UNSET)
    departures: list[ReportDeparture] | Unset = UNSET
    if _departures is not UNSET:
      departures = []
      for departures_item_data in _departures:
        departures_item = ReportDeparture.from_dict(departures_item_data)

        departures.append(departures_item)

    _footing_differences = d.pop("footing_differences", UNSET)
    footing_differences: list[IngestReportResponseFootingDifferencesItem] | Unset = (
      UNSET
    )
    if _footing_differences is not UNSET:
      footing_differences = []
      for footing_differences_item_data in _footing_differences:
        footing_differences_item = IngestReportResponseFootingDifferencesItem.from_dict(
          footing_differences_item_data
        )

        footing_differences.append(footing_differences_item)

    _totals_checked = d.pop("totals_checked", UNSET)
    totals_checked: IngestReportResponseTotalsChecked | Unset
    if isinstance(_totals_checked, Unset):
      totals_checked = UNSET
    else:
      totals_checked = IngestReportResponseTotalsChecked.from_dict(_totals_checked)

    _totals_failed = d.pop("totals_failed", UNSET)
    totals_failed: list[IngestReportResponseTotalsFailedItem] | Unset = UNSET
    if _totals_failed is not UNSET:
      totals_failed = []
      for totals_failed_item_data in _totals_failed:
        totals_failed_item = IngestReportResponseTotalsFailedItem.from_dict(
          totals_failed_item_data
        )

        totals_failed.append(totals_failed_item)

    ingest_report_response = cls(
      dry_run=dry_run,
      entity_id=entity_id,
      period_end=period_end,
      kind=kind,
      fact_count=fact_count,
      section_count=section_count,
      calculations_checked=calculations_checked,
      balance_checked=balance_checked,
      source_filing=source_filing,
      report_id=report_id,
      members_checked=members_checked,
      concepts_added=concepts_added,
      breakdown_fact_count=breakdown_fact_count,
      dimensional_facts_not_loaded=dimensional_facts_not_loaded,
      replaced_report_ids=replaced_report_ids,
      stale_standardized_report_ids=stale_standardized_report_ids,
      unplaced_concepts=unplaced_concepts,
      conforms_to_library=conforms_to_library,
      departures=departures,
      footing_differences=footing_differences,
      totals_checked=totals_checked,
      totals_failed=totals_failed,
    )

    ingest_report_response.additional_properties = d
    return ingest_report_response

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
