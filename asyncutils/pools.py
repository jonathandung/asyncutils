import asyncio as I, asyncutils as A
from _functools import partial
from itertools import count, repeat
from threading import Lock as TLock
from threading import Thread
from time import monotonic
from asyncutils._internal.helpers import LoopMixinBase, fullname, subscriptable
from asyncutils._internal.py312 import PriorityQueue
from asyncutils._internal.submodules import pools_all as __all__
class AdvancedPool(LoopMixinBase):
    __slots__ = '__ct', '__cur', '__fs', '__kae', '__max', '__min', '__pe', '__q', '__sc', '__sde', '__sh', '__stt', '__tl', '__wk', 'completed'
    @property
    def __tiebreak(self): return next(self.__ct)
    def __init__(self, max_workers=None, min_workers=None, qsize=0, scaling=True, kill_at_exit=False): super().__init__(); C = A.getcontext(); self.__ct, self.__tl, self.__max, self.__sc, self.__q, self.__wk, self.__fs, self.__pe, self.__sde, self.__sh, self.__stt, self.completed, self.__kae = count(), TLock(), C.ADVANCED_POOL_DEFAULT_MAX_WORKERS if max_workers is None else max_workers, scaling, PriorityQueue(qsize), set(), set(), 0, I.Event(), False, monotonic(), 0, kill_at_exit; self.__cur = self.__min = C.ADVANCED_POOL_DEFAULT_MIN_WORKERS if min_workers is None else min_workers
    def __repr__(self): return f'{fullname(self)}({self.__max}, {self.__min}, {self.__q.maxsize}, {self.__sc}, {self.__kae})'
    async def __ts_get(self): return await self.__q.get()
    def __ts_task_done(self):
        self.loop.call_soon_threadsafe(self.__q.task_done)
    def __wl(self, _):
        x, g, G = 0, (L := self.loop).call_soon_threadsafe, self.__ts_get
        try: # ruff: ignore[too-many-statements-in-try-clause]
            while not self.__sh:
                if (F := A.sync_await(G(), loop=L)[2]) is None: self.__ts_task_done(); break
                f, a, k, F = F
                try: r = f(*a, **k)
                except BaseException as e: g(F.set_exception, e) # ruff: ignore[blind-except]
                else: g(F.set_result, r)
                finally:
                    self.__ts_task_done(); x += 1
                    with self.__tl: self.completed += 1; self.__pe -= 1
        except BaseException as e: g(_.set_exception, A.Critical(e) if isinstance(e, A.CRITICAL) else e) # ruff: ignore[blind-except]
        else: g(_.set_result, x)
    def __st(self, new):
        if (d := new-self.__cur) > 0:
            a, b, f, g = self.__wk.add, self.__fs.add, self.__wl, self.loop.create_future
            for _ in repeat(None, d): (T := Thread(target=f, args=(F := g(),))).start(); a(T); b(F)
        elif d < 0:
            f = self.__q.put_nowait
            for _ in repeat(None, -d): f((0, self.__tiebreak, None))
        self.__cur = new
    def __sa(self):
        if not self.__sc: return
        C = A.getcontext()
        if (l := self.__pe/((c := self.__cur) or 1)) > C.ADVANCED_POOL_THRESHOLD_HI and c < (M := self.__max): self.__st(min(M, c+max(1, c>>1)))
        elif l < C.ADVANCED_POOL_THRESHOLD_LO and c > (m := self.__min): self.__st(max(m, c-max(1, int(c*C.ADVANCED_POOL_FACTOR))))
    async def wait_for_shutdown(self): return await self.__sde.wait()
    def raise_for_shutdown(self):
        if self.__sh: raise A.PoolShutDown(f'{fullname(self)} is shutting down')
    def submit_nowait(self, f, *a, _priority_=0, **k):
        self.raise_for_shutdown()
        if self.full: raise A.PoolFull('asyncutils.pool.AdvancedPool.submit_nowait: task queue full')
        with self.__tl: self.__pe += 1
        self.__q.put_nowait((_priority_, self.__tiebreak, (f, a, k, F := self.loop.create_future()))); self.__sa(); return F
    async def _kill_helper(self):
        f, g = (q := self.__q).get_nowait, q.task_done
        with A.ignore_qempty:
            while True:
                if (F := f()[2]) is not None: await A.safe_cancel(F[-1])
                g()
    async def complete(self, *a, **k): return await (await self.submit(*a, **k))
    async def submit(self, f, *a, _priority_=0, **k):
        self.raise_for_shutdown()
        with self.__tl: self.__pe += 1
        await self.__q.put((_priority_, self.__tiebreak, (f, a, k, F := self.loop.create_future()))); self.__sa(); return F
    async def shutdown(self, cancel_pending=False, idle_timeout=None):
        if self.__sh: return await self.wait_for_shutdown()
        if cancel_pending: await self._kill_helper()
        else:
            try: await self.wait_for_slot(idle_timeout)
            except A.PoolFull: await self._kill_helper()
        p = (q := self.__q).put
        with A.ignore_qshutdown:
            for _ in repeat(None, self.__cur): await p((0, self.__tiebreak, None))
        with self.__tl: q.shutdown(True)
        await self.join(); self.__sde.set(); return self.uptime
    async def join(self): return await I.gather(*self.__fs, return_exceptions=True)
    async def map(self, f, /, *i, priority=0, strict=False): return await A.agather(A.amap(partial(self.complete, f, _priority_=priority), *i, strict=strict))
    async def starmap(self, f, /, it, priority=0): return await A.agather(A.astarmap(partial(self.complete, f, _priority_=priority), it))
    async def double_starmap(self, f, /, it, priority=0): return await A.agather(A.adouble_starmap(partial(self.complete, f, _priority_=priority), it))
    async def starmap_with_kwds(self, f, /, it, priority=0): return await A.agather(A.astarmap_with_kwds(partial(self.complete, f, _priority_=priority), it))
    async def resize(self, min_workers, max_workers): M = max(max_workers, m := max(1, min_workers)); self.__st(min(max(self.__cur, m), M)); self.__min, self.__max = m, M
    def drain(self): return self.__q.join()
    async def wait_for_slot(self, timeout=None):
        self.raise_for_shutdown()
        if not self.full: return 0.0
        try: t = monotonic(); await I.wait_for(self.drain(), timeout); return monotonic()-t
        except TimeoutError: raise A.PoolFull('asyncutils.pools.AdvancedPool: timeout waiting for queue space') from None
    async def __aenter__(self): return self
    async def __aexit__(self, *_): await self.shutdown(self.__kae)
    @property
    def full(self): return self.__q.full()
    @property
    def empty(self): return self.__q.empty()
    @property
    def qsize(self): return self.__q.qsize()
    @property
    def idle(self): return self.empty and not self.__pe
    @property
    def uptime(self): return monotonic()-self.__stt
