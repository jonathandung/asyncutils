from asyncutils.pools import *
from tests.conftest import mk
@mk
async def test_connection_pool():
    async with ConnectionPool(__import__('itertools').count().__next__, maxsize=8, minsize=0) as p:
        await p.acquire()
        await p.acquire()
        await p.acquire()
        assert await p.create_connection() == 3
        assert p.in_use == 3
        assert p.available == 0
        await p.release(2)
        await p.release(0)
        await p.release(1)
