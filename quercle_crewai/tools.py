"""CrewAI tools for Quercle web search and URL fetching."""

import json
from typing import Optional, Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field, PrivateAttr
from quercle import (
    AsyncQuercleClient,
    QuercleClient,
    tool_metadata,
)
from quercle.models import ExtractBodyFormat, RawFetchBodyFormat, RawSearchBodyFormat


class QuercleFetchInput(BaseModel):
    """Input schema for QuercleFetchTool."""

    url: str = Field(description=tool_metadata["fetch"]["parameters"]["url"])
    prompt: str = Field(description=tool_metadata["fetch"]["parameters"]["prompt"])


class QuercleSearchInput(BaseModel):
    """Input schema for QuercleSearchTool."""

    query: str = Field(description=tool_metadata["search"]["parameters"]["query"])
    allowed_domains: Optional[list[str]] = Field(
        default=None,
        description=tool_metadata["search"]["parameters"]["allowed_domains"],
    )
    blocked_domains: Optional[list[str]] = Field(
        default=None,
        description=tool_metadata["search"]["parameters"]["blocked_domains"],
    )


class QuercleRawFetchInput(BaseModel):
    """Input schema for QuercleRawFetchTool."""

    url: str = Field(description=tool_metadata["raw_fetch"]["parameters"]["url"])
    format: Optional[RawFetchBodyFormat] = Field(
        default=None,
        description=tool_metadata["raw_fetch"]["parameters"]["format"],
    )
    use_safeguard: Optional[bool] = Field(
        default=None,
        description=tool_metadata["raw_fetch"]["parameters"]["use_safeguard"],
    )


class QuercleRawSearchInput(BaseModel):
    """Input schema for QuercleRawSearchTool."""

    query: str = Field(description=tool_metadata["raw_search"]["parameters"]["query"])
    format: Optional[RawSearchBodyFormat] = Field(
        default=None,
        description=tool_metadata["raw_search"]["parameters"]["format"],
    )
    use_safeguard: Optional[bool] = Field(
        default=None,
        description=tool_metadata["raw_search"]["parameters"]["use_safeguard"],
    )


class QuercleExtractInput(BaseModel):
    """Input schema for QuercleExtractTool."""

    url: str = Field(description=tool_metadata["extract"]["parameters"]["url"])
    query: str = Field(description=tool_metadata["extract"]["parameters"]["query"])
    format: Optional[ExtractBodyFormat] = Field(
        default=None,
        description=tool_metadata["extract"]["parameters"]["format"],
    )
    use_safeguard: Optional[bool] = Field(
        default=None,
        description=tool_metadata["extract"]["parameters"]["use_safeguard"],
    )


class QuercleBaseTool(BaseTool):
    """Base class for Quercle tools with shared client management."""

    api_key: Optional[str] = Field(
        default=None,
        description="Quercle API key. Falls back to QUERCLE_API_KEY env var.",
    )
    timeout: Optional[float] = Field(
        default=None,
        description="Request timeout in seconds.",
    )

    _sync_client: Optional[QuercleClient] = PrivateAttr(default=None)
    _async_client: Optional[AsyncQuercleClient] = PrivateAttr(default=None)

    def _get_sync_client(self) -> QuercleClient:
        """Get or create the synchronous Quercle client."""
        if self._sync_client is None:
            self._sync_client = QuercleClient(
                api_key=self.api_key,
            )
        return self._sync_client

    def _get_async_client(self) -> AsyncQuercleClient:
        """Get or create the asynchronous Quercle client."""
        if self._async_client is None:
            self._async_client = AsyncQuercleClient(
                api_key=self.api_key,
            )
        return self._async_client


