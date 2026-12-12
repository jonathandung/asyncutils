# ruff: file-ignore[float-equality-comparison]
import gc, pytest as pt
from asyncio import Lock, gather, sleep
from collections import deque
from asyncutils import CircuitOpen, ResourceBusy, locked_lock
from asyncutils.altlocks import *
from tests.conftest import mk
@pt.fixture
def obj(): return object()
clock = type('', (), {'now': 100.0, '__call__': lambda self: self.now, 'advance': lambda self, d: setattr(self, 'now', self.now+d)})()
def rand(*_): return 0.0
@pt.fixture
def throttle(): return DynamicThrottle(init_rate=10.0, min_rate=1.0, max_rate=100.0, window=5, timer=clock, rand=rand)
def test_rsrc_guard(obj):
    g = ResourceGuard(obj, action='foo')
    assert g.success_ratio == 0
    with g:
        assert g.guarded
        with pt.raises(ResourceBusy), g: ...
    assert not g.guarded
    G = ResourceGuard(obj, action='bar')
    assert G is not g
    with G, g:
        assert G.guarded
        assert g.guarded
    assert not G.guarded
    assert not g.guarded
    with G.yields_resource() as rsrc:
        assert rsrc is obj
        assert G.guarded
    with g.yields_resource() as rsrc:
        assert rsrc is obj
        assert not G.guarded
    assert g.success_ratio*4 == 3
    assert G.success_ratio == 1
    assert G.action == 'bar'
    assert g.action == 'foo'
def test_unique_rsrc_guard(obj):
    with UniqueResourceGuard(obj), pt.raises(ResourceBusy), UniqueResourceGuard(obj): ...
    with ResourceGuard(obj), UniqueResourceGuard(obj): ...
    gc.collect()
    G = UniqueResourceGuard(obj)
    with pt.warns(RuntimeWarning, match=r'asyncutils\.altlocks\.UniqueResourceGuard: ignoring keyword arguments in favour of pre-existing guard'): g = UniqueResourceGuard(obj, action='baz')
    assert g is UniqueResourceGuard(obj) is G
    UniqueResourceGuard.clear_cache()
    G = UniqueResourceGuard(obj, action='spamming')
    assert g is not G
    g = ResourceGuard(obj)
    with pt.warns(RuntimeWarning, match=r'asyncutils\.altlocks\.UniqueResourceGuard: ignoring keyword arguments in favour of pre-existing guard'): assert UniqueResourceGuard(obj, action='baz') is G
    with UniqueResourceGuard(obj), g:
        assert G.guarded
        with pt.raises(ResourceBusy), g: ...
        with pt.raises(ResourceBusy), G: ...
        with pt.raises(ResourceBusy, match='another task is already spamming resource: <.*>'), UniqueResourceGuard(obj): ...
@mk
async def test_circuit_breaker():
    cb = CircuitBreaker('test', 3, 0.01, exc=TypeError, max_half_open_calls=2)
    @cb
    async def f(): return 1
    async def g(): raise TypeError
    h = cb(g, default=0)
    assert await f() == 1
    for _ in range(3): assert await h() == 0
    with pt.raises(CircuitOpen): await h()
    assert cb.state == cb.State.OPEN
    await sleep(0.02)
    for _ in range(2):
        assert await h() == 0
        assert cb.state == cb.State.HALF_OPEN
    await f()
    assert cb.state == cb.State.CLOSED
@mk
async def test_stateful_barrier():
    b = StatefulBarrier[int](3)
    assert not b.broken
    (u, x), (v, y), (w, z) = await gather(*map(b.wait, range(1, 6, 2)))
    assert u == 0
    assert v == 1
    assert w == 2
    assert x == y == z == deque((1, 3, 5))
@mk
async def test_releasing():
    rel = Releasing(lock := Lock())
    with pt.raises(RuntimeError, match=r'asyncutils\.altlocks\.Releasing: lock is not acquired'):
        async with rel: ...
    async with lock:
        async with rel: assert not lock.locked()
        assert lock.locked()
    rel = Releasing(lock := await locked_lock())
    async with rel, lock, rel: ...
    assert lock.locked()
@mk
async def test_dynamic_throttle(throttle):
    with pt.raises(ValueError, match=r'asyncutils\.altlocks\.DynamicThrottle: inconsistent rates after applying bounds'): DynamicThrottle(init_rate=0.5, min_rate=1.0)
    assert throttle.rate == 10.0
    assert throttle.successes == 0
    assert throttle.fails == 0
    throttle.rate = 10.0625
    assert throttle.rate == 10.0
    throttle.rate = 10.25
    assert throttle.rate == pt.approx(10.25)
    throttle.rate = 0.0
    assert throttle.rate == 1.0
    throttle.rate = 1e9
    assert throttle.rate == 100.0
