from asyncio import QueueEmpty, QueueFull, QueueShutDown, create_task, sleep
from pytest import raises
from asyncutils.config import _randinst
from asyncutils.exceptions import *
from asyncutils.queues import *
async def test_pwd_q():
    pwd = _randinst.randbytes(16)
    Q = password_queue(pwd, maxsize=2, init_items=[0, 1], can_change_put=True, puttyp=bytes)
    await sleep(0.01)
    assert Q.full()
    assert not Q.cancel_extend(41)
    with raises(QueueFull): Q.put_nowait(-1, pwd)
    assert Q.change_put_password(pwd, pwd := pwd[::-1])
    assert not Q.change_get_password(pwd, pwd)
    t = create_task(Q.put(2, pwd))
    assert await Q.get() == 0
    assert Q.get_nowait() == 1
    await sleep(0)
    assert t.done()
    assert await Q.get() == 2
    t = create_task(Q.get())
    Q.put_nowait(3, pwd)
    Q.task_done()
    await sleep(0)
    assert t.done()
    assert t.result() == 3
    assert Q.empty()
    with raises(PutPasswordMissing): await Q.put(-4) # ty: ignore[missing-argument]
    with raises(WrongPassword): Q.put_nowait(-5, b'')
    with raises(WrongPasswordType): await Q.put(-6, 123)
    with raises(QueueEmpty): Q.get_nowait()
    Q.shutdown()
    with raises(QueueShutDown): Q.put_nowait(-2, pwd)
    with raises(QueueShutDown): await Q.put(-3, pwd)
    with raises(QueueShutDown): Q.get_nowait()
    with raises(QueueShutDown): await Q.get()
    t = create_task(Q.join())
    Q.task_done()
    await sleep(0)
    assert not t.done()
    Q.task_done()
    Q.shutdown(True)
    Q.task_done()
    await sleep(0)
    assert t.done()
    with raises(ValueError, match=r'task_done\(\) called too many times'): Q.task_done()
    assert not Q.cancel_extend()
    assert not Q.change_put_password(pwd, pwd)
    assert not Q.change_get_password(pwd, pwd)
async def test_smart_queue():
    q = SmartQueue()
    assert not q.can_get_now
    assert q.can_put_now
    assert q.capacity == float('inf')
    assert q.empty()
    assert q.enumerate(lifo=True).peek_all() == []
    s = q.filter()
    await s.put('a')
    assert s.peek() == 'a'
    assert s.get_nowait() == 'a'
    t = create_task(s.get())
    await sleep(0)
    assert not t.done()
    s.put_nowait('x')
    await sleep(0)
    assert t.result() == 'x'
    assert not s.full()
    assert q.qsize() == 0
    await q.smart_put(b'', timeout=0, raising=False)
    assert q.fully_functional
    await q.extend(range(3, 5))
    assert q.drain_into_list() == [b'', 3, 4]
    for _ in range(3): q.task_done()
    await q.join()
    q.shutdown(True)
    assert q.is_shutdown
    assert not tuple(s.drain_until_empty())
    s.push('c')
    assert await s.poppush('e') == 'c'
    assert s.poppush_nowait('d') == 'e'
    assert tuple(s.enumerate_nowait(4, step=9)) == ((4, 'd'),)
    assert not s
    await s.put('3')
    s.put_nowait('7')
    with raises(ZeroDivisionError), s.transaction(): # ruff: ignore[pytest-raises-with-multiple-statements]
        s.rotate(5)
        s.rotate(-2)
        assert tuple(s) == ('7', '3')
        raise ZeroDivisionError
    assert tuple(s) == ('3', '7')
    assert await s.pushpop(9) == 9
    await s.put(-2)
    assert s.pushpop_nowait(0) == -2
    assert s.fully_functional
    assert s.get_nowait() == 0
    assert await s.smart_get(timeout=0.01, default=5) == 5
    g = s.drain_persistent()
    await s.put(4)
    s.put_nowait(7)
    assert await anext(g) == 4
    assert await anext(g) == 7