class QuercleFetchTool(QuercleBaseTool):
    """Tool for fetching a URL and analyzing its content with AI.

    This tool uses the Quercle API to fetch web pages and analyze
    their content based on a provided prompt.

    Example:
        >>> tool = QuercleFetchTool()
        >>> result = tool.run(url="https://example.com", prompt="Summarize this page")
    """

    name: str = "quercle_fetch"
    description: str = tool_metadata["fetch"]["description"]
    args_schema: Type[BaseModel] = QuercleFetchInput

    def _run(self, url: str, prompt: str) -> str:
        """Execute a synchronous URL fetch and analysis.

        Args:
            url: The URL to fetch.
            prompt: Instructions for content analysis.

        Returns:
            AI-processed content based on the prompt.
        """
        return self._get_sync_client().fetch(url=url, prompt=prompt, timeout=self.timeout).result

    async def _arun(self, url: str, prompt: str) -> str:
        """Execute an asynchronous URL fetch and analysis.

        Args:
            url: The URL to fetch.
            prompt: Instructions for content analysis.

        Returns:
            AI-processed content based on the prompt.
        """
        return (await self._get_async_client().fetch(
            url=url, prompt=prompt, timeout=self.timeout
        )).result


class QuercleSearchTool(QuercleBaseTool):
    """Tool for searching the web and getting AI-synthesized answers with citations.

    This tool uses the Quercle API to perform web searches and return
    AI-synthesized answers with source citations.

    Example:
        >>> tool = QuercleSearchTool()
        >>> result = tool.run(query="What is TypeScript?")
    """

    name: str = "quercle_search"
    description: str = tool_metadata["search"]["description"]
    args_schema: Type[BaseModel] = QuercleSearchInput

    def _run(
        self,
        query: str,
        allowed_domains: Optional[list[str]] = None,
        blocked_domains: Optional[list[str]] = None,
    ) -> str:
        """Execute a synchronous web search.

        Args:
            query: The search query.
            allowed_domains: Optional list of domains to include.
            blocked_domains: Optional list of domains to exclude.

        Returns:
            AI-synthesized answer with citations.
        """
        return self._get_sync_client().search(
            query,
            allowed_domains=allowed_domains,
            blocked_domains=blocked_domains,
            timeout=self.timeout,
        ).result

    async def _arun(
        self,
        query: str,
        allowed_domains: Optional[list[str]] = None,
        blocked_domains: Optional[list[str]] = None,
    ) -> str:
        """Execute an asynchronous web search.

        Args:
            query: The search query.
            allowed_domains: Optional list of domains to include.
            blocked_domains: Optional list of domains to exclude.

        Returns:
            AI-synthesized answer with citations.
        """
        return (await self._get_async_client().search(
            query,
            allowed_domains=allowed_domains,
            blocked_domains=blocked_domains,
            timeout=self.timeout,
        )).result


class QuercleRawFetchTool(QuercleBaseTool):
    """Tool for fetching a URL and returning raw markdown or HTML.

    This tool uses the Quercle API to fetch web pages and return
    the raw content without AI processing.

    Example:
        >>> tool = QuercleRawFetchTool()
        >>> result = tool.run(url="https://example.com")
    """

    name: str = "quercle_raw_fetch"
    description: str = tool_metadata["raw_fetch"]["description"]
    args_schema: Type[BaseModel] = QuercleRawFetchInput

    def _run(
        self,
        url: str,
        format: RawFetchBodyFormat | None = None,
        use_safeguard: Optional[bool] = None,
    ) -> str:
        """Execute a synchronous raw URL fetch.

        Args:
            url: The URL to fetch.
            format: Output format for fetched content.
            use_safeguard: Enable prompt-injection detection.

        Returns:
            Raw markdown or HTML content from the URL.
        """
        response = self._get_sync_client().raw_fetch(
            url, format=format, use_safeguard=use_safeguard, timeout=self.timeout
        )
        result = response.result
        return result if isinstance(result, str) else json.dumps(result)

    async def _arun(
        self,
        url: str,
        format: RawFetchBodyFormat | None = None,
        use_safeguard: Optional[bool] = None,
    ) -> str:
        """Execute an asynchronous raw URL fetch.

        Args:
            url: The URL to fetch.
            format: Output format for fetched content.
            use_safeguard: Enable prompt-injection detection.

        Returns:
            Raw markdown or HTML content from the URL.
        """
        response = await self._get_async_client().raw_fetch(
            url, format=format, use_safeguard=use_safeguard, timeout=self.timeout
        )
        result = response.result
        return result if isinstance(result, str) else json.dumps(result)


