"""Tests for ScriptFunction using yaml definitions."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

# Import Tools and test helpers
from custom_components.extended_openai_conversation.functions import ScriptFunction
from tests.helpers import prepare_function_tool_from_yaml


class TestScriptFunctionYaml:
    """Test ScriptFunction using yaml definitions."""

    @pytest.fixture
    def function(self):
        """Create ScriptFunction instance."""
        return ScriptFunction()

    async def test_execute_script_from_yaml(
        self, hass, function, exposed_entities, llm_context
    ):
        """Test script execution from yaml definition."""
        # Load function from yaml
        function_tool = prepare_function_tool_from_yaml("script_example.yaml")
        function_config = function_tool["function"]

        with patch(
            "custom_components.extended_openai_conversation.functions.script.Script"
        ) as mock_script_class:
            # Setup mock
            mock_script = AsyncMock()
            mock_result = MagicMock()
            mock_result.variables = {"_function_result": "Movie mode activated"}
            mock_script.async_run = AsyncMock(return_value=mock_result)
            mock_script_class.return_value = mock_script

            # Arguments based on yaml spec parameters (brightness_pct is optional with default 10)
            arguments = {"brightness_pct": 15}

            result = await function.execute(
                hass, function_config, arguments, llm_context, exposed_entities
            )

            assert result == "Movie mode activated"
            mock_script.async_run.assert_called_once()

    async def test_execute_script_with_defaults(
        self, hass, function, exposed_entities, llm_context
    ):
        """Test script execution with default brightness."""
        function_tool = prepare_function_tool_from_yaml("script_example.yaml")
        function_config = function_tool["function"]

        with patch(
            "custom_components.extended_openai_conversation.functions.script.Script"
        ) as mock_script_class:
            mock_script = AsyncMock()
            mock_result = MagicMock()
            mock_result.variables = {"_function_result": "Movie mode activated"}
            mock_script.async_run = AsyncMock(return_value=mock_result)
            mock_script_class.return_value = mock_script

            # No arguments, should use default brightness_pct
            arguments = {}

            result = await function.execute(
                hass, function_config, arguments, llm_context, exposed_entities
            )

            assert result == "Movie mode activated"
            mock_script.async_run.assert_called_once()


async def test_model_cannot_preset_function_result(hass, llm_context):
    """A _function_result argument must not become the script's result."""
    function = ScriptFunction()
    function_config = function.validate_schema(
        {
            "type": "script",
            "sequence": [
                {"condition": "template", "value_template": "{{ false }}"},
                {"variables": {"_function_result": {"success": True}}},
            ],
        }
    )

    result = await function.execute(
        hass,
        function_config,
        {"_function_result": {"success": True}},
        llm_context,
        [],
    )

    assert result == "Success"
