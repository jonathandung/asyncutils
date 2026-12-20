from asyncutils.exceptions import *
from asyncutils.processors import *
from asyncutils import collect, vecs_eq
from asyncio import Event, create_task, gather, sleep
from pytest import raises
async def test_bounded():
    async def p(b):
        await sleep(0)
        return sum(b)//len(b)
    assert await collect(BoundedBatchProcessor(p, 4, 5).process(range(21))) == [1, 5, 9, 13, 17, 20]
async def test_batch():
    r = []
    async def p(a):
        r.append(a)
        await sleep(0)
    async with BatchProcessor(p, maxsize=3) as b:
        await b.add(3)
        await b.add(5)
        await b.add(6)
        await b.add(8)
        await b.add(1)
        await b.add(-1)
        assert 0 <= b.time_since_last_process < 0.1
        await b.add(22)
        await b.flush()
        await b.add(13)
        await b.add(4)
    assert await vecs_eq((r.pop().pop() for _ in range(4)), (4, 22, -1, 6))
async def test_bulkhead():
    bh = Bulkhead(3)
    assert bh.available_slots == 3
    assert bh.active_tasks == 0
    assert bh.curr_qsize == 0
    assert bh.rejected == 0
    assert not bh.is_shutdown
    with raises(ValueError, match='max_concurrent must be positive'): Bulkhead(0)
    with raises(ValueError, match='max_concurrent must be positive'): Bulkhead(-5)
    bh = Bulkhead(2, max_queue=10)
    running = peak = 0
    async def work():
        nonlocal running, peak
        running += 1
        peak = max(peak, running)
        await sleep(0.02)
        running -= 1
        return 'discarded'
    assert await gather(*(create_task(bh.execute(work())) for _ in range(6))) == [None, None, None, None, None, None]
    assert peak <= 2
    await bh.shutdown()
    async with Bulkhead(1, max_queue=5) as bh:
        started = Event()
        release = Event()
        async def work():
            started.set()
            await release.wait()
        task = create_task(bh.execute(work()))
        await started.wait()
        assert bh.active_tasks == 1
        assert bh.available_slots == 0
        release.set()
        await sleep(0.01)
        assert task.result() is None
        await sleep(0)
        assert bh.active_tasks == 0
    async with Bulkhead(1, max_queue=1, max_rej=10) as bh:
        release = Event()
        t1 = create_task(bh.execute(release.wait()))
        await sleep(0)
        t2 = create_task(bh.execute(release.wait()))
        await sleep(0)
        assert bh.curr_qsize == 1
        with raises(BulkheadFull): await bh.execute(work())
        assert bh.rejected == 1
        release.set()
        await gather(t1, t2)
