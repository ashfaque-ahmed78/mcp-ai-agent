# 🤖 MCP AI Agent

> An intelligent tool-using AI Agent built with **GPT-OSS-120B, LangGraph, LangChain, and Model Context Protocol (MCP)**.

This project demonstrates how an AI agent can dynamically discover and use external tools through an MCP Server.

The agent can perform mathematical operations and retrieve current weather information while maintaining a clean separation between the AI application and external tools.

---

## 🚀 Features

- 🤖 GPT-OSS-120B powered AI Agent
- 🔌 Model Context Protocol (MCP) integration
- 🧠 LangGraph agent workflow
- 🔧 Dynamic MCP tool discovery
- ➕ Addition
- ➖ Subtraction
- ✖️ Multiplication
- ➗ Division
- 🌤️ Current weather information
- 💬 Natural language interaction
- 🖥️ Streamlit Web UI
- 🔄 LLM → Tool → LLM workflow
- 🧩 Modular MCP Client and MCP Server architecture

---

## 🏗️ Architecture

```text
                        USER
                          │
                          ▼
                 ┌─────────────────┐
                 │  Streamlit UI   │
                 └────────┬────────┘
                          │
                          ▼
                 ┌─────────────────┐
                 │   GPT-OSS-120B  │
                 │      LLM        │
                 └────────┬────────┘
                          │
                          ▼
                 ┌─────────────────┐
                 │    LangGraph    │
                 │  Agent Workflow │
                 └────────┬────────┘
                          │
                          ▼
                 ┌─────────────────┐
                 │    MCP Client   │
                 └────────┬────────┘
                          │
                          │ MCP Protocol
                          ▼
                 ┌─────────────────┐
                 │    MCP Server   │
                 └────────┬────────┘
                          │
             ┌────────────┼────────────┐
             ▼            ▼            ▼
           Math        Weather      Other Tools
           Tools         Tool        (Extensible)
             │            │
             └────────────┼────────────┘
                          ▼
                 Tool Execution Result
                          │
                          ▼
                 ┌─────────────────┐
                 │   GPT-OSS-120B  │
                 │ Final Response   │
                 └────────┬────────┘
                          │
                          ▼
                         USER
