"""Document Client for RoboSystems API

Upload, search, list, and delete text documents indexed in OpenSearch.
Documents are sectioned on markdown headings, embedded for semantic search,
and searchable alongside structured graph data.
"""

from http import HTTPStatus
from pathlib import Path
from typing import Any, Dict, List, Optional, Union, cast

from ..api.content_operations.delete_document import (
  sync_detailed as delete_document,
)
from ..api.content_operations.index_document import (
  sync_detailed as index_document,
)
from ..api.documents.get_document import sync_detailed as get_document
from ..api.documents.list_documents import sync_detailed as list_documents
from ..api.search.get_document_section import sync_detailed as get_document_section
from ..api.search.search_documents import sync_detailed as search_documents
from ..client import AuthenticatedClient
from .retry import retrying_authenticated_client
from ..models.delete_document_op import DeleteDocumentOp
from ..models.document_detail_response import DocumentDetailResponse
from ..models.document_list_response import DocumentListResponse
from ..models.document_section import DocumentSection
from ..models.index_document_op import IndexDocumentOp
from ..models.operation_envelope import OperationEnvelope
from ..models.search_request import SearchRequest
from ..models.search_response import SearchResponse
from ..types import UNSET, Unset
from .token_utils import current_token


class DocumentClient:
  """Client for document upload, search, and management."""

  def __init__(self, config: Dict[str, Any]):
    self.config = config
    self.base_url = config["base_url"]
    self.headers = config.get("headers", {})
    self.token = config.get("token")
    self.timeout = config.get("timeout", 60)

  def _get_client(self) -> AuthenticatedClient:
    token = current_token(self.config, self.token)
    if not token:
      raise Exception("No API key provided. Set X-API-Key in headers.")
    return retrying_authenticated_client(
      base_url=self.base_url,
      token=token,
      headers=self.headers,
      config=self.config,
    )

  def upload(
    self,
    graph_id: str,
    title: str,
    content: str,
    tags: Optional[List[str]] = None,
    folder: Optional[str] = None,
    external_id: Optional[str] = None,
  ) -> OperationEnvelope:
    """Upload a markdown document for text indexing.

    The document is sectioned on headings, embedded, and indexed
    into OpenSearch for full-text and semantic search.

    Args:
        graph_id: Target graph ID.
        title: Document title.
        content: Markdown content (may include YAML frontmatter).
        tags: Optional tags for filtering.
        folder: Optional folder/category.
        external_id: Optional external ID for upsert behavior.

    Returns:
        OperationEnvelope; `result` carries the document ID and section counts.
    """
    body = IndexDocumentOp(
      title=title,
      content=content,
      tags=tags if tags is not None else UNSET,
      folder=folder if folder is not None else UNSET,
      external_id=external_id if external_id is not None else UNSET,
    )

    client = self._get_client()
    response = index_document(graph_id=graph_id, client=client, body=body)
    if response.status_code not in (HTTPStatus.OK, HTTPStatus.ACCEPTED):
      raise Exception(
        f"Document upload failed ({response.status_code}): {response.content.decode()}"
      )
    return cast(OperationEnvelope, response.parsed)

  def get(
    self,
    graph_id: str,
    document_id: str,
  ) -> Optional[DocumentDetailResponse]:
    """Get a document with full content by ID.

    Returns the raw markdown content and metadata from PostgreSQL.

    Args:
        graph_id: Target graph ID.
        document_id: Document ID.

    Returns:
        DocumentDetailResponse or None if not found.
    """
    client = self._get_client()
    response = get_document(graph_id=graph_id, document_id=document_id, client=client)
    if response.status_code == HTTPStatus.NOT_FOUND:
      return None
    if response.status_code != HTTPStatus.OK:
      raise Exception(
        f"Get document failed ({response.status_code}): {response.content.decode()}"
      )
    return cast(Optional[DocumentDetailResponse], response.parsed)

  def update(
    self,
    graph_id: str,
    document_id: str,
    title: Optional[str] = None,
    content: Optional[str] = None,
    tags: Union[List[str], None, Unset] = UNSET,
    folder: Union[str, None, Unset] = UNSET,
  ) -> OperationEnvelope:
    """Update a document's content and/or metadata.

    Re-indexing an existing ``document_id`` upserts it: content is
    re-sectioned, re-embedded, and re-indexed in OpenSearch.

    Args:
        graph_id: Target graph ID.
        document_id: Document ID.
        title: Updated title.
        content: Updated markdown content.
        tags: Updated tags (None to clear, UNSET to leave unchanged).
        folder: Updated folder (None to clear, UNSET to leave unchanged).

    Returns:
        OperationEnvelope; `result` carries the updated section counts.
    """
    body = IndexDocumentOp(
      document_id=document_id,
      title=title if title is not None else UNSET,
      content=content if content is not None else UNSET,
      tags=tags,
      folder=folder,
    )

    client = self._get_client()
    response = index_document(graph_id=graph_id, client=client, body=body)
    if response.status_code not in (HTTPStatus.OK, HTTPStatus.ACCEPTED):
      raise Exception(
        f"Update document failed ({response.status_code}): {response.content.decode()}"
      )
    return cast(OperationEnvelope, response.parsed)

  def upload_file(
    self,
    graph_id: str,
    file_path: str | Path,
    title: Optional[str] = None,
    tags: Optional[List[str]] = None,
    folder: Optional[str] = None,
    external_id: Optional[str] = None,
  ) -> OperationEnvelope:
    """Upload a markdown file by path.

    Reads the file, optionally extracts title from filename,
    and uploads via the document API.

    Args:
        graph_id: Target graph ID.
        file_path: Path to markdown file.
        title: Document title (defaults to filename).
        tags: Optional tags.
        folder: Optional folder.
        external_id: Optional external ID.
    """
    path = Path(file_path)
    content = path.read_text()

    if title is None:
      title = path.stem.replace("-", " ").replace("_", " ").title()

    return self.upload(
      graph_id=graph_id,
      title=title,
      content=content,
      tags=tags,
      folder=folder,
      external_id=external_id,
    )

  def upload_directory(
    self,
    graph_id: str,
    directory: str | Path,
    pattern: str = "*.md",
    folder: Optional[str] = None,
  ) -> List[OperationEnvelope]:
    """Upload all markdown files from a directory.

    Args:
        graph_id: Target graph ID.
        directory: Path to directory containing markdown files.
        pattern: Glob pattern for file matching (default: *.md).
        folder: Optional folder to apply to all documents.

    Returns:
        List of upload results, one per file.
    """
    dir_path = Path(directory)
    results = []

    for md_file in sorted(dir_path.glob(pattern)):
      result = self.upload_file(
        graph_id=graph_id,
        file_path=md_file,
        folder=folder,
      )
      results.append(result)

    return results

  def search(
    self,
    graph_id: str,
    query: str,
    source_type: Optional[str] = None,
    entity: Optional[str] = None,
    form_type: Optional[str] = None,
    section: Optional[str] = None,
    element: Optional[str] = None,
    fiscal_year: Optional[int] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    size: int = 10,
  ) -> SearchResponse:
    """Search documents by keyword (BM25).

    The facade does not set the request's ``semantic`` flag, so the
    server's BM25-only default applies; for hybrid (BM25 + KNN) search,
    call ``robosystems_client.api.search.search_documents`` with
    ``SearchRequest(semantic=True)``.

    Args:
        graph_id: Target graph ID.
        query: Search query string.
        source_type: Filter by source type (xbrl_textblock, narrative_section,
            ixbrl_disclosure, uploaded_doc, connection_doc).
        entity: Filter by entity ticker/CIK/name.
        form_type: Filter by SEC form type (10-K, 10-Q).
        section: Filter by section ID (item_1, item_1a, item_7, etc.).
        element: Filter by XBRL element qname (e.g., us-gaap:Goodwill).
        fiscal_year: Filter by fiscal year.
        date_from: Filter filings on or after date (YYYY-MM-DD).
        date_to: Filter filings on or before date (YYYY-MM-DD).
        size: Max results to return.

    Returns:
        SearchResponse with ranked hits.
    """
    body = SearchRequest(
      query=query,
      source_type=source_type if source_type is not None else UNSET,
      entity=entity if entity is not None else UNSET,
      form_type=form_type if form_type is not None else UNSET,
      section=section if section is not None else UNSET,
      element=element if element is not None else UNSET,
      fiscal_year=fiscal_year if fiscal_year is not None else UNSET,
      date_from=date_from if date_from is not None else UNSET,
      date_to=date_to if date_to is not None else UNSET,
      size=size,
    )

    client = self._get_client()
    response = search_documents(graph_id=graph_id, client=client, body=body)
    if response.status_code != HTTPStatus.OK:
      raise Exception(
        f"Document search failed ({response.status_code}): {response.content.decode()}"
      )
    return cast(SearchResponse, response.parsed)

  def get_section(self, graph_id: str, document_id: str) -> Optional[DocumentSection]:
    """Retrieve the full text of a document section by ID.

    Args:
        graph_id: Target graph ID.
        document_id: Document section ID.

    Returns:
        DocumentSection with full content and metadata, or None if not found.
    """
    client = self._get_client()
    response = get_document_section(
      graph_id=graph_id, document_id=document_id, client=client
    )
    if response.status_code == HTTPStatus.NOT_FOUND:
      return None
    if response.status_code != HTTPStatus.OK:
      raise Exception(
        f"Get section failed ({response.status_code}): {response.content.decode()}"
      )
    return cast(Optional[DocumentSection], response.parsed)

  def list(
    self, graph_id: str, source_type: Optional[str] = None
  ) -> DocumentListResponse:
    """List indexed documents for a graph.

    Args:
        graph_id: Target graph ID.
        source_type: Optional filter by source type.

    Returns:
        DocumentListResponse with document inventory.
    """
    client = self._get_client()
    response = list_documents(
      graph_id=graph_id,
      client=client,
      source_type=source_type if source_type is not None else UNSET,
    )
    if response.status_code != HTTPStatus.OK:
      raise Exception(
        f"List documents failed ({response.status_code}): {response.content.decode()}"
      )
    return cast(DocumentListResponse, response.parsed)

  def delete(self, graph_id: str, document_id: str) -> bool:
    """Delete a document and all its sections.

    Args:
        graph_id: Target graph ID.
        document_id: Document ID to delete.

    Returns:
        True if deleted, False if not found.
    """
    client = self._get_client()
    response = delete_document(
      graph_id=graph_id, client=client, body=DeleteDocumentOp(document_id=document_id)
    )
    if response.status_code in (
      HTTPStatus.OK,
      HTTPStatus.ACCEPTED,
      HTTPStatus.NO_CONTENT,
    ):
      return True
    if response.status_code == HTTPStatus.NOT_FOUND:
      return False
    raise Exception(
      f"Delete document failed ({response.status_code}): {response.content.decode()}"
    )

  def close(self):
    """Close the client (no-op, AuthenticatedClient is created per-call)."""
    pass
