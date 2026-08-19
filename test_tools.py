import asyncio

from mcp_client import MCPClient
from agent_tools import create_mcp_tools


async def main():

    # =====================================================
    # STEP 1: CREATE MCP CLIENT
    # =====================================================

    client = MCPClient(
        "mcp_server.py"
    )

    try:

        # =================================================
        # STEP 2: CONNECT TO MCP SERVER
        # =================================================

        await client.connect()

        # =================================================
        # STEP 3: GET MCP TOOLS
        # =================================================

        await client.list_tools()

        # =================================================
        # STEP 4: CONVERT MCP → LANGCHAIN TOOLS
        # =================================================

        tools = create_mcp_tools(
            client
        )

        print("\n🔧 LangChain Tools:\n")

        for tool in tools:

            print(
                f"- {tool.name}: "
                f"{tool.description}"
            )

        # =================================================
        # STEP 5: FIND ADD TOOL
        # =================================================

        add_tool = next(
            tool
            for tool in tools
            if tool.name == "add"
        )

        # =================================================
        # STEP 6: TEST ADD TOOL
        # =================================================

        print("\n🧪 Testing add tool...")

        result = await add_tool.ainvoke(
            {
                "a": 20,
                "b": 30,
            }
        )

        print(
            f"Result: {result}"
        )

    finally:

        # =================================================
        # STEP 7: CLOSE MCP CONNECTION
        # =================================================

        await client.close()


# =========================================================
# RUN
# =========================================================

if __name__ == "__main__":

    asyncio.run(main())