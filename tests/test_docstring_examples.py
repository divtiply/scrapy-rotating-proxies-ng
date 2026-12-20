import inspect
import textwrap

import pytest
from scrapy.http.request import Request
from scrapy.http.response import Response

from rotating_proxies.middlewares import BanDetectionMiddleware


def indent_of(line):
    return len(line) - len(line.lstrip())


def literal_blocks(docstring):
    """Return the code blocks of a docstring: the indented text after a ``::``."""
    lines = inspect.cleandoc(docstring).splitlines()
    blocks = []
    i = 0
    while i < len(lines):
        if not lines[i].rstrip().endswith("::"):
            i += 1
            continue
        indent = indent_of(lines[i])
        i += 1
        block = []
        while i < len(lines) and (not lines[i].strip() or indent_of(lines[i]) > indent):
            block.append(lines[i])
            i += 1
        blocks.append(textwrap.dedent("\n".join(block)).strip("\n"))
    return blocks


def examples():
    """Return the code examples in the BanDetectionMiddleware docstring."""
    docstring = BanDetectionMiddleware.__doc__
    assert docstring is not None
    return [block for block in literal_blocks(docstring) if block]


def run_example(first_line):
    block = next((block for block in examples() if block.startswith(first_line)), None)
    assert block is not None, f"no example starts with {first_line!r}"
    namespace = {}
    exec(block, namespace)  # noqa: S102
    return namespace


@pytest.mark.parametrize("block", examples(), ids=lambda block: block.splitlines()[0])
def test_docstring_example_is_valid_python(block):
    compile(block, "<BanDetectionMiddleware docstring>", "exec")


def test_middleware_configuration_example():
    namespace = run_example("DOWNLOADER_MIDDLEWARES = {")
    assert namespace["DOWNLOADER_MIDDLEWARES"] == {
        "rotating_proxies.middlewares.BanDetectionMiddleware": 620,
    }


def test_custom_policy_example():
    policy = run_example("# myproject/policy.py")["MyPolicy"]()
    request = Request("http://example.com")

    def response(status, body):
        return Response(request.url, status=status, body=body, request=request)

    assert (
        policy.response_is_ban(request, response(200, b"<html>captcha</html>")) is True
    )
    assert policy.response_is_ban(request, response(200, b"<html>ok</html>")) is False
    # the default rules still apply
    assert policy.response_is_ban(request, response(403, b"")) is True
    assert policy.exception_is_ban(request, ValueError()) is None
