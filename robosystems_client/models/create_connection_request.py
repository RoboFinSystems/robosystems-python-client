from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.create_connection_request_provider import CreateConnectionRequestProvider
from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.external_connection_config import ExternalConnectionConfig
  from ..models.mercury_connection_config import MercuryConnectionConfig
  from ..models.net_suite_connection_config import NetSuiteConnectionConfig
  from ..models.plaid_connection_config import PlaidConnectionConfig
  from ..models.quick_books_connection_config import QuickBooksConnectionConfig


T = TypeVar("T", bound="CreateConnectionRequest")


@_attrs_define
class CreateConnectionRequest:
  """Request to create a new connection.

  Attributes:
      provider (CreateConnectionRequestProvider): Connection provider type
      entity_id (None | str | Unset): QuickBooks: the entity whose books it keeps, which can only be the group parent;
          omit it. A bank feed names its entity on its own config.
      quickbooks_config (None | QuickBooksConnectionConfig | Unset):
      external_config (ExternalConnectionConfig | None | Unset):
      mercury_config (MercuryConnectionConfig | None | Unset):
      plaid_config (None | PlaidConnectionConfig | Unset):
      netsuite_config (NetSuiteConnectionConfig | None | Unset):
  """

  provider: CreateConnectionRequestProvider
  entity_id: None | str | Unset = UNSET
  quickbooks_config: None | QuickBooksConnectionConfig | Unset = UNSET
  external_config: ExternalConnectionConfig | None | Unset = UNSET
  mercury_config: MercuryConnectionConfig | None | Unset = UNSET
  plaid_config: None | PlaidConnectionConfig | Unset = UNSET
  netsuite_config: NetSuiteConnectionConfig | None | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    from ..models.external_connection_config import ExternalConnectionConfig
    from ..models.mercury_connection_config import MercuryConnectionConfig
    from ..models.net_suite_connection_config import NetSuiteConnectionConfig
    from ..models.plaid_connection_config import PlaidConnectionConfig
    from ..models.quick_books_connection_config import QuickBooksConnectionConfig

    provider = self.provider.value

    entity_id: None | str | Unset
    if isinstance(self.entity_id, Unset):
      entity_id = UNSET
    else:
      entity_id = self.entity_id

    quickbooks_config: dict[str, Any] | None | Unset
    if isinstance(self.quickbooks_config, Unset):
      quickbooks_config = UNSET
    elif isinstance(self.quickbooks_config, QuickBooksConnectionConfig):
      quickbooks_config = self.quickbooks_config.to_dict()
    else:
      quickbooks_config = self.quickbooks_config

    external_config: dict[str, Any] | None | Unset
    if isinstance(self.external_config, Unset):
      external_config = UNSET
    elif isinstance(self.external_config, ExternalConnectionConfig):
      external_config = self.external_config.to_dict()
    else:
      external_config = self.external_config

    mercury_config: dict[str, Any] | None | Unset
    if isinstance(self.mercury_config, Unset):
      mercury_config = UNSET
    elif isinstance(self.mercury_config, MercuryConnectionConfig):
      mercury_config = self.mercury_config.to_dict()
    else:
      mercury_config = self.mercury_config

    plaid_config: dict[str, Any] | None | Unset
    if isinstance(self.plaid_config, Unset):
      plaid_config = UNSET
    elif isinstance(self.plaid_config, PlaidConnectionConfig):
      plaid_config = self.plaid_config.to_dict()
    else:
      plaid_config = self.plaid_config

    netsuite_config: dict[str, Any] | None | Unset
    if isinstance(self.netsuite_config, Unset):
      netsuite_config = UNSET
    elif isinstance(self.netsuite_config, NetSuiteConnectionConfig):
      netsuite_config = self.netsuite_config.to_dict()
    else:
      netsuite_config = self.netsuite_config

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "provider": provider,
      }
    )
    if entity_id is not UNSET:
      field_dict["entity_id"] = entity_id
    if quickbooks_config is not UNSET:
      field_dict["quickbooks_config"] = quickbooks_config
    if external_config is not UNSET:
      field_dict["external_config"] = external_config
    if mercury_config is not UNSET:
      field_dict["mercury_config"] = mercury_config
    if plaid_config is not UNSET:
      field_dict["plaid_config"] = plaid_config
    if netsuite_config is not UNSET:
      field_dict["netsuite_config"] = netsuite_config

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.external_connection_config import ExternalConnectionConfig
    from ..models.mercury_connection_config import MercuryConnectionConfig
    from ..models.net_suite_connection_config import NetSuiteConnectionConfig
    from ..models.plaid_connection_config import PlaidConnectionConfig
    from ..models.quick_books_connection_config import QuickBooksConnectionConfig

    d = dict(src_dict)
    provider = CreateConnectionRequestProvider(d.pop("provider"))

    def _parse_entity_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    entity_id = _parse_entity_id(d.pop("entity_id", UNSET))

    def _parse_quickbooks_config(
      data: object,
    ) -> None | QuickBooksConnectionConfig | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        quickbooks_config_type_0 = QuickBooksConnectionConfig.from_dict(data)

        return quickbooks_config_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(None | QuickBooksConnectionConfig | Unset, data)

    quickbooks_config = _parse_quickbooks_config(d.pop("quickbooks_config", UNSET))

    def _parse_external_config(data: object) -> ExternalConnectionConfig | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        external_config_type_0 = ExternalConnectionConfig.from_dict(data)

        return external_config_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(ExternalConnectionConfig | None | Unset, data)

    external_config = _parse_external_config(d.pop("external_config", UNSET))

    def _parse_mercury_config(data: object) -> MercuryConnectionConfig | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        mercury_config_type_0 = MercuryConnectionConfig.from_dict(data)

        return mercury_config_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(MercuryConnectionConfig | None | Unset, data)

    mercury_config = _parse_mercury_config(d.pop("mercury_config", UNSET))

    def _parse_plaid_config(data: object) -> None | PlaidConnectionConfig | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        plaid_config_type_0 = PlaidConnectionConfig.from_dict(data)

        return plaid_config_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(None | PlaidConnectionConfig | Unset, data)

    plaid_config = _parse_plaid_config(d.pop("plaid_config", UNSET))

    def _parse_netsuite_config(data: object) -> NetSuiteConnectionConfig | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, dict):
          raise TypeError()
        netsuite_config_type_0 = NetSuiteConnectionConfig.from_dict(data)

        return netsuite_config_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(NetSuiteConnectionConfig | None | Unset, data)

    netsuite_config = _parse_netsuite_config(d.pop("netsuite_config", UNSET))

    create_connection_request = cls(
      provider=provider,
      entity_id=entity_id,
      quickbooks_config=quickbooks_config,
      external_config=external_config,
      mercury_config=mercury_config,
      plaid_config=plaid_config,
      netsuite_config=netsuite_config,
    )

    create_connection_request.additional_properties = d
    return create_connection_request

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