class QuercleRawSearchTool(QuercleBaseTool):
    """Tool for running a web search and returning raw results.

    This tool uses the Quercle API to perform web searches and return
    raw search results without AI synthesis.

    Example:
        >>> tool = QuercleRawSearchTool()
        >>> result = tool.run(query="What is TypeScript?")
    """

    name: str = "quercle_raw_search"
    description: str = tool_metadata["raw_search"]["description"]
    args_schema: Type[BaseModel] = QuercleRawSearchInput

    def _run(
        self,
        query: str,
        format: RawSearchBodyFormat | None = None,
        use_safeguard: Optional[bool] = None,
    ) -> str:
        """Execute a synchronous raw web search.

        Args:
            query: The search query.
            format: Output format for search results.
            use_safeguard: Enable prompt-injection detection.

        Returns:
            Raw search results.
        """
        response = self._get_sync_client().raw_search(
            query, format=format, use_safeguard=use_safeguard, timeout=self.timeout
        )
        result = response.result
        return result if isinstance(result, str) else json.dumps(result)

    async def _arun(
        self,
        query: str,
        format: RawSearchBodyFormat | None = None,
        use_safeguard: Optional[bool] = None,
    ) -> str:
        """Execute an asynchronous raw web search.

        Args:
            query: The search query.
            format: Output format for search results.
            use_safeguard: Enable prompt-injection detection.

        Returns:
            Raw search results.
        """
        response = await self._get_async_client().raw_search(
            query, format=format, use_safeguard=use_safeguard, timeout=self.timeout
        )
        result = response.result
        return result if isinstance(result, str) else json.dumps(result)


class QuercleExtractTool(QuercleBaseTool):
    """Tool for fetching a URL and returning chunks relevant to a query.

    This tool uses the Quercle API to fetch web pages and extract
    content chunks that are relevant to the provided query.

    Example:
        >>> tool = QuercleExtractTool()
        >>> result = tool.run(url="https://example.com", query="pricing details")
    """

    name: str = "quercle_extract"
    description: str = tool_metadata["extract"]["description"]
    args_schema: Type[BaseModel] = QuercleExtractInput

    def _run(
        self,
        url: str,
        query: str,
        format: ExtractBodyFormat | None = None,
        use_safeguard: Optional[bool] = None,
    ) -> str:
        """Execute a synchronous content extraction.

        Args:
            url: The URL to fetch and extract from.
            query: What information to extract.
            format: Output format for extracted chunks.
            use_safeguard: Enable prompt-injection detection.

        Returns:
            Extracted content chunks relevant to the query.
        """
        response = self._get_sync_client().extract(
            url, query, format=format, use_safeguard=use_safeguard, timeout=self.timeout
        )
        result = response.result
        return result if isinstance(result, str) else json.dumps(result)

    async def _arun(
        self,
        url: str,
        query: str,
        format: ExtractBodyFormat | None = None,
        use_safeguard: Optional[bool] = None,
    ) -> str:
        """Execute an asynchronous content extraction.

        Args:
            url: The URL to fetch and extract from.
            query: What information to extract.
            format: Output format for extracted chunks.
            use_safeguard: Enable prompt-injection detection.

        Returns:
            Extracted content chunks relevant to the query.
        """
        response = await self._get_async_client().extract(
            url, query, format=format, use_safeguard=use_safeguard, timeout=self.timeout
        )
        result = response.result
        return result if isinstance(result, str) else json.dumps(result)
