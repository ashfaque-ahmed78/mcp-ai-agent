import streamlit as st
import asyncio
from dotenv import load_dotenv
load_dotenv()


from typing import Annotated, TypedDict

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

from mcp_client import MCPClient
from agent_tools import create_mcp_tools


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="MCP AI Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# CSS
# =========================================================

st.markdown(
    """
    <style>

    /* =========================
       APP
       ========================= */

    .stApp {
        background-color: #0e1117;
    }

    /* =========================
       SIDEBAR
       ========================= */

    section[data-testid="stSidebar"] {
        background-color: #111827;
    }

    /* =========================
       TITLES
       ========================= */

    h1 {
        font-size: 38px !important;
        font-weight: 700 !important;
    }

    /* =========================
       TOOL CONTAINERS
       ========================= */

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #161d29;
        border-color: #293548;
        border-radius: 12px;
    }

    /* =========================
       CHAT INPUT
       ========================= */

    div[data-testid="stChatInput"] {
        border-radius: 12px;
    }

    /* =========================
       BUTTON
       ========================= */

    .stButton > button {
        border-radius: 10px;
    }

    /* =========================
       CAPTION
       ========================= */

    .subtitle {
        color: #9ca3af;
        font-size: 16px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# AGENT STATE
# =========================================================

class AgentState(TypedDict):

    messages: Annotated[
        list,
        add_messages
    ]


# =========================================================
# RUN MCP + LANGGRAPH AGENT
# =========================================================

async def run_agent(user_input):

    # -----------------------------------------------------
    # CONNECT MCP SERVER
    # -----------------------------------------------------

    client = MCPClient(
        "mcp_server.py"
    )

    try:

        await client.connect()

        # -------------------------------------------------
        # GET MCP TOOLS
        # -------------------------------------------------

        await client.list_tools()

        # -------------------------------------------------
        # CONVERT MCP TO LANGCHAIN TOOLS
        # -------------------------------------------------

        tools = create_mcp_tools(
            client
        )

        # -------------------------------------------------
        # CREATE LLM
        # -------------------------------------------------

        llm = ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0,
        )

        # -------------------------------------------------
        # BIND TOOLS
        # -------------------------------------------------

        llm_with_tools = llm.bind_tools(
            tools
        )

        # -------------------------------------------------
        # LLM NODE
        # -------------------------------------------------

        async def call_llm(state):

            response = await llm_with_tools.ainvoke(
                state["messages"]
            )

            return {
                "messages": [response]
            }

        # -------------------------------------------------
        # ROUTER
        # -------------------------------------------------

        def should_continue(state):

            last_message = state["messages"][-1]

            if last_message.tool_calls:

                return "tools"

            return END

        # -------------------------------------------------
        # TOOL NODE
        # -------------------------------------------------

        tool_node = ToolNode(
            tools
        )

        # -------------------------------------------------
        # CREATE GRAPH
        # -----------------------------------------------------

        graph = StateGraph(
            AgentState
        )

        # -------------------------------------------------
        # ADD NODES
        # -------------------------------------------------

        graph.add_node(
            "llm",
            call_llm
        )

        graph.add_node(
            "tools",
            tool_node
        )

        # -------------------------------------------------
        # EDGES
        # -------------------------------------------------

        graph.add_edge(
            START,
            "llm"
        )

        graph.add_conditional_edges(
            "llm",
            should_continue
        )

        graph.add_edge(
            "tools",
            "llm"
        )

        # -------------------------------------------------
        # COMPILE
        # -------------------------------------------------

        app = graph.compile()

        # -------------------------------------------------
        # RUN
        # -------------------------------------------------

        result = await app.ainvoke(
            {
                "messages": [
                    HumanMessage(
                        content=user_input
                    )
                ]
            }
        )

        # -------------------------------------------------
        # FINAL RESPONSE
        # -------------------------------------------------

        final_message = result["messages"][-1]

        return final_message.content

    finally:

        # -------------------------------------------------
        # CLOSE MCP
        # -------------------------------------------------

        await client.close()


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.title("🤖 MCP Agent")

    st.success(
        "🟢 MCP Server Connected"
    )

    st.divider()

    st.subheader(
        "🔧 Available Tools"
    )

    # -----------------------------------------------------
    # ADD
    # -----------------------------------------------------

    with st.container(border=True):

        st.write("➕ **Add**")

        st.caption(
            "Add two numbers together"
        )

    # -----------------------------------------------------
    # SUBTRACT
    # -----------------------------------------------------

    with st.container(border=True):

        st.write("➖ **Subtract**")

        st.caption(
            "Subtract two numbers"
        )

    # -----------------------------------------------------
    # MULTIPLY
    # -----------------------------------------------------

    with st.container(border=True):

        st.write("✖️ **Multiply**")

        st.caption(
            "Multiply two numbers"
        )

    # -----------------------------------------------------
    # DIVIDE
    # -----------------------------------------------------

    with st.container(border=True):

        st.write("➗ **Divide**")

        st.caption(
            "Divide two numbers"
        )

    # -----------------------------------------------------
    # WEATHER
    # -----------------------------------------------------

    with st.container(border=True):

        st.write("🌤️ **Weather**")

        st.caption(
            "Get current weather information"
        )

    st.divider()

    # -----------------------------------------------------
    # MODEL
    # -----------------------------------------------------

    st.subheader(
        "🧠 AI Model"
    )

    st.info(
        "GPT-OSS-120B"
    )

    # -----------------------------------------------------
    # WORKFLOW
    # -----------------------------------------------------

    st.subheader(
        "🔄 Workflow"
    )

    st.code(
        """User
 ↓
LLM
 ↓
LangGraph
 ↓
MCP Client
 ↓
MCP Server
 ↓
Tool
 ↓
LLM
 ↓
Answer""",
        language="text"
    )

    st.divider()

    # -----------------------------------------------------
    # CLEAR CHAT
    # -----------------------------------------------------

    if st.button(
        "🧹 Clear Chat",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.rerun()


# =========================================================
# MAIN HEADER
# =========================================================

st.title(
    "🤖 MCP AI Agent"
)

st.caption(
    "GPT-OSS-120B • LangGraph • Model Context Protocol"
)


# =========================================================
# WELCOME MESSAGE
# =========================================================

if "messages" not in st.session_state:

    st.session_state.messages = []


if len(st.session_state.messages) == 0:

    st.info(
        """
        👋 **Welcome to MCP AI Agent!**

        I'm your MCP-powered AI Agent.

        You can ask me:

        • 🧮 Mathematical calculations

        • 🌤️ Current weather

        • 🔧 Tool-based tasks

        • 🤖 General questions
        """
    )


# =========================================================
# DISPLAY CHAT HISTORY
# =========================================================

for message in st.session_state.messages:

    with st.chat_message(
        message["role"]
    ):

        st.markdown(
            message["content"]
        )


# =========================================================
# CHAT INPUT
# =========================================================

user_input = st.chat_input(
    "💬 Ask your MCP AI Agent..."
)


# =========================================================
# PROCESS USER INPUT
# =========================================================

if user_input:

    # -----------------------------------------------------
    # SAVE USER MESSAGE
    # -----------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input,
        }
    )

    # -----------------------------------------------------
    # DISPLAY USER MESSAGE
    # -----------------------------------------------------

    with st.chat_message("user"):

        st.markdown(
            user_input
        )

    # -----------------------------------------------------
    # AI RESPONSE
    # -----------------------------------------------------

    with st.chat_message("assistant"):

        with st.spinner(
            "🤖 Agent is thinking..."
        ):

            try:

                answer = asyncio.run(
                    run_agent(
                        user_input
                    )
                )

                # Display answer

                st.markdown(
                    answer
                )

                # Save answer

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                    }
                )

            except Exception as e:

                st.error(
                    f"❌ Error: {e}"
                )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "MCP AI Agent • GPT-OSS-120B • LangGraph • MCP"
)