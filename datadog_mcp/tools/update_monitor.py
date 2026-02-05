"""
Update monitor tool
"""

import json
import logging
from typing import Any, Dict, Optional

from mcp.types import CallToolRequest, CallToolResult, Tool, TextContent

logger = logging.getLogger(__name__)

from ..utils.datadog_client import update_monitor


def get_tool_definition() -> Tool:
    """Get the tool definition for update_monitor."""
    return Tool(
        name="update_monitor",
        description="Update an existing monitor in Datadog with new query, thresholds, message, or tags.",
        inputSchema={
            "type": "object",
            "properties": {
                "monitor_id": {
                    "type": "integer",
                    "description": "The ID of the monitor to update",
                },
                "name": {
                    "type": "string",
                    "description": "New monitor name (optional)",
                },
                "query": {
                    "type": "string",
                    "description": "New monitor query (optional)",
                },
                "message": {
                    "type": "string",
                    "description": "New notification message (optional)",
                },
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "New tags list (optional)",
                },
                "thresholds": {
                    "type": "object",
                    "description": "New thresholds as JSON object (optional)",
                },
                "enabled": {
                    "type": "boolean",
                    "description": "Enable or disable the monitor (optional)",
                },
            },
            "additionalProperties": False,
            "required": ["monitor_id"],
        },
    )


async def handle_call(request: CallToolRequest) -> CallToolResult:
    """Handle the update_monitor tool call."""
    try:
        args = request.arguments or {}

        monitor_id = args.get("monitor_id")
        if not monitor_id:
            return CallToolResult(
                content=[TextContent(type="text", text="Error: monitor_id is required")],
                isError=True,
            )

        name = args.get("name")
        query = args.get("query")
        message = args.get("message")
        tags = args.get("tags")
        thresholds = args.get("thresholds")
        enabled = args.get("enabled")

        # Update monitor
        monitor = await update_monitor(
            monitor_id=monitor_id,
            name=name,
            query=query,
            message=message,
            tags=tags,
            thresholds=thresholds,
            enabled=enabled,
        )

        # Format output
        content = f"✅ Monitor {monitor_id} Updated\n"
        content += "=" * 60 + "\n\n"

        content += f"ID: {monitor.get('id')}\n"
        content += f"Name: {monitor.get('name', 'N/A')}\n"
        content += f"Type: {monitor.get('type', 'N/A')}\n"
        content += f"Status: {monitor.get('overall_state', 'N/A')}\n"
        content += f"Enabled: {monitor.get('enabled', 'N/A')}\n"

        if monitor.get("query"):
            content += f"\nQuery:\n{monitor['query']}\n"

        if monitor.get("message"):
            content += f"\nNotification Message:\n{monitor['message']}\n"

        if monitor.get("tags"):
            content += f"\nTags:\n{', '.join(monitor['tags'])}\n"

        if monitor.get("thresholds"):
            content += f"\nThresholds:\n{json.dumps(monitor['thresholds'], indent=2)}\n"

        if monitor.get("modified_at"):
            content += f"\nModified: {monitor['modified_at']}\n"

        content += f"\n✅ Full JSON:\n{json.dumps(monitor, indent=2)}\n"

        return CallToolResult(
            content=[TextContent(type="text", text=content)],
            isError=False,
        )

    except Exception as e:
        logger.error(f"Error in update_monitor: {e}")
        return CallToolResult(
            content=[TextContent(type="text", text=f"Error: {str(e)}")],
            isError=True,
        )
