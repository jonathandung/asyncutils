# ruff: file-ignore[bare-except, complex-structure, too-many-parameters] # ty: ignore[missing-attribute]
import asyncio as I, asyncutils as A
from collections import deque, namedtuple
from functools import partial, update_wrapper, wraps
from itertools import count, repeat
from sys import audit
from time import monotonic
from asyncutils._internal import helpers as H, log, patch as P
from asyncutils._internal.submodules import func_all as __all__
from asyncutils.config import _randinst
from asyncutils.constants import _NO_DEFAULT
def acompose(*F, wrap_last=True, _=I.iscoroutine):
    async def g(*a, **k):
        if _(r := next(i := reversed(F))(*a, **k)): r = await r
        for f in i:
            if _(r := f(r)): r = await r
        return r
    if wrap_last: update_wrapper(g, F[-1])
    return g
async def areduce(f, it, initial=_NO_DEFAULT, *, await_=True):
    it = A.iter_to_agen(it)
    if initial is _NO_DEFAULT:
        try: initial = await anext(it)
        except StopAsyncIteration: raise TypeError('asyncutils.iters.areduce: empty (async) iterable passed without initial value') from None
    if await_:
        async for i in it: initial = await f(initial, i)
    else:
        async for i in it: initial = f(initial, i)
    return initial
def afcopy(f, /, t=type(print)):
    if type(f) is t: raise TypeError('asyncutils.func.afcopy: cannot copy built-in function without causing confusing method binding behaviour')
    return wraps(f)(lambda *a, **k: A.wrap_in_coro(f(*a, **k)))
def to_sync(f, /, loop=None, *, timeout=None):
    if f is not (f := getattr(f, '__sync__', f)): return f
    (g := afcopy(f)).__sync__ = r = wraps(f)(lambda *a, **k: A.sync_await(f(*a, **k), timeout=timeout, loop=loop)); audit('asyncutils.func.to_sync', H.fullname(f)); r.__async__ = g; return r # pragma: no cover
def to_sync_from_loop(loop): return partial(to_sync, loop=loop)
def discard_retval(f, /): return evaluate_and_return(f, None)
def evaluate_and_return(f, r, /):
    async def g(*a, **k): await f(*a, **k); return r
    return wraps(f)(g)
def to_async(f, /):
    audit('asyncutils.func.to_async', H.fullname(f))
    if (f := getattr(f, '__async__', f)) is not f: return f
    if (e := getattr(to_async, 'executor', None)) is None: e = H.create_executor(to_async)
    r = partial(H.get_loop_and_set().run_in_executor, e)
    async def h(*a, **k): return await r(partial(f, *a, **k))
    g.__async__, h.__sync__ = wraps(f)(h), (g := wraps(f)(lambda *a, **k: f(*a, **k))); return h # ruff: ignore[unnecessary-lambda]
async def aiter_from_f(f, s=_NO_DEFAULT, /, *, yield_sentinel=False):
    while True:
        if H.check(r := await f(), s): break
        yield r
    if yield_sentinel: yield r
def star(f, /):
    async def g(a=(), k=None, /): return await f(*await A.to_list(a), **(k or {}))
    return wraps(f)(g)
def unstar(f, /):
    async def g(*a, **k): return await f(a, k)
    return wraps(f)(g)
def every(interval, /, *, stop_when=None, count_f=True, verbose=False, stop_on_exc=True, wait_first=False, loop=None, max_iterations=None, timer=monotonic, supplied_args=(), supplied_kwargs=None, default=_NO_DEFAULT, default_fname='<name unknown>', _='func.every: periodic coroutine %s reached the maximum of %d iterations'): # ruff: ignore[too-many-statements]
    if loop is None: loop = H.get_loop_and_set()
    if supplied_kwargs is None: supplied_kwargs = {}
    def dec(f, /):
        n = getattr(f, '__qualname__', default_fname)
        if stop_when and stop_when.done(): log.warning('func.every: future to stop periodic coroutine %s is already done', n)
        async def g(*a, **k):
            log.debug('func.every: periodic task started'); q = default is _NO_DEFAULT; nonlocal stop_when
            if stop_when is None: stop_when = loop.create_future()
            if wait_first: await I.sleep(interval)
            async for i in A.count() if max_iterations is None else A.arange(max_iterations):
                t = timer()
                try: await f(*supplied_args, *a, **supplied_kwargs, **k)
                except A.Critical: raise
                except A.CRITICAL: raise A.Critical
                except:
                    if stop_on_exc:
                        if stop_when.done(): return stop_when.result()
                        break
                    (log.error if verbose else log.warning)('func.every: error in periodic coroutine %s on iteration %d', n, i, exc_info=True)
                try: return await I.wait_for(stop_when, interval+t-timer() if count_f else interval)
                except I.CancelledError:
                    if stop_on_exc: break
                    (log.info if verbose else log.debug)('func.every: future to stop periodic coroutine %s was cancelled on iteration %d', n, i, exc_info=True); stop_when = loop.create_future()
                except TimeoutError: continue
            else:
                T = n, max_iterations
                if stop_on_exc or default is A.RAISE: raise A.MaxIterationsError(_%T)
                (log.info if verbose or q else log.debug)(_, *T)
            if not q: return default
        return wraps(f)(g)
    return dec
