import asyncio

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class MCPClient:

    def __init__(self, server_script):

        self.server_script = server_script

        # MCP session
        self.session = None

        # Store MCP tools here
        self.tools = []

        # Context managers
        self._stdio_context = None
        self._session_context = None

    # =====================================================
    # CONNECT TO MCP SERVER
    # =====================================================

    async def connect(self):

        server_params = StdioServerParameters(
            command="python",
            args=[self.server_script],
        )

        # Start MCP server
        self._stdio_context = stdio_client(
            server_params
        )

        read_stream, write_stream = (
            await self._stdio_context.__aenter__()
        )

        # Create MCP session
        self._session_context = ClientSession(
            read_stream,
            write_stream,
        )

        self.session = (
            await self._session_context.__aenter__()
        )

        # Initialize MCP connection
        await self.session.initialize()

        print("✅ Connected to MCP Server")

    # =====================================================
    # GET MCP TOOLS
    # =====================================================

    async def list_tools(self):

        result = await self.session.list_tools()

        # IMPORTANT:
        # Save tools inside the client
        self.tools = result.tools

        return self.tools

    # =====================================================
    # CALL MCP TOOL
    # =====================================================

    async def call_tool(
        self,
        tool_name,
        arguments,
    ):

        result = await self.session.call_tool(
            tool_name,
            arguments=arguments,
        )

        return result

    # =====================================================
    # CLOSE CONNECTION
    # =====================================================

    async def close(self):

        if self._session_context:

            await self._session_context.__aexit__(
                None,
                None,
                None,
            )

        if self._stdio_context:

            await self._stdio_context.__aexit__(
                None,
                None,
                None,
            )


# =========================================================
# TEST MCP CLIENT
# =========================================================

async def main():

    client = MCPClient(
        "mcp_server.py"
    )

    try:

        # Connect
        await client.connect()

        # Get tools
        tools = await client.list_tools()

        print("\n🔧 Available MCP Tools:\n")

        for tool in tools:

            print(
                f"- {tool.name}: "
                f"{tool.description}"
            )

    finally:

        await client.close()


if __name__ == "__main__":

    asyncio.run(main())