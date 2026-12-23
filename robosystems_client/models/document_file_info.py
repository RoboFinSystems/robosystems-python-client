from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="DocumentFileInfo")


@_attrs_define
class DocumentFileInfo:
  """The stored file behind a document, when it is one.

  Attributes:
      file_name (str): The file's name as uploaded.
      content_type (str): The file's media type.
      size_bytes (int): The stored file's size.
      sha256 (str): Hex SHA-256 of the stored bytes, taken when the upload completed. A stored file never changes, so
          this identifies it.
      search (str | Unset): Where the file stands with search. `off`: stored and read, not searched, and outside the
          plan's document limit (the default). `indexing`: its pages are being read. `indexed`: every page with text is
          searchable. `indexed_partial`: the file is longer than the page cap, and search covers its first pages.
          `no_text`: a scan or a photo, with nothing to search. `limit_reached`: search was asked for with the graph at
          its document limit, so the file is stored and not searched. `failed`: the file could not be read. A file that is
          `indexing`, `indexed` or `indexed_partial` counts as one document toward the limit. Default: 'off'.
      page_count (int | None | Unset): Pages in the file, known once it has been read for search.
      pages_indexed (int | Unset): The pages search can find: those with text, up to the cap. Default: 0.
      search_note (None | str | Unset): What the `search` state means for the reader, when it needs saying.
  """

  file_name: str
  content_type: str
  size_bytes: int
  sha256: str
  search: str | Unset = "off"
  page_count: int | None | Unset = UNSET
  pages_indexed: int | Unset = 0
  search_note: None | str | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    file_name = self.file_name

    content_type = self.content_type

    size_bytes = self.size_bytes

    sha256 = self.sha256

    search = self.search

    page_count: int | None | Unset
    if isinstance(self.page_count, Unset):
      page_count = UNSET
    else:
      page_count = self.page_count

    pages_indexed = self.pages_indexed

    search_note: None | str | Unset
    if isinstance(self.search_note, Unset):
      search_note = UNSET
    else:
      search_note = self.search_note

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "file_name": file_name,
        "content_type": content_type,
        "size_bytes": size_bytes,
        "sha256": sha256,
      }
    )
    if search is not UNSET:
      field_dict["search"] = search
    if page_count is not UNSET:
      field_dict["page_count"] = page_count
    if pages_indexed is not UNSET:
      field_dict["pages_indexed"] = pages_indexed
    if search_note is not UNSET:
      field_dict["search_note"] = search_note

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    file_name = d.pop("file_name")

    content_type = d.pop("content_type")

    size_bytes = d.pop("size_bytes")

    sha256 = d.pop("sha256")

    search = d.pop("search", UNSET)

    def _parse_page_count(data: object) -> int | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(int | None | Unset, data)

    page_count = _parse_page_count(d.pop("page_count", UNSET))

    pages_indexed = d.pop("pages_indexed", UNSET)

    def _parse_search_note(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    search_note = _parse_search_note(d.pop("search_note", UNSET))

    document_file_info = cls(
      file_name=file_name,
      content_type=content_type,
      size_bytes=size_bytes,
      sha256=sha256,
      search=search,
      page_count=page_count,
      pages_indexed=pages_indexed,
      search_note=search_note,
    )

    document_file_info.additional_properties = d
    return document_file_info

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
