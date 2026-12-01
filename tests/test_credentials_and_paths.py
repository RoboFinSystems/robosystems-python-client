"""Credentials stay with the client they were given to, and ids stay in their
path segment."""

import pytest

from robosystems_client.client import AuthenticatedClient, Client
from robosystems_client.clients.auth_integration import (
  AuthenticatedClients,
  CookieAuthClients,
)
from robosystems_client.clients.facade import (
  RoboSystemsClientConfig,
  RoboSystemsClients,
)
from robosystems_client.clients.graph_client import GraphClient
from robosystems_client.clients.ledger_client import LedgerClient
from robosystems_client.clients.paths import path_segment
from robosystems_client.clients.sse_client import SSEClient, SSEConfig
from robosystems_client.clients.token_utils import resolve_auth_headers

BASE = "http://localhost:8000"
KEY_A = "rfsAAAAAAAAAAAAAAAAAAAAAAAA"
KEY_B = "rfsBBBBBBBBBBBBBBBBBBBBBBBB"

NOT_ONE_SEGMENT = [
  "",
  ".",
  "..",
  "../../v1/user/api-keys",
  "kg1/../../admin",
  "kg1?x=",
  "kg1#frag",
  "kg 1",
  "kg1%2F..",
]


@pytest.mark.unit
class TestPathSegments:
  @pytest.mark.parametrize(
    "value", ["kg1a2b3c", "op_01J0000000000000000000000A", "sec"]
  )
  def test_ids_pass_through(self, value):
    assert path_segment(value, "graph_id") == value

  @pytest.mark.parametrize("value", NOT_ONE_SEGMENT)
  def test_anything_else_is_refused(self, value):
    with pytest.raises(ValueError, match="single path segment"):
      path_segment(value, "graph_id")

  @pytest.mark.parametrize("graph_id", NOT_ONE_SEGMENT)
  def test_a_graphql_read_sends_nothing(self, graph_id, httpx_mock):
    ledger = LedgerClient({"base_url": BASE, "token": KEY_A})
    with pytest.raises(ValueError, match="single path segment"):
      ledger.get_entity(graph_id)
    assert httpx_mock.get_requests() == []

  @pytest.mark.parametrize("operation_id", NOT_ONE_SEGMENT)
  def test_a_stream_is_refused_before_it_opens(self, operation_id, httpx_mock):
    sse = SSEClient(SSEConfig(base_url=BASE, headers={"X-API-Key": KEY_A}))
    with pytest.raises(ValueError, match="single path segment"):
      sse.connect(operation_id)
    assert httpx_mock.get_requests() == []

  def test_graph_creation_stream_is_refused(self, httpx_mock):
    graphs = GraphClient({"base_url": BASE, "token": KEY_A})
    with pytest.raises(ValueError, match="single path segment"):
      graphs._wait_with_sse("../../v1/user", 5, None)
    assert httpx_mock.get_requests() == []

  def test_a_base_url_with_a_path_keeps_it(self):
    from robosystems_client.clients.sse_client import _stream_url

    assert _stream_url("https://host/api/", "op_1") == (
      "https://host/api/v1/operations/op_1/stream"
    )


@pytest.mark.unit
class TestCredentialsStayPut:
  def test_one_config_seeds_two_tenants(self):
    shared = RoboSystemsClientConfig(base_url=BASE)
    tenant_a = AuthenticatedClients(KEY_A, shared)
    tenant_b = AuthenticatedClients(KEY_B, shared)

    assert resolve_auth_headers(tenant_a.query.config)["X-API-Key"] == KEY_A
    assert resolve_auth_headers(tenant_a.operator.config)["X-API-Key"] == KEY_A
    assert resolve_auth_headers(tenant_b.query.config)["X-API-Key"] == KEY_B
    assert shared.headers is None

  def test_the_callers_headers_are_left_alone(self):
    headers = {"X-Trace": "1"}
    AuthenticatedClients(KEY_A, RoboSystemsClientConfig(base_url=BASE, headers=headers))
    assert headers == {"X-Trace": "1"}

  def test_a_cookie_session_reaches_the_facades(self):
    clients = CookieAuthClients({"auth-token": "eyJ.header.sig"}, base_url=BASE)
    sent = resolve_auth_headers(clients.ledger.config)
    assert sent["Authorization"] == "Bearer eyJ.header.sig"

  @pytest.mark.parametrize("name", ["x-api-key", "X-API-KEY", "X-Api-Key"])
  def test_a_key_header_in_any_case_is_found(self, name):
    clients = RoboSystemsClients(
      RoboSystemsClientConfig(base_url=BASE, headers={name: KEY_A})
    )
    assert clients.config["token"] == KEY_A

  def test_a_custom_stream_carries_the_providers_credential(self):
    clients = RoboSystemsClients(
      RoboSystemsClientConfig(base_url=BASE, token_provider=lambda: KEY_B)
    )
    sse = clients.create_sse_client()
    assert sse.config.headers == {"X-API-Key": KEY_B}


@pytest.mark.unit
class TestNoCredentialInRepr:
  def test_config(self):
    config = RoboSystemsClientConfig(
      headers={"X-API-Key": KEY_A}, token_provider=lambda: KEY_A
    )
    assert KEY_A not in repr(config)

  def test_stream_config(self):
    assert KEY_A not in repr(SSEConfig(base_url=BASE, headers={"X-API-Key": KEY_A}))

  def test_generated_clients(self):
    authed = AuthenticatedClient(
      base_url=BASE, token=KEY_A, headers={"X-API-Key": KEY_A}
    )
    plain = Client(base_url=BASE, headers={"X-API-Key": KEY_A}, cookies={"s": KEY_A})
    assert KEY_A not in repr(authed)
    assert KEY_A not in repr(plain)
