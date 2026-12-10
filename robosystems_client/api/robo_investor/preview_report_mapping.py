from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error_response import ErrorResponse
from ...models.operation_envelope_preview_report_mapping_response import (
  OperationEnvelopePreviewReportMappingResponse,
)
from ...models.preview_report_mapping_request import PreviewReportMappingRequest
from ...types import UNSET, Response, Unset


def _get_kwargs(
  graph_id: str,
  *,
  body: PreviewReportMappingRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> dict[str, Any]:
  headers: dict[str, Any] = {}
  if not isinstance(idempotency_key, Unset):
    headers["Idempotency-Key"] = idempotency_key

  _kwargs: dict[str, Any] = {
    "method": "post",
    "url": "/extensions/roboinvestor/{graph_id}/operations/preview-report-mapping".format(
      graph_id=quote(str(graph_id), safe=""),
    ),
  }

  _kwargs["json"] = body.to_dict()

  headers["Content-Type"] = "application/json"

  _kwargs["headers"] = headers
  return _kwargs


def _parse_response(
  *, client: AuthenticatedClient | Client, response: httpx.Response
) -> ErrorResponse | OperationEnvelopePreviewReportMappingResponse | None:
  if response.status_code == 200:
    response_200 = OperationEnvelopePreviewReportMappingResponse.from_dict(
      response.json()
    )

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
) -> Response[ErrorResponse | OperationEnvelopePreviewReportMappingResponse]:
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
  body: PreviewReportMappingRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> Response[ErrorResponse | OperationEnvelopePreviewReportMappingResponse]:
  """Preview Report Mapping

   Read a company's mapping as a reviewer needs it, storing nothing: each framework line in statement
  order, the reported lines that fill it with their signs, any note, and whether the mapping is a
  draft or reviewed, by whom and when. With a received report of the company, each line and each
  reported term also carries its value in every period the report states, and `by_period` gives the
  checks of a dry run and the face values the mapping leaves for each. Show it to the person before
  asking them to review the mapping.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (PreviewReportMappingRequest): CQRS body for `POST /operations/preview-report-
          mapping`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ErrorResponse | OperationEnvelopePreviewReportMappingResponse]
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
  body: PreviewReportMappingRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> ErrorResponse | OperationEnvelopePreviewReportMappingResponse | None:
  """Preview Report Mapping

   Read a company's mapping as a reviewer needs it, storing nothing: each framework line in statement
  order, the reported lines that fill it with their signs, any note, and whether the mapping is a
  draft or reviewed, by whom and when. With a received report of the company, each line and each
  reported term also carries its value in every period the report states, and `by_period` gives the
  checks of a dry run and the face values the mapping leaves for each. Show it to the person before
  asking them to review the mapping.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (PreviewReportMappingRequest): CQRS body for `POST /operations/preview-report-
          mapping`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ErrorResponse | OperationEnvelopePreviewReportMappingResponse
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
  body: PreviewReportMappingRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> Response[ErrorResponse | OperationEnvelopePreviewReportMappingResponse]:
  """Preview Report Mapping

   Read a company's mapping as a reviewer needs it, storing nothing: each framework line in statement
  order, the reported lines that fill it with their signs, any note, and whether the mapping is a
  draft or reviewed, by whom and when. With a received report of the company, each line and each
  reported term also carries its value in every period the report states, and `by_period` gives the
  checks of a dry run and the face values the mapping leaves for each. Show it to the person before
  asking them to review the mapping.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (PreviewReportMappingRequest): CQRS body for `POST /operations/preview-report-
          mapping`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ErrorResponse | OperationEnvelopePreviewReportMappingResponse]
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
  body: PreviewReportMappingRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> ErrorResponse | OperationEnvelopePreviewReportMappingResponse | None:
  """Preview Report Mapping

   Read a company's mapping as a reviewer needs it, storing nothing: each framework line in statement
  order, the reported lines that fill it with their signs, any note, and whether the mapping is a
  draft or reviewed, by whom and when. With a received report of the company, each line and each
  reported term also carries its value in every period the report states, and `by_period` gives the
  checks of a dry run and the face values the mapping leaves for each. Show it to the person before
  asking them to review the mapping.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (PreviewReportMappingRequest): CQRS body for `POST /operations/preview-report-
          mapping`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ErrorResponse | OperationEnvelopePreviewReportMappingResponse
  """

  return (
    await asyncio_detailed(
      graph_id=graph_id,
      client=client,
      body=body,
      idempotency_key=idempotency_key,
    )
  ).parsed
