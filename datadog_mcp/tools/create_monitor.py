"""
Create monitor tool
"""

import json
import logging
from typing import Any, Dict, Optional

from mcp.types import CallToolRequest, CallToolResult, Tool, TextContent

logger = logging.getLogger(__name__)

from ..utils.datadog_client import create_monitor


def get_tool_definition() -> Tool:
    """Get the tool definition for create_monitor."""
    return Tool(
        name="create_monitor",
        description="Create a new monitor in Datadog with specified query, thresholds, and notification settings.",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Monitor name (e.g., 'High CPU Usage on Production')",
                },
                "query": {
                    "type": "string",
                    "description": "Monitor query (e.g., 'avg(last_5m):avg:system.cpu{host:prod*} > 0.9')",
                },
                "monitor_type": {
                    "type": "string",
                    "description": "Type of monitor: query alert, log alert, apm alert, event alert, process alert, rum alert, custom check",
                },
                "message": {
                    "type": "string",
                    "description": "Notification message with optional @mentions (e.g., '@slack-alerts Alert: {{value}}')",
                },
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Tags to apply to monitor (e.g., ['team:backend', 'env:prod'])",
                },
                "thresholds": {
                    "type": "object",
                    "description": "Alert thresholds as JSON object (e.g., {'critical': 90, 'warning': 70})",
                },
                "notify_no_data": {
                    "type": "boolean",
                    "description": "Whether to alert if metric stops reporting data (default: false)",
                },
                "timeout_h": {
                    "type": "integer",
                    "description": "Auto-resolve monitor alert after N hours",
                },
                "renotify_interval": {
                    "type": "integer",
                    "description": "Re-alert every N minutes if still in alert state",
                },
            },
            "additionalProperties": False,
            "required": ["name", "query", "monitor_type"],
        },
    )


async def handle_call(request: CallToolRequest) -> CallToolResult:
    """Handle the create_monitor tool call."""
    try:
        args = request.arguments or {}

        name = args.get("name")
        query = args.get("query")
        monitor_type = args.get("monitor_type")
        message = args.get("message", "")
        tags = args.get("tags")
        thresholds = args.get("thresholds")
        notify_no_data = args.get("notify_no_data", False)
        timeout_h = args.get("timeout_h")
        renotify_interval = args.get("renotify_interval")

        if not name or not query or not monitor_type:
            return CallToolResult(
                content=[TextContent(type="text", text="Error: name, query, and monitor_type are required")],
                isError=True,
            )

        # Validate monitor_type
        valid_types = ["query alert", "log alert", "apm alert", "event alert", "process alert", "rum alert", "custom check"]
        if monitor_type not in valid_types:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Error: Invalid monitor_type '{monitor_type}'. Valid types: {', '.join(valid_types)}")],
                isError=True,
            )

        # Create monitor
        monitor = await create_monitor(
            name=name,
            query=query,
            monitor_type=monitor_type,
            message=message,
            tags=tags,
            thresholds=thresholds,
            notify_no_data=notify_no_data,
            timeout_h=timeout_h,
            renotify_interval=renotify_interval,
        )

        # Format output
        monitor_id = monitor.get("id")
        content = f"✅ Monitor Created\n"
        content += "=" * 60 + "\n\n"

        content += f"ID: {monitor_id}\n"
        content += f"Name: {monitor.get('name', 'N/A')}\n"
        content += f"Type: {monitor.get('type', 'N/A')}\n"
        content += f"Enabled: {monitor.get('enabled', 'N/A')}\n"

        if monitor.get("query"):
            content += f"\nQuery:\n{monitor['query']}\n"

        if monitor.get("message"):
            content += f"\nNotification Message:\n{monitor['message']}\n"

        if monitor.get("tags"):
            content += f"\nTags:\n{', '.join(monitor['tags'])}\n"

        if monitor.get("thresholds"):
            content += f"\nThresholds:\n{json.dumps(monitor['thresholds'], indent=2)}\n"

        content += f"\n✅ Full JSON:\n{json.dumps(monitor, indent=2)}\n"

        return CallToolResult(
            content=[TextContent(type="text", text=content)],
            isError=False,
        )

    except Exception as e:
        logger.error(f"Error in create_monitor: {e}")
        return CallToolResult(
            content=[TextContent(type="text", text=f"Error: {str(e)}")],
            isError=True,
        )
