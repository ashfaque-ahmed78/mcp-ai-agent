import asyncio
import requests

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Tool,
    TextContent,
    ListToolsResult,
    CallToolResult,
)


# ============================================================
# 1. LIST AVAILABLE TOOLS
# ============================================================

async def list_tools(request_context, params):

    return ListToolsResult(
        tools=[

            # -------------------------
            # ADD
            # -------------------------

            Tool(
                name="add",
                description="Add two numbers together.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "a": {
                            "type": "number",
                            "description": "First number"
                        },
                        "b": {
                            "type": "number",
                            "description": "Second number"
                        },
                    },
                    "required": ["a", "b"],
                },
            ),

            # -------------------------
            # SUBTRACT
            # -------------------------

            Tool(
                name="subtract",
                description="Subtract the second number from the first number.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "a": {
                            "type": "number",
                            "description": "First number"
                        },
                        "b": {
                            "type": "number",
                            "description": "Second number"
                        },
                    },
                    "required": ["a", "b"],
                },
            ),

            # -------------------------
            # MULTIPLY
            # -------------------------

            Tool(
                name="multiply",
                description="Multiply two numbers together.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "a": {
                            "type": "number",
                            "description": "First number"
                        },
                        "b": {
                            "type": "number",
                            "description": "Second number"
                        },
                    },
                    "required": ["a", "b"],
                },
            ),

            # -------------------------
            # DIVIDE
            # -------------------------

            Tool(
                name="divide",
                description="Divide the first number by the second number.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "a": {
                            "type": "number",
                            "description": "First number"
                        },
                        "b": {
                            "type": "number",
                            "description": "Second number"
                        },
                    },
                    "required": ["a", "b"],
                },
            ),

            # -------------------------
            # WEATHER
            # -------------------------

            Tool(
                name="get_weather",
                description="Get the current weather information for a city.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "city": {
                            "type": "string",
                            "description": "Name of the city"
                        }
                    },
                    "required": ["city"],
                },
            ),
        ]
    )


# ============================================================
# 2. EXECUTE TOOLS
# ============================================================

async def call_tool(request_context, params):

    tool_name = params.name
    arguments = params.arguments

    # ========================================================
    # ADD
    # ========================================================

    if tool_name == "add":

        a = arguments["a"]
        b = arguments["b"]

        result = a + b

    # ========================================================
    # SUBTRACT
    # ========================================================

    elif tool_name == "subtract":

        a = arguments["a"]
        b = arguments["b"]

        result = a - b

    # ========================================================
    # MULTIPLY
    # ========================================================

    elif tool_name == "multiply":

        a = arguments["a"]
        b = arguments["b"]

        result = a * b

    # ========================================================
    # DIVIDE
    # ========================================================

    elif tool_name == "divide":

        a = arguments["a"]
        b = arguments["b"]

        if b == 0:
            raise ValueError(
                "Cannot divide by zero."
            )

        result = a / b

    # ========================================================
    # WEATHER
    # ========================================================

    elif tool_name == "get_weather":

        city = arguments["city"]

        # ----------------------------------------------------
        # STEP 1: Find city coordinates
        # ----------------------------------------------------

        geocode_url = (
            "https://geocoding-api.open-meteo.com/v1/search"
        )

        geocode_params = {
            "name": city,
            "count": 1,
            "language": "en",
            "format": "json",
        }

        geocode_response = requests.get(
            geocode_url,
            params=geocode_params,
            timeout=10,
        )

        geocode_response.raise_for_status()

        geocode_data = geocode_response.json()

        if "results" not in geocode_data:

            raise ValueError(
                f"City not found: {city}"
            )

        location = geocode_data["results"][0]

        latitude = location["latitude"]
        longitude = location["longitude"]

        # ----------------------------------------------------
        # STEP 2: Get weather information
        # ----------------------------------------------------

        weather_url = (
            "https://api.open-meteo.com/v1/forecast"
        )

        weather_params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": (
                "temperature_2m,"
                "relative_humidity_2m,"
                "wind_speed_10m,"
                "weather_code"
            ),
            "timezone": "auto",
        }

        weather_response = requests.get(
            weather_url,
            params=weather_params,
            timeout=10,
        )

        weather_response.raise_for_status()

        weather_data = weather_response.json()

        current = weather_data["current"]

        # ----------------------------------------------------
        # STEP 3: Prepare result
        # ----------------------------------------------------

        result = {
            "city": location["name"],
            "country": location.get("country"),
            "temperature": current["temperature_2m"],
            "humidity": current["relative_humidity_2m"],
            "wind_speed": current["wind_speed_10m"],
            "weather_code": current["weather_code"],
        }

    # ========================================================
    # UNKNOWN TOOL
    # ========================================================

    else:

        raise ValueError(
            f"Unknown tool: {tool_name}"
        )

    # ========================================================
    # RETURN RESULT TO MCP CLIENT
    # ========================================================

    return CallToolResult(
        content=[
            TextContent(
                type="text",
                text=str(result),
            )
        ]
    )


# ============================================================
# 3. CREATE MCP SERVER
# ============================================================

server = Server(
    "calculator-weather-server",
    version="1.0.0",
    on_list_tools=list_tools,
    on_call_tool=call_tool,
)


# ============================================================
# 4. RUN MCP SERVER
# ============================================================

async def main():

    async with stdio_server() as (
        read_stream,
        write_stream,
    ):

        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(),
        )


# ============================================================
# 5. ENTRY POINT
# ============================================================

if __name__ == "__main__":

    asyncio.run(main())