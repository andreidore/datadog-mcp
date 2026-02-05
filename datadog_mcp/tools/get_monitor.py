"""
Get monitor by ID tool
"""

import json
import logging
from typing import Any, Dict

from mcp.types import CallToolRequest, CallToolResult, Tool, TextContent

logger = logging.getLogger(__name__)

from ..utils.datadog_client import get_monitor


def get_tool_definition() -> Tool:
    """Get the tool definition for get_monitor."""
    return Tool(
        name="get_monitor",
        description="Get details of a specific monitor by ID from Datadog.",
        inputSchema={
            "type": "object",
            "properties": {
                "monitor_id": {
                    "type": "integer",
                    "description": "The ID of the monitor to retrieve (e.g., 250840562)",
                },
            },
            "additionalProperties": False,
            "required": ["monitor_id"],
        },
    )


async def handle_call(request: CallToolRequest) -> CallToolResult:
    """Handle the get_monitor tool call."""
    try:
        args = request.arguments or {}

        monitor_id = args.get("monitor_id")
        if not monitor_id:
            return CallToolResult(
                content=[TextContent(type="text", text="Error: monitor_id is required")],
                isError=True,
            )

        # Fetch monitor details
        monitor = await get_monitor(monitor_id)

        # Format output
        content = f"Monitor {monitor_id} Details\n"
        content += "=" * 60 + "\n\n"

        content += f"Name: {monitor.get('name', 'N/A')}\n"
        content += f"Type: {monitor.get('type', 'N/A')}\n"
        content += f"Status: {monitor.get('overall_state', 'N/A')}\n"
        content += f"Enabled: {monitor.get('enabled', 'N/A')}\n"

        if monitor.get('query'):
            content += f"\nQuery:\n{monitor['query']}\n"

        if monitor.get('message'):
            content += f"\nNotification Message:\n{monitor['message']}\n"

        if monitor.get('tags'):
            content += f"\nTags:\n{', '.join(monitor['tags'])}\n"

        if monitor.get('thresholds'):
            content += f"\nThresholds:\n{json.dumps(monitor['thresholds'], indent=2)}\n"

        if monitor.get('created_at'):
            content += f"\nCreated: {monitor['created_at']}\n"

        if monitor.get('modified_at'):
            content += f"Modified: {monitor['modified_at']}\n"

        content += f"\n✅ Full JSON:\n{json.dumps(monitor, indent=2)}\n"

        return CallToolResult(
            content=[TextContent(type="text", text=content)],
            isError=False,
        )

    except Exception as e:
        logger.error(f"Error in get_monitor: {e}")
        return CallToolResult(
            content=[TextContent(type="text", text=f"Error: {str(e)}")],
            isError=True,
        )
