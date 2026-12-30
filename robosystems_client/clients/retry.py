"""Rate-limit-aware HTTP client used by the hand-written facades.

The API rate-limits per user per endpoint category and answers an
exhausted budget with ``429`` plus ``Retry-After`` / ``X-RateLimit-*``
headers. That rejection is raised by a request dependency *before* the
endpoint handler runs, so the request had no effect and is safe to
replay — including a ``POST`` carrying no idempotency key. Nothing other
than ``429`` is retried here, because nothing else carries that
guarantee.

A few handlers also answer ``429`` for a quota of their own (a backup
quota, the concurrent-query cap). Those refuse the request before doing
its work, so a replay is still harmless, though it can only succeed once
the quota frees up.

The motivating case is a bulk backfill: an integrator loading a year of
history through per-event write calls runs at the category budget for
minutes at a time, and without this a burst of rejections turns into
silently missing rows.
"""

from __future__ import annotations

import random
import time
from typing import Any, cast

import httpx

from ..client import AuthenticatedClient, Client

RETRY_STATUS_CODES = frozenset({429})

DEFAULT_MAX_RETRIES = 5
DEFAULT_RETRY_DELAY_MS = 1000
MAX_BACKOFF_SECONDS = 30.0
DEFAULT_TIMEOUT_SECONDS = 60.0


# Added to a server-side time limit so its answer arrives before the read gives up.
READ_TIMEOUT_MARGIN_SECONDS = 10.0


def request_timeout(
  config: dict[str, Any] | None = None, server_limit: float | None = None
) -> httpx.Timeout:
  """The facades' per-request timeout: ``config["timeout"]`` seconds, else 60.

  Every REST call carries it, so a server that accepts the connection and
  then stalls raises ``httpx.TimeoutException`` instead of blocking forever.
  It bounds each connect, read and write, not the whole call.

  ``server_limit`` is the time the request asks the server to take, in
  seconds; the read waits at least that long.
  """
  seconds = float((config or {}).get("timeout") or DEFAULT_TIMEOUT_SECONDS)
  if server_limit is None:
    return httpx.Timeout(seconds)
  read = max(seconds, float(server_limit) + READ_TIMEOUT_MARGIN_SECONDS)
  return httpx.Timeout(seconds, read=read)


def retry_after_seconds(response: httpx.Response) -> float | None:
  """Parse ``Retry-After`` as a delta-seconds value, or ``None``.

  The API always sends the numeric form. The HTTP-date form is ignored
  rather than parsed, since treating an unreadable value as "no hint"
  degrades to plain backoff instead of to a wrong sleep.
  """
  raw = response.headers.get("retry-after")
  if not raw:
    return None
  try:
    value = float(raw.strip())
  except ValueError:
    return None
  return value if value >= 0 else None


def backoff_seconds(
  attempt: int, retry_delay_ms: int, retry_after: float | None
) -> float:
  """Seconds to wait before replaying a rate-limited request.

  Exponential with full jitter, and ``Retry-After`` applied as a
  *ceiling* rather than as the sleep itself. The limiter is a sliding
  window, so ``Retry-After`` reports the whole window — the worst case
  for a client that filled its budget instantaneously. A caller that
  merely ran at the sustained rate has slots freeing up within a second
  or two, and obeying the header literally would turn a handful of
  rejections into minutes of idling.
  """
  ceiling = (retry_delay_ms / 1000.0) * (2**attempt)
  ceiling = min(ceiling, MAX_BACKOFF_SECONDS)
  if retry_after is not None:
    ceiling = min(ceiling, retry_after)
  return random.uniform(ceiling / 2.0, ceiling)


def _is_replayable(request: httpx.Request) -> bool:
  """Whether ``request`` can be sent a second time.

  httpx buffers byte and JSON bodies onto the request at construction
  and leaves streaming bodies unread; a streamed body is consumed by
  the first attempt, so replaying it would send an empty payload.
  """
  return hasattr(request, "_content")


class RetryingClient(httpx.Client):
  """``httpx.Client`` that replays rate-limited requests.

  Subclassed rather than installed as a custom transport on purpose:
  httpx disables environment proxy detection whenever ``transport=`` is
  supplied (``allow_env_proxies = trust_env and transport is None``),
  so a transport-level retry would quietly break proxied callers.
  Overriding :meth:`send` leaves proxy, mount, redirect and TLS
  handling exactly as httpx configures it.
  """

  def __init__(
    self,
    *args: Any,
    max_retries: int = DEFAULT_MAX_RETRIES,
    retry_delay_ms: int = DEFAULT_RETRY_DELAY_MS,
    **kwargs: Any,
  ) -> None:
    super().__init__(*args, **kwargs)
    self._max_retries = max(0, int(max_retries))
    self._retry_delay_ms = max(1, int(retry_delay_ms))

  def send(self, request: httpx.Request, **kwargs: Any) -> httpx.Response:
    for attempt in range(self._max_retries):
      response = super().send(request, **kwargs)
      if response.status_code not in RETRY_STATUS_CODES or not _is_replayable(request):
        return response
      delay = backoff_seconds(
        attempt, self._retry_delay_ms, retry_after_seconds(response)
      )
      # The rejection body is small and goes unused, but it holds the
      # connection open until it is drained.
      response.read()
      response.close()
      time.sleep(delay)
    return super().send(request, **kwargs)