def everymethod(interval, /, *, stop_when_getter=None, count_f=True, verbose=False, stop_on_exc=True, wait_first=False, loop=None, max_iterations=None, timer=monotonic, supplied_args=(), supplied_kwargs=None, default=_NO_DEFAULT, default_fname='<name unknown>', _='func.everymethod: periodic coroutine %s reached the maximum of %d iterations'):
    if loop is None: loop = H.get_loop_and_set()
    if supplied_kwargs is None: supplied_kwargs = {}
    def dec(f, /):
        n = getattr(f, '__qualname__', default_fname)
        async def g(self, /, *a, **k):
            log.debug('func.everymethod: periodic task started'); q = default is _NO_DEFAULT
            if (stop_when := loop.create_future() if stop_when_getter is None else stop_when_getter(self)).done(): log.warning('func.everymethod: future to stop periodic coroutine %s is already done', n)
            if wait_first: await I.sleep(interval)
            for i in count() if max_iterations is None else range(max_iterations):
                t = timer()
                try: await f(self, *supplied_args, *a, **supplied_kwargs, **k)
                except A.Critical: raise
                except A.CRITICAL: raise A.Critical
                except:
                    if stop_on_exc:
                        if stop_when.done(): return stop_when.result()
                        break
                    (log.error if verbose else log.warning)('func.everymethod: error in periodic coroutine %s on iteration %d', n, i, exc_info=True)
                try: return await I.wait_for(stop_when, interval+t-timer() if count_f else interval)
                except I.CancelledError:
                    if stop_on_exc: break
                    (log.info if verbose else log.debug)('func.everymethod: future to stop periodic coroutine %s was cancelled on iteration %d', n, i, exc_info=True); stop_when = loop.create_future()
                except TimeoutError: continue
            else:
                T = n, max_iterations
                if stop_on_exc or default is A.RAISE: raise A.MaxIterationsError(_%T)
                (log.info if verbose or q else log.debug)(_, *T)
            if not q: return default
        return wraps(f)(g)
    return dec
def timer(f, /, *, precision=None, expected=Exception, should_log=True, timer=monotonic, ns=False, _='nano', c='func.timer: function %s finished in %.*f %sseconds.', d='func.timer: received expected error from function %s after %.*f %sseconds: %s'): # cspell:disable-line
    if precision is None: precision = A.getcontext().TIMER_DEFAULT_PRECISION-ns*9
    async def g(*a, **k):
        s = timer()
        try:
            r = await f(*a, **k); e = timer()-s
            if should_log: log.info(c, H.fullname(f), precision, e, _ if ns else '')
            return r, e
        except A.Critical: raise
        except A.CRITICAL: raise A.Critical
        except expected as b:
            e = timer()-s
            if should_log: log.warning(d, H.fullname(f), precision, e, _ if ns else '', b, exc_info=True)
            return A.wrap_exc(b), e
    return wraps(f)(g)
def retry(tries=None, delay=None, *, max_delay=None, backoff=None, jitter=None, exc=Exception, on_retry=(_ := lambda *_: None), on_success=_, random=_randinst.random):
    c = A.getcontext()
    if tries is None: tries = c.RETRY_DEFAULT_TRIES
    if delay is None: delay = c.RETRY_DEFAULT_DELAY
    if backoff is None: backoff = c.RETRY_DEFAULT_BACKOFF
    if max_delay is None: max_delay = c.RETRY_DEFAULT_MAX_DELAY
    if jitter is None: jitter = c.RETRY_DEFAULT_JITTER
    def dec(f):
        async def g(*a, **k):
            c, l, b = 0, 0.0, 1
            for i in range(tries-1):
                try: r = await f(*a, **k)
                except exc as e:
                    c += 1
                    if I.iscoroutine(t := on_retry(i, e)): await t
                    await I.sleep(l := min(max(delay*b+(c*delay)*(1+(random()*2-1)*jitter), delay), max_delay)); b *= backoff
                else:
                    if I.iscoroutine(t := on_success(i, l)): await t
                    return r
            return await f(*a, **k)
        return wraps(f)(g)
    return dec
