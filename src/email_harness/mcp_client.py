"""Week 3: connect the agent to MCP tools (TODO 8 and optional TODO 9)."""

from .helpers import async_helpers


def list_tools(server_url):
    """Return the MCP server's tools as dictionaries."""
    result = async_helpers.run_async(
        async_helpers.async_list_tools(server_url)
    )
    tools = []

    # Keep only the fields needed to describe each tool to Gemini.
    for tool in result.tools:
        tools.append(
            {
                "name": tool.name,
                "description": tool.description or "",
                "input_schema": tool.input_schema or {
                    "type": "object",
                    "properties": {},
                },
            }
        )

    return tools


def call_tool(server_url, tool_name, arguments):
    result = async_helpers.run_async(
        async_helpers.async_call_tool(server_url, tool_name, arguments)
    )

    texts = [
        block.text
        for block in getattr(result, "content", None) or []
        if getattr(block, "text", None)
    ]
    joined_text = "\n".join(texts)

    if getattr(result, "is_error", False):
        return {"error": joined_text or f"Tool '{tool_name}' failed."}

    if getattr(result, "structured_content", None) is not None:
        return result.structured_content

    return {"result": joined_text}



def read_resource(server_url, resource_uri):
    """Read a text resource from an MCP server."""
    result = async_helpers.run_async(
        async_helpers.async_read_resource(server_url, resource_uri)
    )
    texts = [
        block.text
        for block in getattr(result, "contents", None) or []
        if getattr(block, "text", None)
    ]
    if not texts:
        raise ValueError(f"Resource '{resource_uri}' did not return text.")
    return "\n".join(texts)


def get_prompt(server_url, prompt_name, arguments=None):
    """Get a prompt from an MCP server and join its text messages."""
    result = async_helpers.run_async(
        async_helpers.async_get_prompt(
            server_url, prompt_name, arguments if arguments is not None else {}
        )
    )
    texts = [
        message.content.text
        for message in getattr(result, "messages", None) or []
        if getattr(getattr(message, "content", None), "text", None)
    ]
    if not texts:
        raise ValueError(f"Prompt '{prompt_name}' did not return text.")
    return "\n\n".join(texts)
