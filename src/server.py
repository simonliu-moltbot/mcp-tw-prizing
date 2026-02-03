import sys
import os
import asyncio
from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server import NotificationOptions, Server
from mcp.server.stdio import stdio_server

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    import logic
except ImportError:
    logic = None
    print("Warning: logic.py not found", file=sys.stderr)

server = Server("mcp-tw-prizing")

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    """List available tools."""
    return [
        types.Tool(
            name="get_taiwan_lottery_latest",
            description="獲取台灣彩券最新開獎概況 (威力彩、大樂透、今彩539)",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
        types.Tool(
            name="search_lottery_by_name",
            description="查詢特定彩券項目的開獎號碼",
            inputSchema={
                "type": "object",
                "properties": {
                    "game_name": {
                        "type": "string",
                        "description": "遊戲名稱 (例如：威力彩、大樂透、今彩539)",
                    },
                },
                "required": ["game_name"],
            },
        ),
    ]

@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
    """Handle tool calls."""
    if not logic:
        return [types.TextContent(type="text", text="Error: Logic module missing")]

    if name == "get_taiwan_lottery_latest":
        result = logic.get_lotto_results()
        return [types.TextContent(type="text", text=str(result))]
    
    elif name == "search_lottery_by_name":
        game_name = arguments.get("game_name")
        result = logic.search_prize(game_name)
        return [types.TextContent(type="text", text=str(result))]
    
    else:
        raise ValueError(f"Unknown tool: {name}")

async def main():
    # Run the server using stdin/stdout streams
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="mcp-tw-prizing",
                server_version="0.1.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )

if __name__ == "__main__":
    asyncio.run(main())
