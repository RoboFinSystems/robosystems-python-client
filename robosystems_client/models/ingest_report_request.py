from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.filing_selector import FilingSelector
  from ..models.report_rows_input import ReportRowsInput


T = TypeVar("T", bound="IngestReportRequest")


@_attrs_define
class IngestReportRequest:
  """CQRS body for `POST /operations/ingest-report`.

  Give exactly one source. In the call: `holon` (a report file already in
  the holon format), `tavi` (a Tavi JSON file) or `report` (rows read from a
  PDF or a workbook, which the server assembles into a holon). By reference,
  for a file too large to pass as text: `upload_id` (a holon or Tavi file
  uploaded with `create-report-upload`) or `filing` (a listed company's
  filing, read from the platform's published copy). Every route ends in a
  holon that is checked, stored as the record of what was received, and
  loaded onto the entity.

      Attributes:
          entity_id (str): The entity the report is about (see `create-issuer`).
          holon (None | str | Unset): The text of a `.holon.jsonld` report file.
          tavi (None | str | Unset): The text of a `.tavi.json` file. It is converted to a holon, which is what is stored.
          report (None | ReportRowsInput | Unset): The report as rows.
          upload_id (None | str | Unset): A report file uploaded with `create-report-upload`: a holon or a Tavi model,
              gzipped or not. The upload is removed once the report loads.
          filing (FilingSelector | None | Unset): A listed company's annual or quarterly filing by ticker, loaded from its
              published holon. Usually with `record_footing_differences`, since a filing's own arithmetic is the filer's.
          name (None | str | Unset): A display name for the report.
          require_source (bool | Unset): Refuse the report unless every value names its source. Default: False.
          check_breakdowns (bool | Unset): Also check every total against its terms within each breakdown, column by
              column. For a report stated in columns, such as a government's statements. A filing's breakdowns often carry a
              total whose terms are elsewhere, so leave it off for one. Default: False.
          sum_member_axes (list[str] | Unset): Axis qnames whose members add up: each member is checked against the
              members beneath it (a total column against its parts), and a value with no name on a typed axis against the
              values that have one.
          record_footing_differences (bool | Unset): Load a report whose only failures are totals that differ from the
              terms its calculation lists. For a filing taken as filed, by name (`filing`) or as an uploaded file
              (`upload_id`), whose own arithmetic is the filer's. Each such total is then a failed check on the section it is
              in (`totals_failed`), so the report loads and says where it is broken. Every other check still refuses, a
              balance sheet that does not balance and members that do not sum included. Default: False.
          dry_run (bool | Unset): Check the report and say what would load, without writing anything. Default: False.
          replace_existing (bool | Unset): Replace the report the entity already holds for the same period end and kind.
              Set it false to have the report refused instead, with nothing changed: for a caller that loads reports with
              nobody watching. Default: True.
  """

  entity_id: str
  holon: None | str | Unset = UNSET
  tavi: None | str | Unset = UNSET
  report: None | ReportRowsInput | Unset = UNSET
  upload_id: None | str | Unset = UNSET
  filing: FilingSelector | None | Unset = UNSET
  name: None | str | Unset = UNSET
  require_source: bool | Unset = False
  check_breakdowns: bool | Unset = False
  sum_member_axes: list[str] | Unset = UNSET
  record_footing_differences: bool | Unset = False
  dry_run: bool | Unset = False
  replace_existing: bool | Unset = True
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    from ..models.filing_selector import FilingSelector
    from ..models.report_rows_input import ReportRowsInput

    entity_id = self.entity_id

    holon: None | str | Unset
    if isinstance(self.holon, Unset):
      holon = UNSET
    else:
      holon = self.holon

    tavi: None | str | Unset
    if isinstance(self.tavi, Unset):
      tavi = UNSET
    else:
      tavi = self.tavi

    report: dict[str, Any] | None | Unset
    if isinstance(self.report, Unset):
      report = UNSET
    elif isinstance(self.report, ReportRowsInput):
      report = self.report.to_dict()
    else:
      report = self.report

    upload_id: None | str | Unset
    if isinstance(self.upload_id, Unset):
      upload_id = UNSET
    else:
      upload_id = self.upload_id

    filing: dict[str, Any] | None | Unset
    if isinstance(self.filing, Unset):
      filing = UNSET
    elif isinstance(self.filing, FilingSelector):
      filing = self.filing.to_dict()
    else:
      filing = self.filing

    name: None | str | Unset
    if isinstance(self.name, Unset):
      name = UNSET
    else:
      name = self.name

    require_source = self.require_source

    check_breakdowns = self.check_breakdowns

    sum_member_axes: list[str] | Unset = UNSET
    if not isinstance(self.sum_member_axes, Unset):
      sum_member_axes = self.sum_member_axes

    record_footing_differences = self.record_footing_differences

    dry_run = self.dry_run

    replace_existing = self.replace_existing

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "entity_id": entity_id,
      }
    )
    if holon is not UNSET:
      field_dict["holon"] = holon
    if tavi is not UNSET:
      field_dict["tavi"] = tavi
    if report is not UNSET:
      field_dict["report"] = report
    if upload_id is not UNSET:
      field_dict["upload_id"] = upload_id
    if filing is not UNSET:
      field_dict["filing"] = filing
    if name is not UNSET:
      field_dict["name"] = name
    if require_source is not UNSET:
      field_dict["require_source"] = require_source
    if check_breakdowns is not UNSET:
      field_dict["check_breakdowns"] = check_breakdowns
    if sum_member_axes is not UNSET:
      field_dict["sum_member_axes"] = sum_member_axes
    if record_footing_differences is not UNSET:
      field_dict["record_footing_differences"] = record_footing_differences
    if dry_run is not UNSET:
      field_dict["dry_run"] = dry_run
    if replace_existing is not UNSET:
      field_dict["replace_existing"] = replace_existing

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.filing_selector import FilingSelector
    from ..models.report_rows_input import ReportRowsInput

    d = dict(src_dict)
    entity_id = d.pop("entity_id")

    def _parse_holon(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    holon = _parse_holon(d.pop("holon", UNSET))

    def _parse_tavi(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    tavi = _parse_tavi(d.pop("tavi", UNSET))

    def _parse_report(data: object) -> None | ReportRowsInput | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        report_type_0 = ReportRowsInput.from_dict(data)

        return report_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(None | ReportRowsInput | Unset, data)

    report = _parse_report(d.pop("report", UNSET))

    def _parse_upload_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    upload_id = _parse_upload_id(d.pop("upload_id", UNSET))

    def _parse_filing(data: object) -> FilingSelector | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        filing_type_0 = FilingSelector.from_dict(data)

        return filing_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(FilingSelector | None | Unset, data)

    filing = _parse_filing(d.pop("filing", UNSET))

    def _parse_name(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    name = _parse_name(d.pop("name", UNSET))

    require_source = d.pop("require_source", UNSET)

    check_breakdowns = d.pop("check_breakdowns", UNSET)

    sum_member_axes = cast(list[str], d.pop("sum_member_axes", UNSET))

    record_footing_differences = d.pop("record_footing_differences", UNSET)

    dry_run = d.pop("dry_run", UNSET)

    replace_existing = d.pop("replace_existing", UNSET)

    ingest_report_request = cls(
      entity_id=entity_id,
      holon=holon,
      tavi=tavi,
      report=report,
      upload_id=upload_id,
      filing=filing,
      name=name,
      require_source=require_source,
      check_breakdowns=check_breakdowns,
      sum_member_axes=sum_member_axes,
      record_footing_differences=record_footing_differences,
      dry_run=dry_run,
      replace_existing=replace_existing,
    )

    ingest_report_request.additional_properties = d
    return ingest_report_request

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
