import asyncio
from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq
from langchain_core.messages import ToolMessage

from mcp_client import MCPClient
from agent_tools import create_mcp_tools


async def main():

    # =====================================================
    # 1. CREATE MCP CLIENT
    # =====================================================

    mcp_client = MCPClient(
        "mcp_server.py"
    )

    try:

        # =================================================
        # 2. CONNECT TO MCP SERVER
        # =================================================

        await mcp_client.connect()

        # =================================================
        # 3. DISCOVER MCP TOOLS
        # =================================================

        await mcp_client.list_tools()

        # =================================================
        # 4. CONVERT MCP TO LANGCHAIN TOOLS
        # =================================================

        tools = create_mcp_tools(
            mcp_client
        )

        print("\n🔧 MCP Tools Loaded:")

        for tool in tools:
            print(f"- {tool.name}")

        # =================================================
        # 5. CREATE LLM
        # =================================================

        llm = ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0,
        )

        # =================================================
        # 6. BIND TOOLS
        # =================================================

        llm_with_tools = llm.bind_tools(
            tools
        )

        # =================================================
        # 7. CHAT LOOP
        # =================================================

        while True:

            user_input = input(
                "\nYou: "
            )

            if user_input.lower() in [
                "exit",
                "quit",
                "q",
            ]:
                break

            # =============================================
            # ASK LLM
            # =============================================

            response = await llm_with_tools.ainvoke(
                user_input
            )

            # =============================================
            # NO TOOL NEEDED
            # =============================================

            if not response.tool_calls:

                print(
                    f"\nAI: {response.content}"
                )

                continue

            # =============================================
            # TOOL CALLS
            # =============================================

            tool_messages = []

            for tool_call in response.tool_calls:

                tool_name = tool_call["name"]

                tool_args = tool_call["args"]

                tool_call_id = tool_call["id"]

                print(
                    f"\n🔧 Calling tool: "
                    f"{tool_name}"
                )

                print(
                    f"Arguments: "
                    f"{tool_args}"
                )

                # =========================================
                # FIND TOOL
                # =========================================

                selected_tool = next(
                    tool
                    for tool in tools
                    if tool.name == tool_name
                )

                # =========================================
                # EXECUTE TOOL
                # =========================================

                tool_result = await selected_tool.ainvoke(
                    tool_args
                )

                print(
                    f"Tool Result: "
                    f"{tool_result}"
                )

                # =========================================
                # CREATE TOOL MESSAGE
                # =========================================

                tool_message = ToolMessage(
                    content=str(tool_result),
                    tool_call_id=tool_call_id,
                )

                tool_messages.append(
                    tool_message
                )

            # =============================================
            # SEND TOOL RESULT BACK TO LLM
            # =============================================

            final_response = await llm.ainvoke(
                [
                    response,
                    *tool_messages,
                ]
            )

            print(
                f"\nAI: "
                f"{final_response.content}"
            )

    finally:

        # =================================================
        # CLOSE MCP
        # =================================================

        await mcp_client.close()


if __name__ == "__main__":

    asyncio.run(main())