def build_httpx_client(
  *,
  base_url: str,
  headers: dict[str, str] | None = None,
  timeout: Any = None,
  config: dict[str, Any] | None = None,
) -> RetryingClient:
  """Build a :class:`RetryingClient` honoring a facade's config dict.

  ``max_retries`` / ``retry_delay`` / ``timeout`` come from
  :class:`~.facade.RoboSystemsClientConfig`; facades built from a bare
  dict (the demo scripts, the integration template) fall back to the
  defaults. An explicit ``timeout`` wins over the config's.
  """
  config = config or {}
  return RetryingClient(
    base_url=base_url,
    headers=headers or {},
    timeout=timeout if timeout is not None else request_timeout(config),
    max_retries=config.get("max_retries", DEFAULT_MAX_RETRIES),
    retry_delay_ms=config.get("retry_delay", DEFAULT_RETRY_DELAY_MS),
  )


def retrying_authenticated_client(
  *,
  base_url: str,
  token: str,
  headers: dict[str, str] | None = None,
  auth_header_name: str | None = None,
  prefix: str | None = None,
  config: dict[str, Any] | None = None,
) -> AuthenticatedClient:
  """An :class:`AuthenticatedClient` whose transport replays 429s.

  Mirrors what ``AuthenticatedClient.get_httpx_client()`` would build —
  including stamping the credential onto its header — and installs it
  through the public ``set_httpx_client`` hook, so the generated ``api/``
  layer is untouched and survives ``just generate-sdk``.

  Without an explicit ``auth_header_name`` the credential is routed by
  shape, the same rule the GraphQL reads use (``apply_auth_header``):
  ``rfs…`` API keys in ``X-API-Key``, anything else (a JWT) as
  ``Authorization: Bearer …``. Any credential header already in
  ``headers`` is dropped first, so exactly one is sent.

  The timeout is the config's (:func:`request_timeout`).
  """
  base_headers = dict(headers or {})
  if auth_header_name is None:
    base_headers = {
      k: v
      for k, v in base_headers.items()
      if k.lower() not in ("x-api-key", "authorization")
    }
    if token.startswith("rfs"):
      auth_header_name = "X-API-Key"
      prefix = prefix or ""
    else:
      auth_header_name = "Authorization"
      prefix = "Bearer" if prefix is None else prefix
  prefix = prefix or ""
  request_headers = dict(base_headers)
  request_headers[auth_header_name] = f"{prefix} {token}" if prefix else token
  client = AuthenticatedClient(
    base_url=base_url,
    token=token,
    prefix=prefix,
    auth_header_name=auth_header_name,
    headers=base_headers,
    timeout=request_timeout(config),
  )
  return client.set_httpx_client(
    build_httpx_client(base_url=base_url, headers=request_headers, config=config)
  )


def as_authenticated(client: Client) -> AuthenticatedClient:
  """A plain :class:`Client`, typed for a generated operation.

  The generated operations that need a credential annotate their client as
  ``AuthenticatedClient``, but only ever ask it for its httpx client. The
  facades that resolve the credential themselves carry it in ``headers`` on a
  plain ``Client``, which serves those operations the same.
  """
  return cast(AuthenticatedClient, client)


def retrying_client(
  *,
  base_url: str,
  headers: dict[str, str] | None = None,
  config: dict[str, Any] | None = None,
  server_limit: float | None = None,
) -> Client:
  """A plain :class:`Client` whose transport replays 429s.

  The unauthenticated sibling of :func:`retrying_authenticated_client`,
  for the facades that resolve their credential themselves and pass it
  in ``headers`` (query / operator / operations) rather than letting
  ``AuthenticatedClient`` stamp it. Those paths are rate-limited like
  any other — Cypher queries, operator runs and operation-status polls
  each draw on their own category budget — so they need the same replay.

  ``server_limit`` lengthens the read timeout as :func:`request_timeout` does.
  """
  timeout = request_timeout(config, server_limit)
  return Client(
    base_url=base_url,
    headers=dict(headers or {}),
    timeout=timeout,
  ).set_httpx_client(
    build_httpx_client(
      base_url=base_url, headers=headers or {}, timeout=timeout, config=config
    )
  )
