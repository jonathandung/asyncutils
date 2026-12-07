from io import StringIO
from pytest import mark, raises
from asyncutils import _internal as mod
def test_helpers():
    helpers = mod.helpers
    for _ in helpers.filter_out(None, True, False): assert isinstance(_, bool)
    assert helpers.check_methods('', 'lower', 'casefold')
    assert helpers.check_methods(b'', '__doc__')
    assert not helpers.check_methods(int, 'bit_count')
    assert not helpers.check_methods(0, 'bit_length', 'bar')
    a = [1, 4]
    assert helpers.copy_and_clear(a) == [1, 4]
    assert a == []
    with raises(AttributeError): helpers.copy_and_clear(()) # ty: ignore[invalid-argument-type]
    class _: ...
    assert helpers.subscriptable(_) is _
    o = _[None]()  # ty: ignore[not-subscriptable]
    o.foo = lambda: None
    assert not helpers.check_methods(_(), 'foo')
    assert not helpers.check_methods(o, 'foo')
def test_submodules_lazy_loading():
    with raises(AttributeError, match="module 'asyncutils._internal' has no attribute 'foo'"): mod.foo # ruff: ignore[useless-expression] # ty: ignore[missing-attribute]
    module = mod.initialize.Module
    with raises(AttributeError, match="module 'asyncutils' has no attribute 'foo'"): module('foo')
    with raises(TypeError, match='asyncutils: cannot subclass the type of submodule objects'): type('', (module,), {}) # ty: ignore[subclass-of-final-class]
    assert (t := type(module('constants'))) is type(module('context'))
    assert t.__module__ == 'builtins'
    assert t.__name__ == t.__qualname__ == 'module'
def test_others(cfg_json, monkeypatch):
    assert type(mod.log).__module__ == 'logging'
    assert mod.running_console.get() is mod.running_console.unset() is None
    assert mod.submodules.cli_all == ('bug', 'run')
    monkeypatch.setenv('AUCFGPATH', cfg_json) # cspell:disable-line
    N = __import__('importlib').reload(mod.unparsed).N
    assert N.load_all
    assert N.V == 2
def test_patch():
    patch = mod.patch
    patch.patch_function_signatures((f := lambda _: None, 'foo, {}'))
    assert f.__text_signature__ == '(foo, <unrepresentable>)' # ty: ignore[missing-attribute]
    patch.patch_method_signatures((f, patch.exit_sig))
    assert f.__text_signature__ == '($self, exc_typ, exc_val, exc_tb, /)' # ty: ignore[missing-attribute]
    patch.patch_classmethod_signatures((f, ''))
    assert f.__text_signature__ == '($cls)' # ty: ignore[missing-attribute]
@mark.skipif('sys.version_info >= (3, 14)')
def test_py313():
    m = mod.py313
    h = [1, 5, 3]
    m.heapify(h)
    m.heappush(h, 8)
    assert m.heapreplace(h, 10) == 8
    assert m.heappushpop(h, 13) == 13
    assert m.heappop(h) == 10
    assert m.heappop(h) == 5
    assert h == [3, 1]
    with raises(TypeError, match='trailing Placeholders are not allowed'): m.partial(lambda *_: None, m.Placeholder)
    sio = StringIO()
    p = m.partial(print, 'baz', m.Placeholder, 'foo', end='_bar_', file=sio)
    with raises(TypeError): p()
    p(42)
    p(1, 2)
    assert sio.getvalue() == 'baz 42 foo_bar_baz 1 foo 2_bar_'
