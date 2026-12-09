"""Root fixtures shared by all tests in this repo."""

import pytest

pytest_plugins = "pytest_homeassistant_custom_component"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Load this repo's custom_components as real integrations in tests."""
    yield
