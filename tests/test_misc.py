from asyncutils.misc import *
import pytest as pt
from tests.conftest import mk
from asyncio import sleep
from time import monotonic
@mk
async def test_state_machine():
    m = StateMachine('idle')
    log = []
    @m.on_exit('idle')
    async def _(): log.append('exit idle')
    @m.on_enter('running')
    async def _(): log.append('enter running')
    @m.on_exit('running')
    async def _(): log.append('exit running')
    @m.on_enter('done')
    async def _(): log.append('done')
    m.add('idle', 'running')
    m.add('running', 'done')
    await m.transition('running')
    await m.transition('done')
    assert log == ['exit idle', 'enter running', 'exit running', 'done']
@mk
async def test_gather():
    t = monotonic()
    assert await gather_with_limited_concurrency(3, sleep(0.01, 3), sleep(0.02, 2), sleep(0.02, 4), sleep(0.01, 1), sleep(0.02, 5)) == [3, 2, 4, 1, 5]
    assert monotonic()-t > 0.03
class Recorder:
    def __init__(self): self.calls = []
    def __call__(self, *a, **k): self.calls.append((a, k))
def make_callbacks(n): return [Recorder() for _ in range(n)]
def test_call_invokes_all_callbacks_with_args():
    CallbackAccumulator('x', cbs := make_callbacks(3))(1, foo='bar')
    for cb in cbs: assert cb.calls == [((1,), {'foo': 'bar'})]
def test_iter_yields_and_empties_when_call_once():
    cbs = make_callbacks(2)
    acc = CallbackAccumulator('x', cbs, call_once=True)
    collected = list(acc)
    assert collected == cbs
    assert len(acc) == 0
def test_maxlen_drops_oldest():
    cbs = make_callbacks(3)
    acc = CallbackAccumulator('x', cbs, maxlen=2)
    assert list(acc) == cbs[1:]
def test_add_appends_bound_attribute():
    class Thing:
        def __init__(self, name): self.name, self.hits = name, []
        def fire(self, *a, **k): self.hits.append((a, k))
    t = Thing('t')
    acc = CallbackAccumulator('fire')
    acc.add(t)
    assert len(acc) == 1
    acc(1, x=2)
    assert t.hits == [((1,), {'x': 2})]
@mk
async def test_cache():
    async def default_loader(key): return key
    async with CacheWithBackgroundRefresh(10.0, 0.02, default_loader=default_loader, timer=iter((0.0, 0.0, 0.0, 90.0, 100.0, 100.0, 100.0, 100.0, 100.0, 100.0)).__next__) as cache:
        async def loader(key): return key*2
        cache.register_loader('a', loader)
        assert cache.get_loader('a') is loader
        assert await cache.get('a') == 'aa'
        await cache.load_item('b')
        assert cache.time_past('b') == pt.approx(10.0)
        await cache.load_item('c')
        assert not cache.expired('c')
        assert not cache.should_refresh('c')
