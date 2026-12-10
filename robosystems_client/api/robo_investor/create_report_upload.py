from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.create_report_upload_request import CreateReportUploadRequest
from ...models.error_response import ErrorResponse
from ...models.operation_envelope_create_report_upload_response import (
  OperationEnvelopeCreateReportUploadResponse,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
  graph_id: str,
  *,
  body: CreateReportUploadRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> dict[str, Any]:
  headers: dict[str, Any] = {}
  if not isinstance(idempotency_key, Unset):
    headers["Idempotency-Key"] = idempotency_key

  _kwargs: dict[str, Any] = {
    "method": "post",
    "url": "/extensions/roboinvestor/{graph_id}/operations/create-report-upload".format(
      graph_id=quote(str(graph_id), safe=""),
    ),
  }

  _kwargs["json"] = body.to_dict()

  headers["Content-Type"] = "application/json"

  _kwargs["headers"] = headers
  return _kwargs


def _parse_response(
  *, client: AuthenticatedClient | Client, response: httpx.Response
) -> ErrorResponse | OperationEnvelopeCreateReportUploadResponse | None:
  if response.status_code == 200:
    response_200 = OperationEnvelopeCreateReportUploadResponse.from_dict(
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
) -> Response[ErrorResponse | OperationEnvelopeCreateReportUploadResponse]:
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
  body: CreateReportUploadRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> Response[ErrorResponse | OperationEnvelopeCreateReportUploadResponse]:
  """Create Report Upload

   Start uploading a report file that is too large to pass as text: a holon (`.holon.jsonld`) or a Tavi
  model (`.tavi.json`), gzipped (`.gz`) or not, at most 25 MB unpacked. Returns an `upload_id` and an
  `upload_command` that PUTs the file straight to storage, so nothing passes through the caller. Run
  the command, then call `ingest-report` with the `upload_id`. Nothing is recorded by this call; an
  upload never loaded expires. Needs a shell and the file on disk. A listed company's filing needs no
  upload: give `ingest-report` a `filing`.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (CreateReportUploadRequest): CQRS body for `POST /operations/create-report-upload`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ErrorResponse | OperationEnvelopeCreateReportUploadResponse]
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
  body: CreateReportUploadRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> ErrorResponse | OperationEnvelopeCreateReportUploadResponse | None:
  """Create Report Upload

   Start uploading a report file that is too large to pass as text: a holon (`.holon.jsonld`) or a Tavi
  model (`.tavi.json`), gzipped (`.gz`) or not, at most 25 MB unpacked. Returns an `upload_id` and an
  `upload_command` that PUTs the file straight to storage, so nothing passes through the caller. Run
  the command, then call `ingest-report` with the `upload_id`. Nothing is recorded by this call; an
  upload never loaded expires. Needs a shell and the file on disk. A listed company's filing needs no
  upload: give `ingest-report` a `filing`.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (CreateReportUploadRequest): CQRS body for `POST /operations/create-report-upload`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ErrorResponse | OperationEnvelopeCreateReportUploadResponse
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
  body: CreateReportUploadRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> Response[ErrorResponse | OperationEnvelopeCreateReportUploadResponse]:
  """Create Report Upload

   Start uploading a report file that is too large to pass as text: a holon (`.holon.jsonld`) or a Tavi
  model (`.tavi.json`), gzipped (`.gz`) or not, at most 25 MB unpacked. Returns an `upload_id` and an
  `upload_command` that PUTs the file straight to storage, so nothing passes through the caller. Run
  the command, then call `ingest-report` with the `upload_id`. Nothing is recorded by this call; an
  upload never loaded expires. Needs a shell and the file on disk. A listed company's filing needs no
  upload: give `ingest-report` a `filing`.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (CreateReportUploadRequest): CQRS body for `POST /operations/create-report-upload`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ErrorResponse | OperationEnvelopeCreateReportUploadResponse]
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
  body: CreateReportUploadRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> ErrorResponse | OperationEnvelopeCreateReportUploadResponse | None:
  """Create Report Upload

   Start uploading a report file that is too large to pass as text: a holon (`.holon.jsonld`) or a Tavi
  model (`.tavi.json`), gzipped (`.gz`) or not, at most 25 MB unpacked. Returns an `upload_id` and an
  `upload_command` that PUTs the file straight to storage, so nothing passes through the caller. Run
  the command, then call `ingest-report` with the `upload_id`. Nothing is recorded by this call; an
  upload never loaded expires. Needs a shell and the file on disk. A listed company's filing needs no
  upload: give `ingest-report` a `filing`.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (CreateReportUploadRequest): CQRS body for `POST /operations/create-report-upload`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ErrorResponse | OperationEnvelopeCreateReportUploadResponse
  """

  return (
    await asyncio_detailed(
      graph_id=graph_id,
      client=client,
      body=body,
      idempotency_key=idempotency_key,
    )
  ).parsed
