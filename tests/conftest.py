# ruff: file-ignore[unused-function-parameter]
import pytest as pt
dec = pt.fixture(scope='session')
@dec
def cfg_json_file(contents):
    with __import__('tempfile').NamedTemporaryFile(mode='w+', delete=False, suffix='.json') as f: f.write(contents)
    yield f
@dec
def cfg_json(cfg_json_file, contents):
    n = cfg_json_file.name
    try:
        yield n; import json as J
        with open(n, encoding='utf-8') as f: assert J.load(f).items() >= J.loads(contents).items()
    finally: __import__('os').unlink(n)
sw, sg = map(pt.mark.skipif, ('sys.platform == "win32"', 'sys.implementation.name == "graalpy"'))
@dec
def contents(): return '{"load_all": true, "V": 2, "max_memory_errors": 5}'
def pytest_configure(config): __import__('asyncutils')._internal.patch.patch_aio_logs()
