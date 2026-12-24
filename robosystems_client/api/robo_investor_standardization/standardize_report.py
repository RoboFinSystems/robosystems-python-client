from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error_response import ErrorResponse
from ...models.operation_envelope_standardize_report_response import (
  OperationEnvelopeStandardizeReportResponse,
)
from ...models.standardize_report_request import StandardizeReportRequest
from ...types import UNSET, Response, Unset


def _get_kwargs(
  graph_id: str,
  *,
  body: StandardizeReportRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> dict[str, Any]:
  headers: dict[str, Any] = {}
  if not isinstance(idempotency_key, Unset):
    headers["Idempotency-Key"] = idempotency_key

  _kwargs: dict[str, Any] = {
    "method": "post",
    "url": "/extensions/roboinvestor/{graph_id}/operations/standardize-report".format(
      graph_id=quote(str(graph_id), safe=""),
    ),
  }

  _kwargs["json"] = body.to_dict()

  headers["Content-Type"] = "application/json"

  _kwargs["headers"] = headers
  return _kwargs


def _parse_response(
  *, client: AuthenticatedClient | Client, response: httpx.Response
) -> ErrorResponse | OperationEnvelopeStandardizeReportResponse | None:
  if response.status_code == 200:
    response_200 = OperationEnvelopeStandardizeReportResponse.from_dict(response.json())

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
) -> Response[ErrorResponse | OperationEnvelopeStandardizeReportResponse]:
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
  body: StandardizeReportRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> Response[ErrorResponse | OperationEnvelopeStandardizeReportResponse]:
  """Standardize Report

   Project a received report through its company's mapping into the framework. A framework line is the
  signed sum of the reported lines mapped to it; a framework total is computed from the framework's
  own calculation arcs. Checked before anything is stored: no reported line is counted inside another
  the framework adds to it, the framework's identities hold, each total the company reported ties to
  the one computed, and every value on the face of the report is accounted for or listed. The face is
  the report's primary statements, known by their type or, in a filing, by their titles; where none is
  found a warning says the first and last of these were not checked. A check allows the rounding the
  report's own values state. In a statement the period does not state, a line with no reported value
  is not available, never zero. A result that passes is stored as a second report on the company, in
  the framework's names, each fact naming the received facts it was made from. The framework's metrics
  are computed over the stored values in the same call, for each period stored, and returned; a dry
  run stores nothing and returns none. The company keeps one standardized report for a period and
  framework: a store replaces the earlier one and names it in `replaced`, with the mapping version it
  was made through and whether that version has been reviewed, before or after the report was made; a
  dry run names what a store would replace. Set `replace_reviewed` to false to have the call refused
  with HTTP 409 when that earlier report was made through a reviewed mapping, with the report named
  and nothing changed.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (StandardizeReportRequest): CQRS body for `POST /operations/standardize-report`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ErrorResponse | OperationEnvelopeStandardizeReportResponse]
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
  body: StandardizeReportRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> ErrorResponse | OperationEnvelopeStandardizeReportResponse | None:
  """Standardize Report

   Project a received report through its company's mapping into the framework. A framework line is the
  signed sum of the reported lines mapped to it; a framework total is computed from the framework's
  own calculation arcs. Checked before anything is stored: no reported line is counted inside another
  the framework adds to it, the framework's identities hold, each total the company reported ties to
  the one computed, and every value on the face of the report is accounted for or listed. The face is
  the report's primary statements, known by their type or, in a filing, by their titles; where none is
  found a warning says the first and last of these were not checked. A check allows the rounding the
  report's own values state. In a statement the period does not state, a line with no reported value
  is not available, never zero. A result that passes is stored as a second report on the company, in
  the framework's names, each fact naming the received facts it was made from. The framework's metrics
  are computed over the stored values in the same call, for each period stored, and returned; a dry
  run stores nothing and returns none. The company keeps one standardized report for a period and
  framework: a store replaces the earlier one and names it in `replaced`, with the mapping version it
  was made through and whether that version has been reviewed, before or after the report was made; a
  dry run names what a store would replace. Set `replace_reviewed` to false to have the call refused
  with HTTP 409 when that earlier report was made through a reviewed mapping, with the report named
  and nothing changed.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (StandardizeReportRequest): CQRS body for `POST /operations/standardize-report`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ErrorResponse | OperationEnvelopeStandardizeReportResponse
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
  body: StandardizeReportRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> Response[ErrorResponse | OperationEnvelopeStandardizeReportResponse]:
  """Standardize Report

   Project a received report through its company's mapping into the framework. A framework line is the
  signed sum of the reported lines mapped to it; a framework total is computed from the framework's
  own calculation arcs. Checked before anything is stored: no reported line is counted inside another
  the framework adds to it, the framework's identities hold, each total the company reported ties to
  the one computed, and every value on the face of the report is accounted for or listed. The face is
  the report's primary statements, known by their type or, in a filing, by their titles; where none is
  found a warning says the first and last of these were not checked. A check allows the rounding the
  report's own values state. In a statement the period does not state, a line with no reported value
  is not available, never zero. A result that passes is stored as a second report on the company, in
  the framework's names, each fact naming the received facts it was made from. The framework's metrics
  are computed over the stored values in the same call, for each period stored, and returned; a dry
  run stores nothing and returns none. The company keeps one standardized report for a period and
  framework: a store replaces the earlier one and names it in `replaced`, with the mapping version it
  was made through and whether that version has been reviewed, before or after the report was made; a
  dry run names what a store would replace. Set `replace_reviewed` to false to have the call refused
  with HTTP 409 when that earlier report was made through a reviewed mapping, with the report named
  and nothing changed.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (StandardizeReportRequest): CQRS body for `POST /operations/standardize-report`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ErrorResponse | OperationEnvelopeStandardizeReportResponse]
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
  body: StandardizeReportRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> ErrorResponse | OperationEnvelopeStandardizeReportResponse | None:
  """Standardize Report

   Project a received report through its company's mapping into the framework. A framework line is the
  signed sum of the reported lines mapped to it; a framework total is computed from the framework's
  own calculation arcs. Checked before anything is stored: no reported line is counted inside another
  the framework adds to it, the framework's identities hold, each total the company reported ties to
  the one computed, and every value on the face of the report is accounted for or listed. The face is
  the report's primary statements, known by their type or, in a filing, by their titles; where none is
  found a warning says the first and last of these were not checked. A check allows the rounding the
  report's own values state. In a statement the period does not state, a line with no reported value
  is not available, never zero. A result that passes is stored as a second report on the company, in
  the framework's names, each fact naming the received facts it was made from. The framework's metrics
  are computed over the stored values in the same call, for each period stored, and returned; a dry
  run stores nothing and returns none. The company keeps one standardized report for a period and
  framework: a store replaces the earlier one and names it in `replaced`, with the mapping version it
  was made through and whether that version has been reviewed, before or after the report was made; a
  dry run names what a store would replace. Set `replace_reviewed` to false to have the call refused
  with HTTP 409 when that earlier report was made through a reviewed mapping, with the report named
  and nothing changed.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (StandardizeReportRequest): CQRS body for `POST /operations/standardize-report`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ErrorResponse | OperationEnvelopeStandardizeReportResponse
  """

  return (
    await asyncio_detailed(
      graph_id=graph_id,
      client=client,
      body=body,
      idempotency_key=idempotency_key,
    )
  ).parsed
