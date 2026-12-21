import importlib.metadata
import sysconfig

import pytest


def test_package_is_typed():
    site_packages = sysconfig.get_path("purelib")
    installed = list(
        importlib.metadata.Distribution.discover(
            name="scrapy-rotating-proxies-ng", path=[site_packages]
        )
    )
    if not installed:
        pytest.skip("the package is not installed")

    dist = installed[0]
    files = {str(f) for f in dist.files or []}
    if "rotating_proxies/__init__.py" not in files:
        pytest.skip("the package is installed in editable mode")

    assert "rotating_proxies/py.typed" in files
    assert "Typing :: Typed" in dist.metadata.get_all("Classifier", [])
