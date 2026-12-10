from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.adjust_report_request import AdjustReportRequest
from ...models.error_response import ErrorResponse
from ...models.operation_envelope_adjust_report_response import (
  OperationEnvelopeAdjustReportResponse,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
  graph_id: str,
  *,
  body: AdjustReportRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> dict[str, Any]:
  headers: dict[str, Any] = {}
  if not isinstance(idempotency_key, Unset):
    headers["Idempotency-Key"] = idempotency_key

  _kwargs: dict[str, Any] = {
    "method": "post",
    "url": "/extensions/roboinvestor/{graph_id}/operations/adjust-report".format(
      graph_id=quote(str(graph_id), safe=""),
    ),
  }

  _kwargs["json"] = body.to_dict()

  headers["Content-Type"] = "application/json"

  _kwargs["headers"] = headers
  return _kwargs


def _parse_response(
  *, client: AuthenticatedClient | Client, response: httpx.Response
) -> ErrorResponse | OperationEnvelopeAdjustReportResponse | None:
  if response.status_code == 200:
    response_200 = OperationEnvelopeAdjustReportResponse.from_dict(response.json())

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
) -> Response[ErrorResponse | OperationEnvelopeAdjustReportResponse]:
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
  body: AdjustReportRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> Response[ErrorResponse | OperationEnvelopeAdjustReportResponse]:
  """Adjust Report

   Record an analyst's adjustment on one line of a standardized report: an amount, a reason and a
  category, for that company and period. Nothing reported or standardized is changed. The adjusted
  values (the line, and each total above it in its own statement) are kept in the framework's adjusted
  view, and the framework's metrics are computed over that view in the same call, so each metric is
  returned twice: reported and adjusted. An adjustment carries no tax effect and nothing to another
  statement. `supersedes` replaces an earlier adjustment, or withdraws it when no new one is given;
  the earlier one stays in the period's register. `accept` records that the caller has read a standing
  adjustment and accepts it, for one an AI operator proposed (`suggested_by`); an adjustment moves the
  adjusted values from the moment it is recorded, and acceptance says who stands behind it. An
  adjustment belongs to the company and the period: standardizing the report again applies it to the
  new values, and one that no longer moves anything is named. With none of these, the call returns
  what stands and writes nothing.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (AdjustReportRequest): CQRS body for `POST /operations/adjust-report`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ErrorResponse | OperationEnvelopeAdjustReportResponse]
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
  body: AdjustReportRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> ErrorResponse | OperationEnvelopeAdjustReportResponse | None:
  """Adjust Report

   Record an analyst's adjustment on one line of a standardized report: an amount, a reason and a
  category, for that company and period. Nothing reported or standardized is changed. The adjusted
  values (the line, and each total above it in its own statement) are kept in the framework's adjusted
  view, and the framework's metrics are computed over that view in the same call, so each metric is
  returned twice: reported and adjusted. An adjustment carries no tax effect and nothing to another
  statement. `supersedes` replaces an earlier adjustment, or withdraws it when no new one is given;
  the earlier one stays in the period's register. `accept` records that the caller has read a standing
  adjustment and accepts it, for one an AI operator proposed (`suggested_by`); an adjustment moves the
  adjusted values from the moment it is recorded, and acceptance says who stands behind it. An
  adjustment belongs to the company and the period: standardizing the report again applies it to the
  new values, and one that no longer moves anything is named. With none of these, the call returns
  what stands and writes nothing.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (AdjustReportRequest): CQRS body for `POST /operations/adjust-report`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ErrorResponse | OperationEnvelopeAdjustReportResponse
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
  body: AdjustReportRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> Response[ErrorResponse | OperationEnvelopeAdjustReportResponse]:
  """Adjust Report

   Record an analyst's adjustment on one line of a standardized report: an amount, a reason and a
  category, for that company and period. Nothing reported or standardized is changed. The adjusted
  values (the line, and each total above it in its own statement) are kept in the framework's adjusted
  view, and the framework's metrics are computed over that view in the same call, so each metric is
  returned twice: reported and adjusted. An adjustment carries no tax effect and nothing to another
  statement. `supersedes` replaces an earlier adjustment, or withdraws it when no new one is given;
  the earlier one stays in the period's register. `accept` records that the caller has read a standing
  adjustment and accepts it, for one an AI operator proposed (`suggested_by`); an adjustment moves the
  adjusted values from the moment it is recorded, and acceptance says who stands behind it. An
  adjustment belongs to the company and the period: standardizing the report again applies it to the
  new values, and one that no longer moves anything is named. With none of these, the call returns
  what stands and writes nothing.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (AdjustReportRequest): CQRS body for `POST /operations/adjust-report`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ErrorResponse | OperationEnvelopeAdjustReportResponse]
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
  body: AdjustReportRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> ErrorResponse | OperationEnvelopeAdjustReportResponse | None:
  """Adjust Report

   Record an analyst's adjustment on one line of a standardized report: an amount, a reason and a
  category, for that company and period. Nothing reported or standardized is changed. The adjusted
  values (the line, and each total above it in its own statement) are kept in the framework's adjusted
  view, and the framework's metrics are computed over that view in the same call, so each metric is
  returned twice: reported and adjusted. An adjustment carries no tax effect and nothing to another
  statement. `supersedes` replaces an earlier adjustment, or withdraws it when no new one is given;
  the earlier one stays in the period's register. `accept` records that the caller has read a standing
  adjustment and accepts it, for one an AI operator proposed (`suggested_by`); an adjustment moves the
  adjusted values from the moment it is recorded, and acceptance says who stands behind it. An
  adjustment belongs to the company and the period: standardizing the report again applies it to the
  new values, and one that no longer moves anything is named. With none of these, the call returns
  what stands and writes nothing.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (AdjustReportRequest): CQRS body for `POST /operations/adjust-report`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ErrorResponse | OperationEnvelopeAdjustReportResponse
  """

  return (
    await asyncio_detailed(
      graph_id=graph_id,
      client=client,
      body=body,
      idempotency_key=idempotency_key,
    )
  ).parsed
