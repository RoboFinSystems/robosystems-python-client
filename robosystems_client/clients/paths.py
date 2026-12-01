"""Path segments for URLs the facades build themselves."""

import re

_PATH_SEGMENT = re.compile(r"[A-Za-z0-9_.-]{1,128}")


def path_segment(value: str, name: str) -> str:
  """``value`` as one URL path segment, or ``ValueError``.

  Graph and operation ids are letters, digits, ``_``, ``-`` and ``.``; anything
  else (a slash, a query, ``.`` or ``..``) could address another endpoint with
  the caller's credential, so it is refused rather than encoded. Same rule as
  the TypeScript client's ``pathSegment``.
  """
  if (
    not isinstance(value, str)
    or not _PATH_SEGMENT.fullmatch(value)
    or value in (".", "..")
  ):
    raise ValueError(f"{name} must be a single path segment")
  return value
