from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error_response import ErrorResponse
from ...models.operation_envelope import OperationEnvelope
from ...models.run_subgraph_import_op import RunSubgraphImportOp
from ...types import UNSET, Response, Unset


def _get_kwargs(
  graph_id: str,
  *,
  body: RunSubgraphImportOp,
  idempotency_key: None | str | Unset = UNSET,
) -> dict[str, Any]:
  headers: dict[str, Any] = {}
  if not isinstance(idempotency_key, Unset):
    headers["Idempotency-Key"] = idempotency_key

  _kwargs: dict[str, Any] = {
    "method": "post",
    "url": "/v1/graphs/{graph_id}/operations/run-subgraph-import".format(
      graph_id=quote(str(graph_id), safe=""),
    ),
  }

  _kwargs["json"] = body.to_dict()

  headers["Content-Type"] = "application/json"

  _kwargs["headers"] = headers
  return _kwargs


def _parse_response(
  *, client: AuthenticatedClient | Client, response: httpx.Response
) -> ErrorResponse | OperationEnvelope | None:
  if response.status_code == 200:
    response_200 = OperationEnvelope.from_dict(response.json())

    return response_200

  if response.status_code == 400:
    response_400 = ErrorResponse.from_dict(response.json())

    return response_400

  if response.status_code == 401:
    response_401 = ErrorResponse.from_dict(response.json())

    return response_401

  if response.status_code == 403:
    response_403 = ErrorResponse.from_dict(response.json())

    return response_403

  if response.status_code == 404:
    response_404 = ErrorResponse.from_dict(response.json())

    return response_404

  if response.status_code == 409:
    response_409 = ErrorResponse.from_dict(response.json())

    return response_409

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
) -> Response[ErrorResponse | OperationEnvelope]:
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
  body: RunSubgraphImportOp,
  idempotency_key: None | str | Unset = UNSET,
) -> Response[ErrorResponse | OperationEnvelope]:
  """Run a Subgraph Import

   Subgraphs only: refused with 403 on a main graph. Appends each file uploaded for a `create-subgraph-
  import` to its table in the subgraph, node tables before relationship tables. Rows are added, never
  replaced: a node whose `identifier` is already present is skipped, and so is a relationship between
  two nodes that already have one in that table, so repeating a table is safe. Each table's result has
  a `status` (`imported`, `not_uploaded`, `no_such_table` or `failed`) and `rows_ingested`, plus
  `values_nulled` and a `warning` when values could not be read as their column's type and were stored
  as empty. The call stops between tables after about 20 seconds; while `done` is false, call again
  with `tables` set to `remaining`. Returns 409 while another import or materialization of the
  subgraph is running.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (RunSubgraphImportOp): Body for run-subgraph-import (copy the uploaded files into
          their tables).

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ErrorResponse | OperationEnvelope]
  """

  kwargs = _get_kwargs(
    graph_id=graph_id,
    body=body,
    idempotency_key=idempotency_key,
  )

  response = client.get_httpx_client().request(
    **kwargs,
  )

  return _build_response(client=client, response=response)


def sync(
  graph_id: str,
  *,
  client: AuthenticatedClient,
  body: RunSubgraphImportOp,
  idempotency_key: None | str | Unset = UNSET,
) -> ErrorResponse | OperationEnvelope | None:
  """Run a Subgraph Import

   Subgraphs only: refused with 403 on a main graph. Appends each file uploaded for a `create-subgraph-
  import` to its table in the subgraph, node tables before relationship tables. Rows are added, never
  replaced: a node whose `identifier` is already present is skipped, and so is a relationship between
  two nodes that already have one in that table, so repeating a table is safe. Each table's result has
  a `status` (`imported`, `not_uploaded`, `no_such_table` or `failed`) and `rows_ingested`, plus
  `values_nulled` and a `warning` when values could not be read as their column's type and were stored
  as empty. The call stops between tables after about 20 seconds; while `done` is false, call again
  with `tables` set to `remaining`. Returns 409 while another import or materialization of the
  subgraph is running.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (RunSubgraphImportOp): Body for run-subgraph-import (copy the uploaded files into
          their tables).

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ErrorResponse | OperationEnvelope
  """

  return sync_detailed(
    graph_id=graph_id,
    client=client,
    body=body,
    idempotency_key=idempotency_key,
  ).parsed


async def asyncio_detailed(
  graph_id: str,
  *,
  client: AuthenticatedClient,
  body: RunSubgraphImportOp,
  idempotency_key: None | str | Unset = UNSET,
) -> Response[ErrorResponse | OperationEnvelope]:
  """Run a Subgraph Import

   Subgraphs only: refused with 403 on a main graph. Appends each file uploaded for a `create-subgraph-
  import` to its table in the subgraph, node tables before relationship tables. Rows are added, never
  replaced: a node whose `identifier` is already present is skipped, and so is a relationship between
  two nodes that already have one in that table, so repeating a table is safe. Each table's result has
  a `status` (`imported`, `not_uploaded`, `no_such_table` or `failed`) and `rows_ingested`, plus
  `values_nulled` and a `warning` when values could not be read as their column's type and were stored
  as empty. The call stops between tables after about 20 seconds; while `done` is false, call again
  with `tables` set to `remaining`. Returns 409 while another import or materialization of the
  subgraph is running.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (RunSubgraphImportOp): Body for run-subgraph-import (copy the uploaded files into
          their tables).

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ErrorResponse | OperationEnvelope]
  """

  kwargs = _get_kwargs(
    graph_id=graph_id,
    body=body,
    idempotency_key=idempotency_key,
  )

  response = await client.get_async_httpx_client().request(**kwargs)

  return _build_response(client=client, response=response)


async def asyncio(
  graph_id: str,
  *,
  client: AuthenticatedClient,
  body: RunSubgraphImportOp,
  idempotency_key: None | str | Unset = UNSET,
) -> ErrorResponse | OperationEnvelope | None:
  """Run a Subgraph Import

   Subgraphs only: refused with 403 on a main graph. Appends each file uploaded for a `create-subgraph-
  import` to its table in the subgraph, node tables before relationship tables. Rows are added, never
  replaced: a node whose `identifier` is already present is skipped, and so is a relationship between
  two nodes that already have one in that table, so repeating a table is safe. Each table's result has
  a `status` (`imported`, `not_uploaded`, `no_such_table` or `failed`) and `rows_ingested`, plus
  `values_nulled` and a `warning` when values could not be read as their column's type and were stored
  as empty. The call stops between tables after about 20 seconds; while `done` is false, call again
  with `tables` set to `remaining`. Returns 409 while another import or materialization of the
  subgraph is running.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (RunSubgraphImportOp): Body for run-subgraph-import (copy the uploaded files into
          their tables).

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ErrorResponse | OperationEnvelope
  """

  return (
    await asyncio_detailed(
      graph_id=graph_id,
      client=client,
      body=body,
      idempotency_key=idempotency_key,
    )
  ).parsed
