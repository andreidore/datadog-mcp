"""
Tests for monitor management tools (get, create, update, delete)
"""

import pytest
from unittest.mock import AsyncMock, patch
from datadog_mcp.tools import get_monitor, create_monitor, update_monitor, delete_monitor
from mcp.types import CallToolResult, TextContent


class TestGetMonitorTool:
    """Tests for get_monitor tool"""

    def test_get_monitor_definition(self):
        """Test get_monitor tool definition structure"""
        tool_def = get_monitor.get_tool_definition()
        assert tool_def.name == "get_monitor"
        assert "monitor" in tool_def.description.lower()
        assert tool_def.inputSchema["required"] == ["monitor_id"]

    @pytest.mark.asyncio
    async def test_get_monitor_success(self, sample_request, sample_monitor_data, mock_env_credentials):
        """Test successful get_monitor call"""
        sample_request.arguments = {"monitor_id": 250840562}

        with patch('datadog_mcp.tools.get_monitor.get_monitor', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = sample_monitor_data

            result = await get_monitor.handle_call(sample_request)

            assert isinstance(result, CallToolResult)
            assert result.isError is False
            assert len(result.content) > 0
            assert isinstance(result.content[0], TextContent)
            assert "250840562" in result.content[0].text
            assert "Test Monitor" in result.content[0].text

    @pytest.mark.asyncio
    async def test_get_monitor_missing_id(self, sample_request):
        """Test get_monitor with missing monitor_id"""
        sample_request.arguments = {}

        result = await get_monitor.handle_call(sample_request)

        assert result.isError is True
        assert "monitor_id is required" in result.content[0].text

    @pytest.mark.asyncio
    async def test_get_monitor_api_error(self, sample_request, mock_env_credentials):
        """Test get_monitor API error handling"""
        sample_request.arguments = {"monitor_id": 999999}

        with patch('datadog_mcp.tools.get_monitor.get_monitor', new_callable=AsyncMock) as mock_get:
            mock_get.side_effect = Exception("Monitor not found")

            result = await get_monitor.handle_call(sample_request)

            assert result.isError is True
            assert "Error" in result.content[0].text


class TestCreateMonitorTool:
    """Tests for create_monitor tool"""

    def test_create_monitor_definition(self):
        """Test create_monitor tool definition structure"""
        tool_def = create_monitor.get_tool_definition()
        assert tool_def.name == "create_monitor"
        assert "create" in tool_def.description.lower()
        assert set(tool_def.inputSchema["required"]) == {"name", "query", "monitor_type"}

    @pytest.mark.asyncio
    async def test_create_monitor_success(self, sample_request, sample_monitor_data, mock_env_credentials):
        """Test successful create_monitor call"""
        sample_request.arguments = {
            "name": "Test Monitor",
            "query": "avg(last_5m):avg:system.cpu{*} > 0.8",
            "monitor_type": "metric_alert",
            "message": "CPU high @slack-alerts",
            "tags": ["team:backend", "env:prod"],
            "thresholds": {"critical": 0.9, "warning": 0.8}
        }

        with patch('datadog_mcp.tools.create_monitor.create_monitor', new_callable=AsyncMock) as mock_create:
            mock_create.return_value = sample_monitor_data

            result = await create_monitor.handle_call(sample_request)

            assert isinstance(result, CallToolResult)
            assert result.isError is False
            assert "✅ Monitor Created" in result.content[0].text
            assert "Test Monitor" in result.content[0].text

    @pytest.mark.asyncio
    async def test_create_monitor_missing_required(self, sample_request):
        """Test create_monitor with missing required fields"""
        sample_request.arguments = {
            "name": "Test Monitor"
            # missing query and monitor_type
        }

        result = await create_monitor.handle_call(sample_request)

        assert result.isError is True
        assert "required" in result.content[0].text.lower()

    @pytest.mark.asyncio
    async def test_create_monitor_api_error(self, sample_request, mock_env_credentials):
        """Test create_monitor API error handling"""
        sample_request.arguments = {
            "name": "Bad Monitor",
            "query": "invalid query",
            "monitor_type": "metric_alert"
        }

        with patch('datadog_mcp.tools.create_monitor.create_monitor', new_callable=AsyncMock) as mock_create:
            mock_create.side_effect = Exception("Invalid query syntax")

            result = await create_monitor.handle_call(sample_request)

            assert result.isError is True
            assert "Error" in result.content[0].text


class TestUpdateMonitorTool:
    """Tests for update_monitor tool"""

    def test_update_monitor_definition(self):
        """Test update_monitor tool definition structure"""
        tool_def = update_monitor.get_tool_definition()
        assert tool_def.name == "update_monitor"
        assert "update" in tool_def.description.lower()
        assert tool_def.inputSchema["required"] == ["monitor_id"]

    @pytest.mark.asyncio
    async def test_update_monitor_success(self, sample_request, sample_monitor_data, mock_env_credentials):
        """Test successful update_monitor call"""
        sample_request.arguments = {
            "monitor_id": 250840562,
            "name": "Updated Monitor",
            "thresholds": {"critical": 0.95}
        }

        with patch('datadog_mcp.tools.update_monitor.update_monitor', new_callable=AsyncMock) as mock_update:
            mock_update.return_value = sample_monitor_data

            result = await update_monitor.handle_call(sample_request)

            assert isinstance(result, CallToolResult)
            assert result.isError is False
            assert "✅ Monitor" in result.content[0].text
            assert "Updated" in result.content[0].text

    @pytest.mark.asyncio
    async def test_update_monitor_missing_id(self, sample_request):
        """Test update_monitor with missing monitor_id"""
        sample_request.arguments = {"name": "Updated"}

        result = await update_monitor.handle_call(sample_request)

        assert result.isError is True
        assert "monitor_id is required" in result.content[0].text

    @pytest.mark.asyncio
    async def test_update_monitor_partial_fields(self, sample_request, sample_monitor_data, mock_env_credentials):
        """Test update_monitor preserves unspecified fields"""
        sample_request.arguments = {
            "monitor_id": 250840562,
            "message": "Updated message only"
        }

        with patch('datadog_mcp.tools.update_monitor.update_monitor', new_callable=AsyncMock) as mock_update:
            mock_update.return_value = sample_monitor_data

            result = await update_monitor.handle_call(sample_request)

            assert result.isError is False
            mock_update.assert_called_once()
            # Verify other fields were not passed
            call_args = mock_update.call_args
            assert call_args.kwargs["monitor_id"] == 250840562
            assert call_args.kwargs["message"] == "Updated message only"


class TestDeleteMonitorTool:
    """Tests for delete_monitor tool"""

    def test_delete_monitor_definition(self):
        """Test delete_monitor tool definition structure"""
        tool_def = delete_monitor.get_tool_definition()
        assert tool_def.name == "delete_monitor"
        assert "delete" in tool_def.description.lower()
        assert tool_def.inputSchema["required"] == ["monitor_id"]

    @pytest.mark.asyncio
    async def test_delete_monitor_success(self, sample_request, mock_env_credentials):
        """Test successful delete_monitor call"""
        sample_request.arguments = {"monitor_id": 250840562}

        delete_response = {"status": "deleted", "monitor_id": "250840562"}

        with patch('datadog_mcp.tools.delete_monitor.delete_monitor', new_callable=AsyncMock) as mock_delete:
            mock_delete.return_value = delete_response

            result = await delete_monitor.handle_call(sample_request)

            assert isinstance(result, CallToolResult)
            assert result.isError is False
            assert "✅ Monitor Deleted" in result.content[0].text
            assert "250840562" in result.content[0].text

    @pytest.mark.asyncio
    async def test_delete_monitor_missing_id(self, sample_request):
        """Test delete_monitor with missing monitor_id"""
        sample_request.arguments = {}

        result = await delete_monitor.handle_call(sample_request)

        assert result.isError is True
        assert "monitor_id is required" in result.content[0].text

    @pytest.mark.asyncio
    async def test_delete_monitor_with_force(self, sample_request, mock_env_credentials):
        """Test delete_monitor with force flag"""
        sample_request.arguments = {
            "monitor_id": 250840562,
            "force": True
        }

        delete_response = {"status": "deleted", "monitor_id": "250840562"}

        with patch('datadog_mcp.tools.delete_monitor.delete_monitor', new_callable=AsyncMock) as mock_delete:
            mock_delete.return_value = delete_response

            result = await delete_monitor.handle_call(sample_request)

            assert result.isError is False
            # Verify force flag was passed
            call_args = mock_delete.call_args
            assert call_args.kwargs["force"] is True
