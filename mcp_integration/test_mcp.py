from mcp_integration.mcp_client import (
    list_documents,
    get_document_details
)

print("FILES:")
print(list_documents())

print("\nDETAILS:")
print(get_document_details())
