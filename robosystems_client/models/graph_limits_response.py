from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.backup_limits import BackupLimits
  from ..models.content_limits import ContentLimits
  from ..models.copy_operation_limits import CopyOperationLimits
  from ..models.credit_limits import CreditLimits
  from ..models.document_limits import DocumentLimits
  from ..models.instance_usage import InstanceUsage
  from ..models.query_limits import QueryLimits
  from ..models.query_surface_limits import QuerySurfaceLimits
  from ..models.rate_limits import RateLimits
  from ..models.storage_limits import StorageLimits
  from ..models.subgraph_limits import SubgraphLimits


T = TypeVar("T", bound="GraphLimitsResponse")


@_attrs_define
class GraphLimitsResponse:
  """Every operational limit that applies to a graph, and its usage.

  Attributes:
      graph_id (str): Graph database identifier
      subscription_tier (str): Rate-limit tier enforced for requests to this graph
      graph_tier (str): Graph's database tier
      is_shared_repository (bool): Whether this is a shared repository
      queries (QueryLimits): Query operation limits.
      rate_limits (RateLimits): The Cypher query budget; `query_surfaces` has every surface's.
      storage (None | StorageLimits | Unset): Storage limits and usage (user graphs only)
      copy_operations (CopyOperationLimits | None | Unset): File upload limits (user graphs only)
      backups (BackupLimits | None | Unset): Backup operation limits (user graphs only)
      query_surfaces (None | QuerySurfaceLimits | Unset): Request, row and time limits for Cypher, MCP and SQL
      credits_ (CreditLimits | None | Unset): AI credit limits (if applicable)
      documents (DocumentLimits | None | Unset): Knowledge-base document usage and tier cap (user graphs only)
      subgraphs (None | SubgraphLimits | Unset): Subgraph count and tier cap (parent user graphs only)
      content (ContentLimits | None | Unset): Per-operation materialization limits (if applicable)
      instance (InstanceUsage | None | Unset): Aggregate instance storage usage (user graphs only)
  """

  graph_id: str
  subscription_tier: str
  graph_tier: str
  is_shared_repository: bool
  queries: QueryLimits
  rate_limits: RateLimits
  storage: None | StorageLimits | Unset = UNSET
  copy_operations: CopyOperationLimits | None | Unset = UNSET
  backups: BackupLimits | None | Unset = UNSET
  query_surfaces: None | QuerySurfaceLimits | Unset = UNSET
  credits_: CreditLimits | None | Unset = UNSET
  documents: DocumentLimits | None | Unset = UNSET
  subgraphs: None | SubgraphLimits | Unset = UNSET
  content: ContentLimits | None | Unset = UNSET
  instance: InstanceUsage | None | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    from ..models.backup_limits import BackupLimits
    from ..models.content_limits import ContentLimits
    from ..models.copy_operation_limits import CopyOperationLimits
    from ..models.credit_limits import CreditLimits
    from ..models.document_limits import DocumentLimits
    from ..models.instance_usage import InstanceUsage
    from ..models.query_surface_limits import QuerySurfaceLimits
    from ..models.storage_limits import StorageLimits
    from ..models.subgraph_limits import SubgraphLimits

    graph_id = self.graph_id

    subscription_tier = self.subscription_tier

    graph_tier = self.graph_tier

    is_shared_repository = self.is_shared_repository

    queries = self.queries.to_dict()

    rate_limits = self.rate_limits.to_dict()

    storage: dict[str, Any] | None | Unset
    if isinstance(self.storage, Unset):
      storage = UNSET
    elif isinstance(self.storage, StorageLimits):
      storage = self.storage.to_dict()
    else:
      storage = self.storage

    copy_operations: dict[str, Any] | None | Unset
    if isinstance(self.copy_operations, Unset):
      copy_operations = UNSET
    elif isinstance(self.copy_operations, CopyOperationLimits):
      copy_operations = self.copy_operations.to_dict()
    else:
      copy_operations = self.copy_operations

    backups: dict[str, Any] | None | Unset
    if isinstance(self.backups, Unset):
      backups = UNSET
    elif isinstance(self.backups, BackupLimits):
      backups = self.backups.to_dict()
    else:
      backups = self.backups

    query_surfaces: dict[str, Any] | None | Unset
    if isinstance(self.query_surfaces, Unset):
      query_surfaces = UNSET
    elif isinstance(self.query_surfaces, QuerySurfaceLimits):
      query_surfaces = self.query_surfaces.to_dict()
    else:
      query_surfaces = self.query_surfaces

    credits_: dict[str, Any] | None | Unset
    if isinstance(self.credits_, Unset):
      credits_ = UNSET
    elif isinstance(self.credits_, CreditLimits):
      credits_ = self.credits_.to_dict()
    else:
      credits_ = self.credits_

    documents: dict[str, Any] | None | Unset
    if isinstance(self.documents, Unset):
      documents = UNSET
    elif isinstance(self.documents, DocumentLimits):
      documents = self.documents.to_dict()
    else:
      documents = self.documents

    subgraphs: dict[str, Any] | None | Unset
    if isinstance(self.subgraphs, Unset):
      subgraphs = UNSET
    elif isinstance(self.subgraphs, SubgraphLimits):
      subgraphs = self.subgraphs.to_dict()
    else:
      subgraphs = self.subgraphs

    content: dict[str, Any] | None | Unset
    if isinstance(self.content, Unset):
      content = UNSET
    elif isinstance(self.content, ContentLimits):
      content = self.content.to_dict()
    else:
      content = self.content

    instance: dict[str, Any] | None | Unset
    if isinstance(self.instance, Unset):
      instance = UNSET
    elif isinstance(self.instance, InstanceUsage):
      instance = self.instance.to_dict()
    else:
      instance = self.instance

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "graph_id": graph_id,
        "subscription_tier": subscription_tier,
        "graph_tier": graph_tier,
        "is_shared_repository": is_shared_repository,
        "queries": queries,
        "rate_limits": rate_limits,
      }
    )
    if storage is not UNSET:
      field_dict["storage"] = storage
    if copy_operations is not UNSET:
      field_dict["copy_operations"] = copy_operations
    if backups is not UNSET:
      field_dict["backups"] = backups
    if query_surfaces is not UNSET:
      field_dict["query_surfaces"] = query_surfaces
    if credits_ is not UNSET:
      field_dict["credits"] = credits_
    if documents is not UNSET:
      field_dict["documents"] = documents
    if subgraphs is not UNSET:
      field_dict["subgraphs"] = subgraphs
    if content is not UNSET:
      field_dict["content"] = content
    if instance is not UNSET:
      field_dict["instance"] = instance

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.backup_limits import BackupLimits
    from ..models.content_limits import ContentLimits
    from ..models.copy_operation_limits import CopyOperationLimits
    from ..models.credit_limits import CreditLimits
    from ..models.document_limits import DocumentLimits
    from ..models.instance_usage import InstanceUsage
    from ..models.query_limits import QueryLimits
    from ..models.query_surface_limits import QuerySurfaceLimits
    from ..models.rate_limits import RateLimits
    from ..models.storage_limits import StorageLimits
    from ..models.subgraph_limits import SubgraphLimits

    d = dict(src_dict)
    graph_id = d.pop("graph_id")

    subscription_tier = d.pop("subscription_tier")

    graph_tier = d.pop("graph_tier")

    is_shared_repository = d.pop("is_shared_repository")

    queries = QueryLimits.from_dict(d.pop("queries"))

    rate_limits = RateLimits.from_dict(d.pop("rate_limits"))

    def _parse_storage(data: object) -> None | StorageLimits | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        storage_type_0 = StorageLimits.from_dict(data)

        return storage_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(None | StorageLimits | Unset, data)

    storage = _parse_storage(d.pop("storage", UNSET))

    def _parse_copy_operations(data: object) -> CopyOperationLimits | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        copy_operations_type_0 = CopyOperationLimits.from_dict(data)

        return copy_operations_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(CopyOperationLimits | None | Unset, data)

    copy_operations = _parse_copy_operations(d.pop("copy_operations", UNSET))

    def _parse_backups(data: object) -> BackupLimits | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        backups_type_0 = BackupLimits.from_dict(data)

        return backups_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(BackupLimits | None | Unset, data)

    backups = _parse_backups(d.pop("backups", UNSET))

    def _parse_query_surfaces(data: object) -> None | QuerySurfaceLimits | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        query_surfaces_type_0 = QuerySurfaceLimits.from_dict(data)

        return query_surfaces_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(None | QuerySurfaceLimits | Unset, data)

    query_surfaces = _parse_query_surfaces(d.pop("query_surfaces", UNSET))

    def _parse_credits_(data: object) -> CreditLimits | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        credits_type_0 = CreditLimits.from_dict(data)

        return credits_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(CreditLimits | None | Unset, data)

    credits_ = _parse_credits_(d.pop("credits", UNSET))

    def _parse_documents(data: object) -> DocumentLimits | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        documents_type_0 = DocumentLimits.from_dict(data)

        return documents_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(DocumentLimits | None | Unset, data)

    documents = _parse_documents(d.pop("documents", UNSET))

    def _parse_subgraphs(data: object) -> None | SubgraphLimits | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        subgraphs_type_0 = SubgraphLimits.from_dict(data)

        return subgraphs_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(None | SubgraphLimits | Unset, data)

    subgraphs = _parse_subgraphs(d.pop("subgraphs", UNSET))

    def _parse_content(data: object) -> ContentLimits | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        content_type_0 = ContentLimits.from_dict(data)

        return content_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(ContentLimits | None | Unset, data)

    content = _parse_content(d.pop("content", UNSET))

    def _parse_instance(data: object) -> InstanceUsage | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        instance_type_0 = InstanceUsage.from_dict(data)

        return instance_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(InstanceUsage | None | Unset, data)

    instance = _parse_instance(d.pop("instance", UNSET))

    graph_limits_response = cls(
      graph_id=graph_id,
      subscription_tier=subscription_tier,
      graph_tier=graph_tier,
      is_shared_repository=is_shared_repository,
      queries=queries,
      rate_limits=rate_limits,
      storage=storage,
      copy_operations=copy_operations,
      backups=backups,
      query_surfaces=query_surfaces,
      credits_=credits_,
      documents=documents,
      subgraphs=subgraphs,
      content=content,
      instance=instance,
    )

    graph_limits_response.additional_properties = d
    return graph_limits_response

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
