from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="DocumentSection")


@_attrs_define
class DocumentSection:
  """Full document section retrieved by ID — one part of it when the section
  is long; `next_document_id` continues it.

      Attributes:
          document_id (str):
          graph_id (str):
          source_type (str):
          content (str):
          parent_document_id (None | str | Unset):
          page (int | None | Unset): The page of the stored file this section is, when its `source_type` is
              `uploaded_file`; absent otherwise.
          part (int | Unset):  Default: 1.
          part_count (int | Unset):  Default: 1.
          next_document_id (None | str | Unset):
          entity_ticker (None | str | Unset):
          entity_name (None | str | Unset):
          entity_cik (None | str | Unset):
          section_label (None | str | Unset):
          section_id (None | str | Unset):
          element_qname (None | str | Unset):
          filing_date (None | str | Unset):
          fiscal_year (int | None | Unset):
          fiscal_period (None | str | Unset):
          form_type (None | str | Unset):
          accession_number (None | str | Unset):
          xbrl_elements (list[str] | None | Unset):
          content_url (None | str | Unset):
          content_length (int | Unset):  Default: 0.
          document_title (None | str | Unset):
          tags (list[str] | None | Unset):
          folder (None | str | Unset):
  """

  document_id: str
  graph_id: str
  source_type: str
  content: str
  parent_document_id: None | str | Unset = UNSET
  page: int | None | Unset = UNSET
  part: int | Unset = 1
  part_count: int | Unset = 1
  next_document_id: None | str | Unset = UNSET
  entity_ticker: None | str | Unset = UNSET
  entity_name: None | str | Unset = UNSET
  entity_cik: None | str | Unset = UNSET
  section_label: None | str | Unset = UNSET
  section_id: None | str | Unset = UNSET
  element_qname: None | str | Unset = UNSET
  filing_date: None | str | Unset = UNSET
  fiscal_year: int | None | Unset = UNSET
  fiscal_period: None | str | Unset = UNSET
  form_type: None | str | Unset = UNSET
  accession_number: None | str | Unset = UNSET
  xbrl_elements: list[str] | None | Unset = UNSET
  content_url: None | str | Unset = UNSET
  content_length: int | Unset = 0
  document_title: None | str | Unset = UNSET
  tags: list[str] | None | Unset = UNSET
  folder: None | str | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    document_id = self.document_id

    graph_id = self.graph_id

    source_type = self.source_type

    content = self.content

    parent_document_id: None | str | Unset
    if isinstance(self.parent_document_id, Unset):
      parent_document_id = UNSET
    else:
      parent_document_id = self.parent_document_id

    page: int | None | Unset
    if isinstance(self.page, Unset):
      page = UNSET
    else:
      page = self.page

    part = self.part

    part_count = self.part_count

    next_document_id: None | str | Unset
    if isinstance(self.next_document_id, Unset):
      next_document_id = UNSET
    else:
      next_document_id = self.next_document_id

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

    entity_cik: None | str | Unset
    if isinstance(self.entity_cik, Unset):
      entity_cik = UNSET
    else:
      entity_cik = self.entity_cik

    section_label: None | str | Unset
    if isinstance(self.section_label, Unset):
      section_label = UNSET
    else:
      section_label = self.section_label

    section_id: None | str | Unset
    if isinstance(self.section_id, Unset):
      section_id = UNSET
    else:
      section_id = self.section_id

    element_qname: None | str | Unset
    if isinstance(self.element_qname, Unset):
      element_qname = UNSET
    else:
      element_qname = self.element_qname

    filing_date: None | str | Unset
    if isinstance(self.filing_date, Unset):
      filing_date = UNSET
    else:
      filing_date = self.filing_date

    fiscal_year: int | None | Unset
    if isinstance(self.fiscal_year, Unset):
      fiscal_year = UNSET
    else:
      fiscal_year = self.fiscal_year

    fiscal_period: None | str | Unset
    if isinstance(self.fiscal_period, Unset):
      fiscal_period = UNSET
    else:
      fiscal_period = self.fiscal_period

    form_type: None | str | Unset
    if isinstance(self.form_type, Unset):
      form_type = UNSET
    else:
      form_type = self.form_type

    accession_number: None | str | Unset
    if isinstance(self.accession_number, Unset):
      accession_number = UNSET
    else:
      accession_number = self.accession_number

    xbrl_elements: list[str] | None | Unset
    if isinstance(self.xbrl_elements, Unset):
      xbrl_elements = UNSET
    elif isinstance(self.xbrl_elements, list):
      xbrl_elements = self.xbrl_elements

    else:
      xbrl_elements = self.xbrl_elements

    content_url: None | str | Unset
    if isinstance(self.content_url, Unset):
      content_url = UNSET
    else:
      content_url = self.content_url

    content_length = self.content_length

    document_title: None | str | Unset
    if isinstance(self.document_title, Unset):
      document_title = UNSET
    else:
      document_title = self.document_title

    tags: list[str] | None | Unset
    if isinstance(self.tags, Unset):
      tags = UNSET
    elif isinstance(self.tags, list):
      tags = self.tags

    else:
      tags = self.tags

    folder: None | str | Unset
    if isinstance(self.folder, Unset):
      folder = UNSET
    else:
      folder = self.folder

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "document_id": document_id,
        "graph_id": graph_id,
        "source_type": source_type,
        "content": content,
      }
    )
    if parent_document_id is not UNSET:
      field_dict["parent_document_id"] = parent_document_id
    if page is not UNSET:
      field_dict["page"] = page
    if part is not UNSET:
      field_dict["part"] = part
    if part_count is not UNSET:
      field_dict["part_count"] = part_count
    if next_document_id is not UNSET:
      field_dict["next_document_id"] = next_document_id
    if entity_ticker is not UNSET:
      field_dict["entity_ticker"] = entity_ticker
    if entity_name is not UNSET:
      field_dict["entity_name"] = entity_name
    if entity_cik is not UNSET:
      field_dict["entity_cik"] = entity_cik
    if section_label is not UNSET:
      field_dict["section_label"] = section_label
    if section_id is not UNSET:
      field_dict["section_id"] = section_id
    if element_qname is not UNSET:
      field_dict["element_qname"] = element_qname
    if filing_date is not UNSET:
      field_dict["filing_date"] = filing_date
    if fiscal_year is not UNSET:
      field_dict["fiscal_year"] = fiscal_year
    if fiscal_period is not UNSET:
      field_dict["fiscal_period"] = fiscal_period
    if form_type is not UNSET:
      field_dict["form_type"] = form_type
    if accession_number is not UNSET:
      field_dict["accession_number"] = accession_number
    if xbrl_elements is not UNSET:
      field_dict["xbrl_elements"] = xbrl_elements
    if content_url is not UNSET:
      field_dict["content_url"] = content_url
    if content_length is not UNSET:
      field_dict["content_length"] = content_length
    if document_title is not UNSET:
      field_dict["document_title"] = document_title
    if tags is not UNSET:
      field_dict["tags"] = tags
    if folder is not UNSET:
      field_dict["folder"] = folder

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    document_id = d.pop("document_id")

    graph_id = d.pop("graph_id")

    source_type = d.pop("source_type")

    content = d.pop("content")

    def _parse_parent_document_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    parent_document_id = _parse_parent_document_id(d.pop("parent_document_id", UNSET))

    def _parse_page(data: object) -> int | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(int | None | Unset, data)

    page = _parse_page(d.pop("page", UNSET))

    part = d.pop("part", UNSET)

    part_count = d.pop("part_count", UNSET)

    def _parse_next_document_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    next_document_id = _parse_next_document_id(d.pop("next_document_id", UNSET))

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

    def _parse_entity_cik(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    entity_cik = _parse_entity_cik(d.pop("entity_cik", UNSET))

    def _parse_section_label(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    section_label = _parse_section_label(d.pop("section_label", UNSET))

    def _parse_section_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    section_id = _parse_section_id(d.pop("section_id", UNSET))

    def _parse_element_qname(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    element_qname = _parse_element_qname(d.pop("element_qname", UNSET))

    def _parse_filing_date(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    filing_date = _parse_filing_date(d.pop("filing_date", UNSET))

    def _parse_fiscal_year(data: object) -> int | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(int | None | Unset, data)

    fiscal_year = _parse_fiscal_year(d.pop("fiscal_year", UNSET))

    def _parse_fiscal_period(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    fiscal_period = _parse_fiscal_period(d.pop("fiscal_period", UNSET))

    def _parse_form_type(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    form_type = _parse_form_type(d.pop("form_type", UNSET))

    def _parse_accession_number(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    accession_number = _parse_accession_number(d.pop("accession_number", UNSET))

    def _parse_xbrl_elements(data: object) -> list[str] | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, list):
          raise TypeError()
        xbrl_elements_type_0 = cast(list[str], data)

        return xbrl_elements_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(list[str] | None | Unset, data)

    xbrl_elements = _parse_xbrl_elements(d.pop("xbrl_elements", UNSET))

    def _parse_content_url(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    content_url = _parse_content_url(d.pop("content_url", UNSET))

    content_length = d.pop("content_length", UNSET)

    def _parse_document_title(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    document_title = _parse_document_title(d.pop("document_title", UNSET))

    def _parse_tags(data: object) -> list[str] | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, list):
          raise TypeError()
        tags_type_0 = cast(list[str], data)

        return tags_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(list[str] | None | Unset, data)

    tags = _parse_tags(d.pop("tags", UNSET))

    def _parse_folder(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    folder = _parse_folder(d.pop("folder", UNSET))

    document_section = cls(
      document_id=document_id,
      graph_id=graph_id,
      source_type=source_type,
      content=content,
      parent_document_id=parent_document_id,
      page=page,
      part=part,
      part_count=part_count,
      next_document_id=next_document_id,
      entity_ticker=entity_ticker,
      entity_name=entity_name,
      entity_cik=entity_cik,
      section_label=section_label,
      section_id=section_id,
      element_qname=element_qname,
      filing_date=filing_date,
      fiscal_year=fiscal_year,
      fiscal_period=fiscal_period,
      form_type=form_type,
      accession_number=accession_number,
      xbrl_elements=xbrl_elements,
      content_url=content_url,
      content_length=content_length,
      document_title=document_title,
      tags=tags,
      folder=folder,
    )

    document_section.additional_properties = d
    return document_section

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
