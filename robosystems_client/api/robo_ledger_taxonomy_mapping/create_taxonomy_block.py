from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.create_taxonomy_block_request import CreateTaxonomyBlockRequest
from ...models.error_response import ErrorResponse
from ...models.operation_envelope_taxonomy_block_envelope import (
  OperationEnvelopeTaxonomyBlockEnvelope,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
  graph_id: str,
  *,
  body: CreateTaxonomyBlockRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> dict[str, Any]:
  headers: dict[str, Any] = {}
  if not isinstance(idempotency_key, Unset):
    headers["Idempotency-Key"] = idempotency_key

  _kwargs: dict[str, Any] = {
    "method": "post",
    "url": "/extensions/roboledger/{graph_id}/operations/create-taxonomy-block".format(
      graph_id=quote(str(graph_id), safe=""),
    ),
  }

  _kwargs["json"] = body.to_dict()

  headers["Content-Type"] = "application/json"

  _kwargs["headers"] = headers
  return _kwargs


def _parse_response(
  *, client: AuthenticatedClient | Client, response: httpx.Response
) -> ErrorResponse | OperationEnvelopeTaxonomyBlockEnvelope | None:
  if response.status_code == 200:
    response_200 = OperationEnvelopeTaxonomyBlockEnvelope.from_dict(response.json())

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
) -> Response[ErrorResponse | OperationEnvelopeTaxonomyBlockEnvelope]:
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
  body: CreateTaxonomyBlockRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> Response[ErrorResponse | OperationEnvelopeTaxonomyBlockEnvelope]:
  """Create Taxonomy Block

   Create a taxonomy block atomically: one envelope carrying the taxonomy row plus its structures,
  elements, associations, and rules. Dispatches by `taxonomy_type` — `chart_of_accounts` (declarative
  tenant CoA), `reporting_extension`, and `custom_ontology` are supported; `reporting_standard` is
  library-origin (501). `reporting_extension` / `custom_ontology` authoring may be disabled per
  environment (TAXONOMY_AUTHORING_ENABLED) — disabled surfaces 403. A graph that holds an investor's
  books and no ledger may always author a `custom_ontology`: that is the investor's own framework. A
  `reporting_extension` structure with `extends_network` adds rows to the entity's balance sheet,
  income statement, cash flow or equity statement: its arcs layer onto that Reporting Style network,
  anchored and checked when authored (refused with a reason, 422). Prefer an rs-gaap concept for a row
  — any library concept may be named, including ones not yet in this graph — and give a tenant concept
  a `parent_ref` to the rs-gaap concept it refines. NOT the path for a functional close schedule: a
  structure with block_type='schedule' here is a bare ontology row with none of the schedule machinery
  (per-period facts, schedule_entry_due obligations, closing-entry generator). To create a working
  schedule use create-information-block(block_type='schedule').

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (CreateTaxonomyBlockRequest): Request body for the `create-taxonomy-block` operation.

          One envelope per taxonomy instance. `taxonomy_type` discriminates
          which block-type handler the command dispatcher routes to.
          `parent_taxonomy_id` is required for `reporting_extension` (which
          extends a library taxonomy) and ignored otherwise.

          The library path (seeding `reporting_standard` rows) does NOT flow
          through this envelope; library content is not tenant-writable here.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ErrorResponse | OperationEnvelopeTaxonomyBlockEnvelope]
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
  body: CreateTaxonomyBlockRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> ErrorResponse | OperationEnvelopeTaxonomyBlockEnvelope | None:
  """Create Taxonomy Block

   Create a taxonomy block atomically: one envelope carrying the taxonomy row plus its structures,
  elements, associations, and rules. Dispatches by `taxonomy_type` — `chart_of_accounts` (declarative
  tenant CoA), `reporting_extension`, and `custom_ontology` are supported; `reporting_standard` is
  library-origin (501). `reporting_extension` / `custom_ontology` authoring may be disabled per
  environment (TAXONOMY_AUTHORING_ENABLED) — disabled surfaces 403. A graph that holds an investor's
  books and no ledger may always author a `custom_ontology`: that is the investor's own framework. A
  `reporting_extension` structure with `extends_network` adds rows to the entity's balance sheet,
  income statement, cash flow or equity statement: its arcs layer onto that Reporting Style network,
  anchored and checked when authored (refused with a reason, 422). Prefer an rs-gaap concept for a row
  — any library concept may be named, including ones not yet in this graph — and give a tenant concept
  a `parent_ref` to the rs-gaap concept it refines. NOT the path for a functional close schedule: a
  structure with block_type='schedule' here is a bare ontology row with none of the schedule machinery
  (per-period facts, schedule_entry_due obligations, closing-entry generator). To create a working
  schedule use create-information-block(block_type='schedule').

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (CreateTaxonomyBlockRequest): Request body for the `create-taxonomy-block` operation.

          One envelope per taxonomy instance. `taxonomy_type` discriminates
          which block-type handler the command dispatcher routes to.
          `parent_taxonomy_id` is required for `reporting_extension` (which
          extends a library taxonomy) and ignored otherwise.

          The library path (seeding `reporting_standard` rows) does NOT flow
          through this envelope; library content is not tenant-writable here.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ErrorResponse | OperationEnvelopeTaxonomyBlockEnvelope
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
  body: CreateTaxonomyBlockRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> Response[ErrorResponse | OperationEnvelopeTaxonomyBlockEnvelope]:
  """Create Taxonomy Block

   Create a taxonomy block atomically: one envelope carrying the taxonomy row plus its structures,
  elements, associations, and rules. Dispatches by `taxonomy_type` — `chart_of_accounts` (declarative
  tenant CoA), `reporting_extension`, and `custom_ontology` are supported; `reporting_standard` is
  library-origin (501). `reporting_extension` / `custom_ontology` authoring may be disabled per
  environment (TAXONOMY_AUTHORING_ENABLED) — disabled surfaces 403. A graph that holds an investor's
  books and no ledger may always author a `custom_ontology`: that is the investor's own framework. A
  `reporting_extension` structure with `extends_network` adds rows to the entity's balance sheet,
  income statement, cash flow or equity statement: its arcs layer onto that Reporting Style network,
  anchored and checked when authored (refused with a reason, 422). Prefer an rs-gaap concept for a row
  — any library concept may be named, including ones not yet in this graph — and give a tenant concept
  a `parent_ref` to the rs-gaap concept it refines. NOT the path for a functional close schedule: a
  structure with block_type='schedule' here is a bare ontology row with none of the schedule machinery
  (per-period facts, schedule_entry_due obligations, closing-entry generator). To create a working
  schedule use create-information-block(block_type='schedule').

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (CreateTaxonomyBlockRequest): Request body for the `create-taxonomy-block` operation.

          One envelope per taxonomy instance. `taxonomy_type` discriminates
          which block-type handler the command dispatcher routes to.
          `parent_taxonomy_id` is required for `reporting_extension` (which
          extends a library taxonomy) and ignored otherwise.

          The library path (seeding `reporting_standard` rows) does NOT flow
          through this envelope; library content is not tenant-writable here.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ErrorResponse | OperationEnvelopeTaxonomyBlockEnvelope]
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
  body: CreateTaxonomyBlockRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> ErrorResponse | OperationEnvelopeTaxonomyBlockEnvelope | None:
  """Create Taxonomy Block

   Create a taxonomy block atomically: one envelope carrying the taxonomy row plus its structures,
  elements, associations, and rules. Dispatches by `taxonomy_type` — `chart_of_accounts` (declarative
  tenant CoA), `reporting_extension`, and `custom_ontology` are supported; `reporting_standard` is
  library-origin (501). `reporting_extension` / `custom_ontology` authoring may be disabled per
  environment (TAXONOMY_AUTHORING_ENABLED) — disabled surfaces 403. A graph that holds an investor's
  books and no ledger may always author a `custom_ontology`: that is the investor's own framework. A
  `reporting_extension` structure with `extends_network` adds rows to the entity's balance sheet,
  income statement, cash flow or equity statement: its arcs layer onto that Reporting Style network,
  anchored and checked when authored (refused with a reason, 422). Prefer an rs-gaap concept for a row
  — any library concept may be named, including ones not yet in this graph — and give a tenant concept
  a `parent_ref` to the rs-gaap concept it refines. NOT the path for a functional close schedule: a
  structure with block_type='schedule' here is a bare ontology row with none of the schedule machinery
  (per-period facts, schedule_entry_due obligations, closing-entry generator). To create a working
  schedule use create-information-block(block_type='schedule').

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (CreateTaxonomyBlockRequest): Request body for the `create-taxonomy-block` operation.

          One envelope per taxonomy instance. `taxonomy_type` discriminates
          which block-type handler the command dispatcher routes to.
          `parent_taxonomy_id` is required for `reporting_extension` (which
          extends a library taxonomy) and ignored otherwise.

          The library path (seeding `reporting_standard` rows) does NOT flow
          through this envelope; library content is not tenant-writable here.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ErrorResponse | OperationEnvelopeTaxonomyBlockEnvelope
  """

  return (
    await asyncio_detailed(
      graph_id=graph_id,
      client=client,
      body=body,
      idempotency_key=idempotency_key,
    )
  ).parsed
