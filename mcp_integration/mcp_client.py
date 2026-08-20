import asyncio
import json
from pathlib import Path

from fastmcp import Client

SERVER_PATH = Path(__file__).parent / "mcp_server.py"


def _unwrap(result):
    """Take whatever the MCP call returned and give back plain Python data.

    Different FastMCP versions return slightly different objects, so we try
    the common shapes one by one.
    """

    # Newer versions already give the decoded value here.
    data = getattr(result, "data", None)

    if data is not None:
        return data

    # Otherwise the value arrives as JSON text inside a content block.
    content = getattr(result, "content", result)

    if isinstance(content, list) and content:
        text = getattr(content[0], "text", None)

        if text is not None:
            return json.loads(text)

    return content


async def get_documents_async():

    async with Client(str(SERVER_PATH)) as client:

        result = await client.call_tool(
            "list_documents"
        )

        return _unwrap(result)


async def get_document_details_async():

    async with Client(str(SERVER_PATH)) as client:

        result = await client.call_tool(
            "get_document_details"
        )

        return _unwrap(result)


def list_documents():

    return asyncio.run(
        get_documents_async()
    )


def get_document_details():

    return asyncio.run(
        get_document_details_async()
    )
