from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.net_suite_connection_config_credential_source import (
  NetSuiteConnectionConfigCredentialSource,
)
from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.net_suite_connection_config_journal_fields import (
    NetSuiteConnectionConfigJournalFields,
  )
  from ..models.net_suite_connection_config_line_fields import (
    NetSuiteConnectionConfigLineFields,
  )


T = TypeVar("T", bound="NetSuiteConnectionConfig")


@_attrs_define
class NetSuiteConnectionConfig:
  """NetSuite connection configuration.

  NetSuite keeps the group parent's books, as QuickBooks does. With
  `credential_source: oauth` (the default) the connection is created
  `pending_oauth`: a user signs in to the account through `oauth/init` and
  the callback, which stores that user's grant and starts the first sync.
  With `env` (only on deployments that turn on
  `NETSUITE_ENV_CREDENTIAL_CONNECTIONS_ENABLED`) the deployment's own
  integration credentials (the `NETSUITE_*` secrets) are proven against the
  account at once and the connection is `connected`. Either way it mirrors the books (`shadow`) until its write
  policy is changed. No secret travels in this request.

  `journal_fields` and `line_fields` give values for fields an account makes
  mandatory (a department, a custom segment), sent on every journal the
  write-back posts.

      Attributes:
          account_id (None | str | Unset): The NetSuite account id, as in the account's URLs (a sandbox's ends in `_SB1`,
              or `-sb1` in a host name). Required with `env`. With `oauth` it may be omitted: the user then signs in at
              NetSuite's shared login and the account they choose is taken from the callback, as a QuickBooks company is.
          subsidiary_id (None | str | Unset): OneWorld: the internal id of the one subsidiary to load, which must keep USD
              books. Required when the account has more than one non-elimination subsidiary: the sync refuses until it is set.
          accounting_book_id (None | str | Unset): Multi-Book Accounting: the internal id of the book to load. Omit on an
              account with one book.
          credential_source (NetSuiteConnectionConfigCredentialSource | Unset): `oauth`: a user signs in to NetSuite and
              consents (authorization code grant with PKCE). `env`: this deployment's own `NETSUITE_*` credentials. Default:
              NetSuiteConnectionConfigCredentialSource.OAUTH.
          client_id (None | str | Unset): `oauth` only: the client id of the account's integration record, when it is not
              the deployment's `NETSUITE_OAUTH_CLIENT_ID`. A public client has no secret.
          journal_fields (NetSuiteConnectionConfigJournalFields | Unset): Write-back: list fields the account requires on
              every journal, as field script id → internal id of the value (e.g. a mandatory department or custom segment).
          line_fields (NetSuiteConnectionConfigLineFields | Unset): Write-back: list fields the account requires on every
              journal line, as field script id → internal id of the value.
  """

  account_id: None | str | Unset = UNSET
  subsidiary_id: None | str | Unset = UNSET
  accounting_book_id: None | str | Unset = UNSET
  credential_source: NetSuiteConnectionConfigCredentialSource | Unset = (
    NetSuiteConnectionConfigCredentialSource.OAUTH
  )
  client_id: None | str | Unset = UNSET
  journal_fields: NetSuiteConnectionConfigJournalFields | Unset = UNSET
  line_fields: NetSuiteConnectionConfigLineFields | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    account_id: None | str | Unset
    if isinstance(self.account_id, Unset):
      account_id = UNSET
    else:
      account_id = self.account_id

    subsidiary_id: None | str | Unset
    if isinstance(self.subsidiary_id, Unset):
      subsidiary_id = UNSET
    else:
      subsidiary_id = self.subsidiary_id

    accounting_book_id: None | str | Unset
    if isinstance(self.accounting_book_id, Unset):
      accounting_book_id = UNSET
    else:
      accounting_book_id = self.accounting_book_id

    credential_source: str | Unset = UNSET
    if not isinstance(self.credential_source, Unset):
      credential_source = self.credential_source.value

    client_id: None | str | Unset
    if isinstance(self.client_id, Unset):
      client_id = UNSET
    else:
      client_id = self.client_id

    journal_fields: dict[str, Any] | Unset = UNSET
    if not isinstance(self.journal_fields, Unset):
      journal_fields = self.journal_fields.to_dict()

    line_fields: dict[str, Any] | Unset = UNSET
    if not isinstance(self.line_fields, Unset):
      line_fields = self.line_fields.to_dict()

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update({})
    if account_id is not UNSET:
      field_dict["account_id"] = account_id
    if subsidiary_id is not UNSET:
      field_dict["subsidiary_id"] = subsidiary_id
    if accounting_book_id is not UNSET:
      field_dict["accounting_book_id"] = accounting_book_id
    if credential_source is not UNSET:
      field_dict["credential_source"] = credential_source
    if client_id is not UNSET:
      field_dict["client_id"] = client_id
    if journal_fields is not UNSET:
      field_dict["journal_fields"] = journal_fields
    if line_fields is not UNSET:
      field_dict["line_fields"] = line_fields

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.net_suite_connection_config_journal_fields import (
      NetSuiteConnectionConfigJournalFields,
    )
    from ..models.net_suite_connection_config_line_fields import (
      NetSuiteConnectionConfigLineFields,
    )

    d = dict(src_dict)

    def _parse_account_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    account_id = _parse_account_id(d.pop("account_id", UNSET))

    def _parse_subsidiary_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    subsidiary_id = _parse_subsidiary_id(d.pop("subsidiary_id", UNSET))

    def _parse_accounting_book_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    accounting_book_id = _parse_accounting_book_id(d.pop("accounting_book_id", UNSET))

    _credential_source = d.pop("credential_source", UNSET)
    credential_source: NetSuiteConnectionConfigCredentialSource | Unset
    if isinstance(_credential_source, Unset):
      credential_source = UNSET
    else:
      credential_source = NetSuiteConnectionConfigCredentialSource(_credential_source)

    def _parse_client_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    client_id = _parse_client_id(d.pop("client_id", UNSET))

    _journal_fields = d.pop("journal_fields", UNSET)
    journal_fields: NetSuiteConnectionConfigJournalFields | Unset
    if isinstance(_journal_fields, Unset):
      journal_fields = UNSET
    else:
      journal_fields = NetSuiteConnectionConfigJournalFields.from_dict(_journal_fields)

    _line_fields = d.pop("line_fields", UNSET)
    line_fields: NetSuiteConnectionConfigLineFields | Unset
    if isinstance(_line_fields, Unset):
      line_fields = UNSET
    else:
      line_fields = NetSuiteConnectionConfigLineFields.from_dict(_line_fields)

    net_suite_connection_config = cls(
      account_id=account_id,
      subsidiary_id=subsidiary_id,
      accounting_book_id=accounting_book_id,
      credential_source=credential_source,
      client_id=client_id,
      journal_fields=journal_fields,
      line_fields=line_fields,
    )

    net_suite_connection_config.additional_properties = d
    return net_suite_connection_config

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
