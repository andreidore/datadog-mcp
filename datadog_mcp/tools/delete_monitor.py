"""
Delete monitor tool
"""

import logging
from typing import Any, Dict

from mcp.types import CallToolRequest, CallToolResult, Tool, TextContent

logger = logging.getLogger(__name__)

from ..utils.datadog_client import delete_monitor


def get_tool_definition() -> Tool:
    """Get the tool definition for delete_monitor."""
    return Tool(
        name="delete_monitor",
        description="Delete a monitor from Datadog by ID.",
        inputSchema={
            "type": "object",
            "properties": {
                "monitor_id": {
                    "type": "integer",
                    "description": "The ID of the monitor to delete",
                },
                "force": {
                    "type": "boolean",
                    "description": "Force delete even if monitor is referenced by other resources (default: false)",
                },
            },
            "additionalProperties": False,
            "required": ["monitor_id"],
        },
    )


async def handle_call(request: CallToolRequest) -> CallToolResult:
    """Handle the delete_monitor tool call."""
    try:
        args = request.arguments or {}

        monitor_id = args.get("monitor_id")
        if not monitor_id:
            return CallToolResult(
                content=[TextContent(type="text", text="Error: monitor_id is required")],
                isError=True,
            )

        force = args.get("force", False)

        # Delete monitor
        result = await delete_monitor(monitor_id=monitor_id, force=force)

        # Format output
        content = f"✅ Monitor Deleted\n"
        content += "=" * 60 + "\n\n"
        content += f"Monitor ID: {monitor_id}\n"
        content += f"Status: {result.get('status')}\n"

        return CallToolResult(
            content=[TextContent(type="text", text=content)],
            isError=False,
        )

    except Exception as e:
        logger.error(f"Error in delete_monitor: {e}")
        return CallToolResult(
            content=[TextContent(type="text", text=f"Error: {str(e)}")],
            isError=True,
        )
