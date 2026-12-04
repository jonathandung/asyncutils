from asyncutils.misc import *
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
