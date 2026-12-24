from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error_response import ErrorResponse
from ...models.operator_request import OperatorRequest
from ...models.operator_response import OperatorResponse
from ...models.response_mode import ResponseMode
from ...types import UNSET, Response, Unset


def _get_kwargs(
  graph_id: str,
  *,
  body: OperatorRequest,
  mode: None | ResponseMode | Unset = UNSET,
) -> dict[str, Any]:
  headers: dict[str, Any] = {}

  params: dict[str, Any] = {}

  json_mode: None | str | Unset
  if isinstance(mode, Unset):
    json_mode = UNSET
  elif isinstance(mode, ResponseMode):
    json_mode = mode.value
  else:
    json_mode = mode
  params["mode"] = json_mode

  params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

  _kwargs: dict[str, Any] = {
    "method": "post",
    "url": "/v1/graphs/{graph_id}/operator".format(
      graph_id=quote(str(graph_id), safe=""),
    ),
    "params": params,
  }

  _kwargs["json"] = body.to_dict()

  headers["Content-Type"] = "application/json"

  _kwargs["headers"] = headers
  return _kwargs


def _parse_response(
  *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Any | ErrorResponse | OperatorResponse | None:
  if response.status_code == 200:
    response_200 = OperatorResponse.from_dict(response.json())

    return response_200

  if response.status_code == 202:
    response_202 = cast(Any, None)
    return response_202

  if response.status_code == 400:
    response_400 = ErrorResponse.from_dict(response.json())

    return response_400

  if response.status_code == 401:
    response_401 = ErrorResponse.from_dict(response.json())

    return response_401

  if response.status_code == 402:
    response_402 = cast(Any, None)
    return response_402

  if response.status_code == 403:
    response_403 = ErrorResponse.from_dict(response.json())

    return response_403

  if response.status_code == 404:
    response_404 = ErrorResponse.from_dict(response.json())

    return response_404

  if response.status_code == 422:
    response_422 = ErrorResponse.from_dict(response.json())

    return response_422

  if response.status_code == 429:
    response_429 = ErrorResponse.from_dict(response.json())

    return response_429

  if response.status_code == 500:
    response_500 = ErrorResponse.from_dict(response.json())

    return response_500

  if client.raise_on_unexpected_status:
    raise errors.UnexpectedStatus(response.status_code, response.content)
  else:
    return None


def _build_response(
  *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[Any | ErrorResponse | OperatorResponse]:
  return Response(
    status_code=HTTPStatus(response.status_code),
    content=response.content,
    headers=response.headers,
    parsed=_parse_response(client=client, response=response),
  )


def sync_detailed(
  graph_id: str,
  *,
  client: AuthenticatedClient,
  body: OperatorRequest,
  mode: None | ResponseMode | Unset = UNSET,
) -> Response[Any | ErrorResponse | OperatorResponse]:
  """Auto-select Operator for Query

   Routes to the best operator for your query. Operators: `analyst` (answers natural-language questions
  over the graph — curated financial reads, documents, memory, and read-only Cypher; supports `quick`,
  `standard`, `extended`; `cypher` is accepted as its former name) and `mapping` (automatic Chart of
  Accounts → rs-gaap mapping; roboledger graphs only, `extended` only). `author` makes writes, so it
  is never chosen here: call it by name. `standardize` (roboinvestor graphs only, `extended` only) is
  also called by name: it maps a received report into a framework and takes `report_id` and
  `target_taxonomy_id` in `context`. `report-reader` (roboinvestor graphs only, `extended` only), also
  called by name, reads a stored PDF's statements into a received report and takes `document_id` in
  `context`. Neither stores over a person's work unless told to: see `POST
  /v1/graphs/{graph_id}/operator/{operator_type}`. `GET /v1/graphs/{graph_id}/operator` lists what is
  registered. Credits are consumed by actual token usage, not a fixed price per mode. The run executes
  on the background worker: the default answer is 202 with the operation's `_links` (stream, status,
  cancel); `?mode=sync` waits up to 50s and answers 200 with the result.

  Args:
      graph_id (str):
      mode (None | ResponseMode | Unset): `sync` waits up to 50s for the answer and returns 200
          with it (202 with the operation links if the worker is still busy). Anything else —
          `async`, `stream`, `auto` or unset — queues the run and returns 202; follow
          `_links.stream` for progress and the result.
      body (OperatorRequest): Request model for operator interactions.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[Any | ErrorResponse | OperatorResponse]
  """

  kwargs = _get_kwargs(
    graph_id=graph_id,
    body=body,
    mode=mode,
  )

  response = client.get_httpx_client().request(
    **kwargs,
  )

  return _build_response(client=client, response=response)


def sync(
  graph_id: str,
  *,
  client: AuthenticatedClient,
  body: OperatorRequest,
  mode: None | ResponseMode | Unset = UNSET,
) -> Any | ErrorResponse | OperatorResponse | None:
  """Auto-select Operator for Query

   Routes to the best operator for your query. Operators: `analyst` (answers natural-language questions
  over the graph — curated financial reads, documents, memory, and read-only Cypher; supports `quick`,
  `standard`, `extended`; `cypher` is accepted as its former name) and `mapping` (automatic Chart of
  Accounts → rs-gaap mapping; roboledger graphs only, `extended` only). `author` makes writes, so it
  is never chosen here: call it by name. `standardize` (roboinvestor graphs only, `extended` only) is
  also called by name: it maps a received report into a framework and takes `report_id` and
  `target_taxonomy_id` in `context`. `report-reader` (roboinvestor graphs only, `extended` only), also
  called by name, reads a stored PDF's statements into a received report and takes `document_id` in
  `context`. Neither stores over a person's work unless told to: see `POST
  /v1/graphs/{graph_id}/operator/{operator_type}`. `GET /v1/graphs/{graph_id}/operator` lists what is
  registered. Credits are consumed by actual token usage, not a fixed price per mode. The run executes
  on the background worker: the default answer is 202 with the operation's `_links` (stream, status,
  cancel); `?mode=sync` waits up to 50s and answers 200 with the result.

  Args:
      graph_id (str):
      mode (None | ResponseMode | Unset): `sync` waits up to 50s for the answer and returns 200
          with it (202 with the operation links if the worker is still busy). Anything else —
          `async`, `stream`, `auto` or unset — queues the run and returns 202; follow
          `_links.stream` for progress and the result.
      body (OperatorRequest): Request model for operator interactions.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Any | ErrorResponse | OperatorResponse
  """

  return sync_detailed(
    graph_id=graph_id,
    client=client,
    body=body,
    mode=mode,
  ).parsed


async def asyncio_detailed(
  graph_id: str,
  *,
  client: AuthenticatedClient,
  body: OperatorRequest,
  mode: None | ResponseMode | Unset = UNSET,
) -> Response[Any | ErrorResponse | OperatorResponse]:
  """Auto-select Operator for Query

   Routes to the best operator for your query. Operators: `analyst` (answers natural-language questions
  over the graph — curated financial reads, documents, memory, and read-only Cypher; supports `quick`,
  `standard`, `extended`; `cypher` is accepted as its former name) and `mapping` (automatic Chart of
  Accounts → rs-gaap mapping; roboledger graphs only, `extended` only). `author` makes writes, so it
  is never chosen here: call it by name. `standardize` (roboinvestor graphs only, `extended` only) is
  also called by name: it maps a received report into a framework and takes `report_id` and
  `target_taxonomy_id` in `context`. `report-reader` (roboinvestor graphs only, `extended` only), also
  called by name, reads a stored PDF's statements into a received report and takes `document_id` in
  `context`. Neither stores over a person's work unless told to: see `POST
  /v1/graphs/{graph_id}/operator/{operator_type}`. `GET /v1/graphs/{graph_id}/operator` lists what is
  registered. Credits are consumed by actual token usage, not a fixed price per mode. The run executes
  on the background worker: the default answer is 202 with the operation's `_links` (stream, status,
  cancel); `?mode=sync` waits up to 50s and answers 200 with the result.

  Args:
      graph_id (str):
      mode (None | ResponseMode | Unset): `sync` waits up to 50s for the answer and returns 200
          with it (202 with the operation links if the worker is still busy). Anything else —
          `async`, `stream`, `auto` or unset — queues the run and returns 202; follow
          `_links.stream` for progress and the result.
      body (OperatorRequest): Request model for operator interactions.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[Any | ErrorResponse | OperatorResponse]
  """

  kwargs = _get_kwargs(
    graph_id=graph_id,
    body=body,
    mode=mode,
  )

  response = await client.get_async_httpx_client().request(**kwargs)

  return _build_response(client=client, response=response)


async def asyncio(
  graph_id: str,
  *,
  client: AuthenticatedClient,
  body: OperatorRequest,
  mode: None | ResponseMode | Unset = UNSET,
) -> Any | ErrorResponse | OperatorResponse | None:
  """Auto-select Operator for Query

   Routes to the best operator for your query. Operators: `analyst` (answers natural-language questions
  over the graph — curated financial reads, documents, memory, and read-only Cypher; supports `quick`,
  `standard`, `extended`; `cypher` is accepted as its former name) and `mapping` (automatic Chart of
  Accounts → rs-gaap mapping; roboledger graphs only, `extended` only). `author` makes writes, so it
  is never chosen here: call it by name. `standardize` (roboinvestor graphs only, `extended` only) is
  also called by name: it maps a received report into a framework and takes `report_id` and
  `target_taxonomy_id` in `context`. `report-reader` (roboinvestor graphs only, `extended` only), also
  called by name, reads a stored PDF's statements into a received report and takes `document_id` in
  `context`. Neither stores over a person's work unless told to: see `POST
  /v1/graphs/{graph_id}/operator/{operator_type}`. `GET /v1/graphs/{graph_id}/operator` lists what is
  registered. Credits are consumed by actual token usage, not a fixed price per mode. The run executes
  on the background worker: the default answer is 202 with the operation's `_links` (stream, status,
  cancel); `?mode=sync` waits up to 50s and answers 200 with the result.

  Args:
      graph_id (str):
      mode (None | ResponseMode | Unset): `sync` waits up to 50s for the answer and returns 200
          with it (202 with the operation links if the worker is still busy). Anything else —
          `async`, `stream`, `auto` or unset — queues the run and returns 202; follow
          `_links.stream` for progress and the result.
      body (OperatorRequest): Request model for operator interactions.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Any | ErrorResponse | OperatorResponse
  """

  return (
    await asyncio_detailed(
      graph_id=graph_id,
      client=client,
      body=body,
      mode=mode,
    )
  ).parsed
