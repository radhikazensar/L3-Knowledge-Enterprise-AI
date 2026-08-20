
import sys
from pathlib import Path

from fastmcp import FastMCP

mcp = FastMCP("filesystem-server")

PROJECT_ROOT = Path(__file__).parent.parent
KB_PATH = PROJECT_ROOT / "kb"


def _document_names():
    """Return the names of the real files inside kb/ (folders are skipped)."""

    if not KB_PATH.exists():
        return []

    return sorted(
        item.name
        for item in KB_PATH.iterdir()
        if item.is_file()
    )


@mcp.tool()
def list_documents():
    return _document_names()


@mcp.tool()
def get_document_count():
    return len(_document_names())


@mcp.tool()
def get_document_details():
    names = _document_names()

    return {
        "documents": names,
        "count": len(names)
    }


if __name__ == "__main__":
    # This message goes to stderr on purpose.
    # MCP sends its data over stdout, so printing to stdout would break it.
    print("Starting MCP Server...", file=sys.stderr)
    mcp.run()