def throttle(lim, timer=monotonic):
    l = 0.0
    def dec(f, /):
        async def g(*a, **k):
            nonlocal l
            if w := max(0, 1/lim-timer()+l): await I.sleep(w)
            l = timer(); return await f(*a, **k)
        return wraps(f)(g)
    return dec
def debounce(wait):
    def dec(f, /, l=None):
        (L := H.get_loop_and_set()).set_task_factory(I.eager_task_factory); g, h = L.create_task, I.sleep.__get__(wait)
        async def j(*a, **k):
            nonlocal l
            if l: await A.safe_cancel(l)
            l = g(h())
            with A.ignore_cancellation: await l; return await f(*a, **k)
        return wraps(f)(j)
    return dec
def iterf(n, /):
    def dec(f, /):
        async def g(x, /):
            for _ in repeat(None, n): x = await f(x)
            return x
        return wraps(f)(g)
    return dec
async def measure(f, /, *, timer=monotonic): s = timer(); return await f(), timer()-s
async def measure2(f, /, **k): return (await measure(f, **k))[1]
async def benchmark(f, /, times=None, warmup=None, _f=namedtuple('BenchmarkResult', 'min max total avg iterations', module='asyncutils.func'), *, sequential=None):
    c, g = A.getcontext(), measure2.__get__(f)
    if sequential is None: sequential = c.BENCHMARK_DEFAULT_SEQUENTIAL
    if times is None: times = c.BENCHMARK_DEFAULT_TIMES
    if warmup is None: warmup = c.BENCHMARK_DEFAULT_WARMUP
    audit('asyncutils.func.benchmark', H.fullname(f), T := times+warmup)
    if sequential:
        async for _ in A.arepeat(None, warmup): await f()
    else: await I.gather(*(f() for _ in repeat(None, warmup)))
    return _f(min(t := [await g() async for _ in A.arepeat(None, times)] if sequential else await I.gather(*(g() for _ in repeat(None, times)))), max(t), S := sum(t), S/times, T)
def lockf(f, /, lf=I.Lock, _lc=__import__('weakref').WeakKeyDictionary()): # ruff: ignore[function-call-in-parameter-default]
    if (l := _lc.get(f)) is None: _lc[f] = l = lf()
    async def r(*a, **k):
        async with l: return await f(*a, **k)
    return wraps(f)(r)
P.patch_function_signatures((lockf, 'f, /, lf={}'), (measure, _ := 'f, /, *, timer={}'), (measure2, _), (benchmark, 'f, /, times=None, warmup=None'))
class RateLimited:
    __slots__ = '__calls', '__ct', '__func', '__lock', '__period', '__raise', '__timer'
    def __new__(cls, f, /, calls, period=None, *, raise_=False, timer=monotonic, lock_impl=None):
        if period is None: return partial(cls, calls=f, period=calls, raise_=raise_, timer=timer, lock_impl=lock_impl)
        audit('asyncutils.func.RateLimited', H.fullname(f), calls, period); (_ := super().__new__(cls)).__func, _.__period, _.__ct, _.__lock, _.__calls, _.__raise, _.__timer = f, float(period), deque(), (I.Lock if lock_impl is None else lock_impl)(), int(calls), raise_, timer; return _
    async def __call__(self, *a, **k):
        p, m, P, C, f = (T := self.__ct).popleft, T.appendleft, self.__period, self.__calls, self.__func
        async with self.__lock:
            d = (n := self.__timer())-P
            while T:
                if (x := p()) > d: m(x); break
            if (l := len(T)-self.__calls+1) > 0:
                if self.__raise: raise A.RateLimitExceeded(f, a, k, C, P, l)
                await I.sleep(p()-d)
            T.append(n)
        return await f(*a, **k)
    def __repr__(self): return f'{H.fullname(self)}({self.__func!r}, {self.__calls}, {self.__period:.6f}, raise_={self.__raise}, timer={self.__timer!r}, lock_impl={H.fullname(self.__lock)})'
    P.patch_classmethod_signatures((__new__, 'f, /, calls, period=None, *, raise_=False, timer={}, lock_impl=None'))
del _, monotonic, P
