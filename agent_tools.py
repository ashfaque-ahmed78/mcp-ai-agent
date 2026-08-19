from langchain_core.tools import StructuredTool
from pydantic import create_model


def create_tool(mcp_client, mcp_tool):

    # ==========================================
    # MCP INPUT SCHEMA
    # ==========================================

    schema = mcp_tool.input_schema

    properties = schema.get(
        "properties",
        {}
    )

    required = schema.get(
        "required",
        []
    )

    # ==========================================
    # CREATE PYDANTIC FIELDS
    # ==========================================

    fields = {}

    for name, info in properties.items():

        json_type = info.get(
            "type",
            "string"
        )

        if json_type == "number":

            python_type = float

        elif json_type == "integer":

            python_type = int

        elif json_type == "boolean":

            python_type = bool

        else:

            python_type = str

        if name in required:

            fields[name] = (
                python_type,
                ...
            )

        else:

            fields[name] = (
                python_type,
                None
            )

    # ==========================================
    # CREATE INPUT MODEL
    # ==========================================

    InputModel = create_model(
        f"{mcp_tool.name}Input",
        **fields
    )

    # ==========================================
    # MCP TOOL FUNCTION
    # ==========================================

    async def call_mcp_tool(**kwargs):

        result = await mcp_client.call_tool(
            mcp_tool.name,
            kwargs,
        )

        return result.content[0].text

    # ==========================================
    # LANGCHAIN TOOL
    # ==========================================

    return StructuredTool.from_function(
        coroutine=call_mcp_tool,
        name=mcp_tool.name,
        description=mcp_tool.description,
        args_schema=InputModel,
    )


def create_mcp_tools(mcp_client):

    langchain_tools = []

    for mcp_tool in mcp_client.tools:

        tool = create_tool(
            mcp_client,
            mcp_tool,
        )

        langchain_tools.append(tool)

    return langchain_tools