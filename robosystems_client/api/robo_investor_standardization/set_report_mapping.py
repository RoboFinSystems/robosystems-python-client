from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error_response import ErrorResponse
from ...models.operation_envelope_report_mapping_response import (
  OperationEnvelopeReportMappingResponse,
)
from ...models.set_report_mapping_request import SetReportMappingRequest
from ...types import UNSET, Response, Unset


def _get_kwargs(
  graph_id: str,
  *,
  body: SetReportMappingRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> dict[str, Any]:
  headers: dict[str, Any] = {}
  if not isinstance(idempotency_key, Unset):
    headers["Idempotency-Key"] = idempotency_key

  _kwargs: dict[str, Any] = {
    "method": "post",
    "url": "/extensions/roboinvestor/{graph_id}/operations/set-report-mapping".format(
      graph_id=quote(str(graph_id), safe=""),
    ),
  }

  _kwargs["json"] = body.to_dict()

  headers["Content-Type"] = "application/json"

  _kwargs["headers"] = headers
  return _kwargs


def _parse_response(
  *, client: AuthenticatedClient | Client, response: httpx.Response
) -> ErrorResponse | OperationEnvelopeReportMappingResponse | None:
  if response.status_code == 200:
    response_200 = OperationEnvelopeReportMappingResponse.from_dict(response.json())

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
) -> Response[ErrorResponse | OperationEnvelopeReportMappingResponse]:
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
  body: SetReportMappingRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> Response[ErrorResponse | OperationEnvelopeReportMappingResponse]:
  """Set Report Mapping

   Store how one company's reported lines map into a framework the fund loaded as a taxonomy block of
  its own (`create-taxonomy-block`). Each rule fills one framework line from the as-reported lines
  named, each with a sign; their sum becomes one fact. A reported line feeds one framework line only.
  A framework line with no terms says why: the company has none, or states it somewhere not read yet.
  `ties` name the totals the company reported that the framework also computes, which must agree.
  Setting a mapping again replaces the company's earlier one for the framework and counts its version
  up; the new version has a new `mapping_id` and the earlier id no longer names a mapping. A version
  is a draft until a person reviews it (`review-report-mapping`). The result names the mapping
  replaced, whether it had been reviewed and the standardized reports made through it (`replaced`).
  Set `replace_reviewed` to false to have the call refused with HTTP 409 when the earlier mapping has
  been reviewed, with that mapping named and nothing changed.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (SetReportMappingRequest): CQRS body for `POST /operations/set-report-mapping`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ErrorResponse | OperationEnvelopeReportMappingResponse]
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
  body: SetReportMappingRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> ErrorResponse | OperationEnvelopeReportMappingResponse | None:
  """Set Report Mapping

   Store how one company's reported lines map into a framework the fund loaded as a taxonomy block of
  its own (`create-taxonomy-block`). Each rule fills one framework line from the as-reported lines
  named, each with a sign; their sum becomes one fact. A reported line feeds one framework line only.
  A framework line with no terms says why: the company has none, or states it somewhere not read yet.
  `ties` name the totals the company reported that the framework also computes, which must agree.
  Setting a mapping again replaces the company's earlier one for the framework and counts its version
  up; the new version has a new `mapping_id` and the earlier id no longer names a mapping. A version
  is a draft until a person reviews it (`review-report-mapping`). The result names the mapping
  replaced, whether it had been reviewed and the standardized reports made through it (`replaced`).
  Set `replace_reviewed` to false to have the call refused with HTTP 409 when the earlier mapping has
  been reviewed, with that mapping named and nothing changed.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (SetReportMappingRequest): CQRS body for `POST /operations/set-report-mapping`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ErrorResponse | OperationEnvelopeReportMappingResponse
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
  body: SetReportMappingRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> Response[ErrorResponse | OperationEnvelopeReportMappingResponse]:
  """Set Report Mapping

   Store how one company's reported lines map into a framework the fund loaded as a taxonomy block of
  its own (`create-taxonomy-block`). Each rule fills one framework line from the as-reported lines
  named, each with a sign; their sum becomes one fact. A reported line feeds one framework line only.
  A framework line with no terms says why: the company has none, or states it somewhere not read yet.
  `ties` name the totals the company reported that the framework also computes, which must agree.
  Setting a mapping again replaces the company's earlier one for the framework and counts its version
  up; the new version has a new `mapping_id` and the earlier id no longer names a mapping. A version
  is a draft until a person reviews it (`review-report-mapping`). The result names the mapping
  replaced, whether it had been reviewed and the standardized reports made through it (`replaced`).
  Set `replace_reviewed` to false to have the call refused with HTTP 409 when the earlier mapping has
  been reviewed, with that mapping named and nothing changed.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (SetReportMappingRequest): CQRS body for `POST /operations/set-report-mapping`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ErrorResponse | OperationEnvelopeReportMappingResponse]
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
  body: SetReportMappingRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> ErrorResponse | OperationEnvelopeReportMappingResponse | None:
  """Set Report Mapping

   Store how one company's reported lines map into a framework the fund loaded as a taxonomy block of
  its own (`create-taxonomy-block`). Each rule fills one framework line from the as-reported lines
  named, each with a sign; their sum becomes one fact. A reported line feeds one framework line only.
  A framework line with no terms says why: the company has none, or states it somewhere not read yet.
  `ties` name the totals the company reported that the framework also computes, which must agree.
  Setting a mapping again replaces the company's earlier one for the framework and counts its version
  up; the new version has a new `mapping_id` and the earlier id no longer names a mapping. A version
  is a draft until a person reviews it (`review-report-mapping`). The result names the mapping
  replaced, whether it had been reviewed and the standardized reports made through it (`replaced`).
  Set `replace_reviewed` to false to have the call refused with HTTP 409 when the earlier mapping has
  been reviewed, with that mapping named and nothing changed.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (SetReportMappingRequest): CQRS body for `POST /operations/set-report-mapping`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ErrorResponse | OperationEnvelopeReportMappingResponse
  """

  return (
    await asyncio_detailed(
      graph_id=graph_id,
      client=client,
      body=body,
      idempotency_key=idempotency_key,
    )
  ).parsed
