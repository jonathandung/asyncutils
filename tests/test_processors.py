from asyncutils.processors import *
from asyncutils import collect, vecs_eq
from asyncio import sleep
from tests.conftest import mk
@mk
async def test_bounded():
    async def proc(b):
        await sleep(0)
        return sum(b)//len(b)
    assert await collect(BoundedBatchProcessor(proc, 4, 5).process(range(21))) == [1, 5, 9, 13, 17, 20]
@mk
async def test_batch():
    r = []
    async def proc(a):
        r.append(a)
        await sleep(0)
    async with BatchProcessor(proc, maxsize=3) as b:
        await b.add(3)
        await b.add(5)
        await b.add(6)
        await b.add(8)
        await b.add(1)
        await b.add(-1)
        assert 0 < b.time_since_last_process < 0.1
        await b.add(22)
        await b.flush()
        await b.add(13)
        await b.add(4)
    assert await vecs_eq((r.pop().pop() for _ in range(4)), (4, 22, -1, 6))