@subscriptable
class ConnectionPool(LoopMixinBase):
    __slots__ = '__av', '__cl', '__cts', '__fc', '__hc', '__iu', '__lo', '__mt', '__pl', 'maxlife', 'maxsize', 'minsize'
    def __init__(self, factory, maxsize=None, minsize=None, maxlife=None, healthchecker=None, cleaner=None): C = A.getcontext(); self.__fc, self.maxsize, self.minsize, self.maxlife, self.__hc, self.__cl, self.__pl, self.__iu, self.__cts, self.__lo, self.__av, self.__mt = factory, C.CONNECTION_POOL_DEFAULT_MAX_SIZE if maxsize is None else maxsize, C.CONNECTION_POOL_DEFAULT_MIN_SIZE if minsize is None else minsize, C.CONNECTION_POOL_DEFAULT_MAX_LIFE if maxlife is None else maxlife, healthchecker or (lambda _: True), cleaner or (lambda _: None), [], set(), {}, I.Lock(), I.Event(), None
    def _is_healthy(self, conn, /): return self.__hc(conn) and not ((t := self.__cts.get(id(conn))) and monotonic()-t > self.maxlife)
    async def create_connection(self, *a, _executor_=None, **k): self.__cts[id(c := await self.loop.run_in_executor(_executor_, partial(self.__fc, *a, **k)))] = monotonic(); return c
    async def acquire(self, *a, **k):
        p = self.__pl
        async with self.__lo:
            while p:
                if self._is_healthy(c := p.pop()): self.__iu.add(c); return c
                self.__cl(c)
            if self.cursize < self.maxsize: self.__iu.add(c := await self.create_connection(*a, **k)); return c
        await self.__av.wait(); return await self.acquire(*a, **k)
    async def release(self, c, /, *a, **k):
        self.__iu.discard(c)
        if self._is_healthy(c) and len(self.__pl) < self.maxsize: self.__pl.append(c); self.__av.set(); self.__av.clear(); return
        self.__cl(c)
        if self.cursize < self.minsize: await self.create_connection(*a, **k)
    async def _maintain(self):
        f = I.sleep.__get__(A.getcontext().CONNECTION_POOL_MAINTENANCE_INTERVAL)
        while True:
            await f(); n, g = [], self.create_connection
            for c in self.__pl: (n.append if self.__hc(c) else self.__cl)(c)
            async with self.__lo: n.extend(await I.gather(*(g() for _ in repeat(None, self.minsize-self.cursize)))); self.__pl = n
    async def start(self, akgen=None, executor=None):
        f, b = self.create_connection, self.__pl.append
        if akgen is None:
            for _ in repeat(None, self.minsize): b(await f(_executor_=executor))
        else:
            async for a, k in A.take(akgen, self.minsize, ((), {})): b(await f(*a, _executor_=executor, **k))
        self.__mt = self.make(self._maintain())
    async def stop(self):
        if m := self.__mt: await A.safe_cancel(m)
        p, c, f = (P := self.__pl).pop, self.__cl, (u := self.__iu).pop
        while P: c(p())
        while u: c(f())
    async def __aenter__(self): await self.start(); return self
    def __aexit__(self, /, *_): return self.stop()
    @property
    def cursize(self): return self.available+self.in_use
    @property
    def available(self): return len(self.__pl)
    @property
    def in_use(self): return len(self.__iu)
