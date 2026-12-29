from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error_response import ErrorResponse
from ...models.operation_envelope_taxonomy_block_envelope import (
  OperationEnvelopeTaxonomyBlockEnvelope,
)
from ...models.update_taxonomy_block_request import UpdateTaxonomyBlockRequest
from ...types import UNSET, Response, Unset


def _get_kwargs(
  graph_id: str,
  *,
  body: UpdateTaxonomyBlockRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> dict[str, Any]:
  headers: dict[str, Any] = {}
  if not isinstance(idempotency_key, Unset):
    headers["Idempotency-Key"] = idempotency_key

  _kwargs: dict[str, Any] = {
    "method": "post",
    "url": "/extensions/roboledger/{graph_id}/operations/update-taxonomy-block".format(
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
  body: UpdateTaxonomyBlockRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> Response[ErrorResponse | OperationEnvelopeTaxonomyBlockEnvelope]:
  """Update Taxonomy Block

   Incrementally mutate a taxonomy block via typed delta lists (elements/structures/associations/rules
  to add, update, remove). Dispatches by the target taxonomy's stored `taxonomy_type`. For a chart of
  accounts: add, rename and reclassify accounts freely; an account with facts or line items is never
  removed — retire it with `elements_to_update[].is_active=false` (history stays, new postings are
  refused, pickers hide it; `true` reactivates). Removal and whole-chart delete work only with no
  activity. Library-origin block types (`reporting_standard`) surface 501. `reporting_extension` /
  `custom_ontology` authoring may be disabled per environment (TAXONOMY_AUTHORING_ENABLED) — disabled
  surfaces 403, except a `custom_ontology` on a graph that holds an investor's books and no ledger.
  Closed months are immutable against curation: a mapping arc added or removed for an account with
  landed history in a closed month, or a `balance_type` / `period_type` / `trait` change on such an
  account, is refused (422, `protected_facts`) naming the months to reopen first. An envelope that
  removes an account's arc and adds one on the same primary statement moves it: a reclassification,
  allowed. The Received Reports vocabulary is refused (422): it holds what received reports brought
  and changes when a report is loaded, replaced or deleted.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (UpdateTaxonomyBlockRequest): Request body for the `update-taxonomy-block` operation.

          Top-level fields (name / description / version) apply to the taxonomy
          row itself. The delta lists mutate atoms incrementally — the validator
          re-runs every create-time check across the projected post-update
          state before anything commits.

          Each list is bounded as the create request's are: 5,000 elements, 100
          structures, 20,000 associations and 500 rules per list. A larger change
          is sent as several updates.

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
  body: UpdateTaxonomyBlockRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> ErrorResponse | OperationEnvelopeTaxonomyBlockEnvelope | None:
  """Update Taxonomy Block

   Incrementally mutate a taxonomy block via typed delta lists (elements/structures/associations/rules
  to add, update, remove). Dispatches by the target taxonomy's stored `taxonomy_type`. For a chart of
  accounts: add, rename and reclassify accounts freely; an account with facts or line items is never
  removed — retire it with `elements_to_update[].is_active=false` (history stays, new postings are
  refused, pickers hide it; `true` reactivates). Removal and whole-chart delete work only with no
  activity. Library-origin block types (`reporting_standard`) surface 501. `reporting_extension` /
  `custom_ontology` authoring may be disabled per environment (TAXONOMY_AUTHORING_ENABLED) — disabled
  surfaces 403, except a `custom_ontology` on a graph that holds an investor's books and no ledger.
  Closed months are immutable against curation: a mapping arc added or removed for an account with
  landed history in a closed month, or a `balance_type` / `period_type` / `trait` change on such an
  account, is refused (422, `protected_facts`) naming the months to reopen first. An envelope that
  removes an account's arc and adds one on the same primary statement moves it: a reclassification,
  allowed. The Received Reports vocabulary is refused (422): it holds what received reports brought
  and changes when a report is loaded, replaced or deleted.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (UpdateTaxonomyBlockRequest): Request body for the `update-taxonomy-block` operation.

          Top-level fields (name / description / version) apply to the taxonomy
          row itself. The delta lists mutate atoms incrementally — the validator
          re-runs every create-time check across the projected post-update
          state before anything commits.

          Each list is bounded as the create request's are: 5,000 elements, 100
          structures, 20,000 associations and 500 rules per list. A larger change
          is sent as several updates.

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
  body: UpdateTaxonomyBlockRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> Response[ErrorResponse | OperationEnvelopeTaxonomyBlockEnvelope]:
  """Update Taxonomy Block

   Incrementally mutate a taxonomy block via typed delta lists (elements/structures/associations/rules
  to add, update, remove). Dispatches by the target taxonomy's stored `taxonomy_type`. For a chart of
  accounts: add, rename and reclassify accounts freely; an account with facts or line items is never
  removed — retire it with `elements_to_update[].is_active=false` (history stays, new postings are
  refused, pickers hide it; `true` reactivates). Removal and whole-chart delete work only with no
  activity. Library-origin block types (`reporting_standard`) surface 501. `reporting_extension` /
  `custom_ontology` authoring may be disabled per environment (TAXONOMY_AUTHORING_ENABLED) — disabled
  surfaces 403, except a `custom_ontology` on a graph that holds an investor's books and no ledger.
  Closed months are immutable against curation: a mapping arc added or removed for an account with
  landed history in a closed month, or a `balance_type` / `period_type` / `trait` change on such an
  account, is refused (422, `protected_facts`) naming the months to reopen first. An envelope that
  removes an account's arc and adds one on the same primary statement moves it: a reclassification,
  allowed. The Received Reports vocabulary is refused (422): it holds what received reports brought
  and changes when a report is loaded, replaced or deleted.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (UpdateTaxonomyBlockRequest): Request body for the `update-taxonomy-block` operation.

          Top-level fields (name / description / version) apply to the taxonomy
          row itself. The delta lists mutate atoms incrementally — the validator
          re-runs every create-time check across the projected post-update
          state before anything commits.

          Each list is bounded as the create request's are: 5,000 elements, 100
          structures, 20,000 associations and 500 rules per list. A larger change
          is sent as several updates.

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
  body: UpdateTaxonomyBlockRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> ErrorResponse | OperationEnvelopeTaxonomyBlockEnvelope | None:
  """Update Taxonomy Block

   Incrementally mutate a taxonomy block via typed delta lists (elements/structures/associations/rules
  to add, update, remove). Dispatches by the target taxonomy's stored `taxonomy_type`. For a chart of
  accounts: add, rename and reclassify accounts freely; an account with facts or line items is never
  removed — retire it with `elements_to_update[].is_active=false` (history stays, new postings are
  refused, pickers hide it; `true` reactivates). Removal and whole-chart delete work only with no
  activity. Library-origin block types (`reporting_standard`) surface 501. `reporting_extension` /
  `custom_ontology` authoring may be disabled per environment (TAXONOMY_AUTHORING_ENABLED) — disabled
  surfaces 403, except a `custom_ontology` on a graph that holds an investor's books and no ledger.
  Closed months are immutable against curation: a mapping arc added or removed for an account with
  landed history in a closed month, or a `balance_type` / `period_type` / `trait` change on such an
  account, is refused (422, `protected_facts`) naming the months to reopen first. An envelope that
  removes an account's arc and adds one on the same primary statement moves it: a reclassification,
  allowed. The Received Reports vocabulary is refused (422): it holds what received reports brought
  and changes when a report is loaded, replaced or deleted.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (UpdateTaxonomyBlockRequest): Request body for the `update-taxonomy-block` operation.

          Top-level fields (name / description / version) apply to the taxonomy
          row itself. The delta lists mutate atoms incrementally — the validator
          re-runs every create-time check across the projected post-update
          state before anything commits.

          Each list is bounded as the create request's are: 5,000 elements, 100
          structures, 20,000 associations and 500 rules per list. A larger change
          is sent as several updates.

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
