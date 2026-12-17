# ruff: file-ignore[complex-structure, unused-async]
import asyncio as B, math as M, operator as O, asyncutils as A
from collections import Counter, defaultdict, deque, namedtuple
from functools import lru_cache, partial, wraps
from itertools import chain, count as _count, repeat
from sys import audit, maxsize
from time import monotonic
from asyncutils import aenumerate, getcontext, iter_to_agen
from asyncutils._internal import compat as C, helpers as H, patch as P
from asyncutils._internal.submodules import iters_all as __all__
from asyncutils.config import _randinst
from asyncutils.constants import _NO_DEFAULT
_g0, _g1 = map(O.itemgetter, range(2))
_ra, _rr, _sa, _sp, _pt, _id = _randinst.random, _randinst.randrange, _randinst.sample, frozenset(_lp := (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199)), ((2047, (2,)), (9080191, (31, 73)), (4769123141, (2, 7, 61)), (1122004669633, (2, 13, 23, 1662803)), (2152302898747, _lp[:5]), (3474749660383, _lp[:6]), (1<<64, (2, 325, 9375, 28178, 450775, 9780504, 1795265022)), (0x2be6951adc5b22410a5fd, _lp[:13]), (0x4c16c7697197146a6b8eb49518c5, _lp[:18])), lambda _, /: _
def fmap(fs, /, *a, **k): return agather(f(*a, **k) async for f in iter_to_agen(fs))
async def fmap_sequential(fs, /, *a, **k):
    async for f in iter_to_agen(fs): yield await f(*a, **k)
async def fmap_parallel(fs, /, *a, **k):
    t = H.get_loop_and_set().create_task
    for r in await to_list(t(f(*a, **k)) async for f in iter_to_agen(fs)): yield await r
async def map_on_map(outer, inner, it, *, inner_await=False, outer_await=False):
    async for _ in amap(inner, it, await_=inner_await): yield await to_tuple(amap(outer, _, await_=outer_await))
def aevery(it, n, *, skip_first=False): return aislice(it, skip_first, None, n)
def aevery_other(it, *, skip_first=False): return aevery(it, 2, skip_first=skip_first)
async def agather(it_of_its, return_exceptions=False): return await B.gather(*await to_list(it_of_its), return_exceptions=return_exceptions)
def aawgenf2agenf(f, /):
    async def g(*a, **k):
        async for _ in await f(*a, **k): yield _
    return wraps(f)(g)
async def _ao(q, i, /):
    with A.ignore_qshutdown: await q._q.put(i)
def _ap(*_, f=_ao): return B.gather(*map(f, *_))
class BaseConsumer:
    __slots__ = '_q',
    def __init_subclass__(cls, /, *, m): cls._m = m
    def __init__(self): self._q = B.Queue(self._m)
    def close(self): self._q.shutdown()
    __aiter__ = _id
class FakeConsumer:
    __slots__ = '_q', '_t'
    def __init__(self, q): self._q = q
    def close(self): self._t = t = H.get_loop_and_set().create_task(self._q.aclose); t.add_done_callback(lambda _: delattr(self, '_t'))
def _mc(i, z, p, b, m, x, n, h, c=BaseConsumer, t='($self)'): # ruff: ignore[too-many-parameters,too-many-positional-parameters]
    C, i = getcontext(), iter_to_agen(i)
    if m is None: m = getattr(C, z+'_DEFAULT_MAX_QSIZE')
    if b is None: b = getattr(C, z+'_DEFAULT_PUT_BATCH')
    if p is None: p = getattr(C, z+'_DEFAULT_FAIL_FAST')
    if m < b: raise ValueError(f'asyncutils.iters: maxqsize={m} < put_batch={b}')
    class Consumer(c, m=m):
        __slots__ = ()
        async def __anext__(self):
            if (s := self._q).empty(): await g()
            try: r = await s.get()
            except B.QueueShutDown: r = x
            if r is x: raise StopAsyncIteration
            if p: A.raise_for(r)
            return r
        __anext__.__text_signature__ = t # ty: ignore[missing-attribute]
    @A.lockf
    async def g(f=partial(A.take, i, b, default=A.RAISE)): # ruff: ignore[function-call-in-parameter-default]
        try:
            async for j in f(): await h(Q, j)
        except A.Critical: raise
        except A.CRITICAL: raise A.Critical
        except A.ItemsExhausted:
            for q in Q: q.close()
        except BaseException as e: # ruff: ignore[catch-exception-or-base-exception]
            if p: await h(Q, A.wrap_exc(e))
            else:
                try:
                    for q in Q: q._q.shutdown()
                finally: raise e from None
    return (Q := tuple(Consumer() for _ in repeat(None, n)))
async def aunzip(it, *, fillvalue=_NO_DEFAULT, put_batch=None, maxqsize=None, fail_fast=None, _=_ap, f=FakeConsumer, m=_mc):
    try: l = len(t := await anext(it := iter_to_agen(it)))
    except StopAsyncIteration: raise A.ItemsExhausted('asyncutils.iters.aunzip: no items in iterable to unzip') from None
    if l == 0: return ()
    if l == 1: return f(amap(_g0, it)),
    await _(Q := m(it, 'AUNZIP', fail_fast, put_batch, maxqsize, fillvalue, l, _), t); return Q
def tee(it, n=2, *, sentinel=_NO_DEFAULT, maxqsize=None, fail_fast=None, put_batch=None, _=lambda Q, i, /: B.gather(*(q._q.put(i) for q in Q), return_exceptions=True), f=FakeConsumer, m=_mc) -> tuple:
    if n < 0: raise ValueError('asyncutils.iters.tee: n cannot be negative')
    if n == 0: return ()
    if n == 1: return f(A.aiter_from_f(iter_to_agen(it).__anext__, sentinel)),
    return m(it, 'TEE', fail_fast, put_batch, maxqsize, sentinel, n, _)
async def adouble_starmap(f, i, /, await_=False):
    i = iter_to_agen(i)
    if await_:
        async for k in i: yield await f(**k)
    else:
        async for k in i: yield f(**k)
async def astarmap_with_kwds(f, i, /, await_=False):
    i = iter_to_agen(i)
    if await_:
        async for a, k in i: yield await f(*a, **k)
    else:
        async for a, k in i: yield f(*a, **k)
async def aloops(n, _i=1024):
    if n is None: n = maxsize
    elif n <= 0: return
    m, n = divmod(n, _i)
    for _ in repeat(None, m):
        for _ in repeat(None, _i): yield
        await A.yield_to_event_loop
    for _ in repeat(None, n): yield
async def merge(*I, reverse=False, maxqsize=None, _=lambda p: lambda i: aconsume(amap(p, i, await_=True))):
    audit('asyncutils.iters.merge', I); p, g, l, a = (q := (B.LifoQueue if reverse else B.Queue)(getcontext().MERGE_DEFAULT_MAX_QSIZE if maxqsize is None else maxqsize)).put, q.get, H.get_loop_and_set(), object()
    async def close():
        await B.gather(*map(_(p), I))
        if not reverse: await p(a)
    if reverse: q.put_nowait(a)
    t = l.create_task(close())
    if reverse: await t
    while True:
        if (c := await g()) is a: break
        yield c
def aflatten(it, _=A.AChain.from_iterable): return aiter(_(it))
def countdown(n, step=1, *, include_zero=False): return arange(n, -include_zero, -step)
async def _tr(s, n, q, f, i, /):
    a, c, g = (v := {s}).add, v.__contains__, q.append
    if i: yield s
    while q:
        async for _ in afilterfalse(c, n(f())): a(_); g(_); yield _
def abfs(start, neighbours, *, _=_tr, include_start=True): return _(start, lambda x, /, _=neighbours: areversed(_(x)), q := deque((start,)), q.popleft, include_start)
def adfs(start, neighbours, *, _=_tr, include_start=True): return _(start, neighbours, q := [start], q.pop, include_start)
async def asattolo(it, /, _=_rr):
    i = len(a := await to_list(it))
    while i > 1:
        i -= 1
        a[j], a[i] = a[i], a[j := _(i)]
    return a
async def abrent(f, s, /):
    p = l = 1; t, h, m = s, await f(s), 0
    while t is not h:
        if p == l: t, l, p = h, 0, p<<1
        h, l = await f(h), l+1
    a = s, await A.iterf(l)(f)(s)
    while a[0] is not a[1]: a, m = await B.gather(*map(f, a)), m+1
    return a[0], l, m
async def asample_l(it, k, *, rrange=_rr, rand=_ra):
    if k < 0: raise ValueError('asyncutils.iters.asample_l: expected non-negative sample size')
    if k == 0: return []
    R, W, i = await A.collect(it := iter_to_agen(it), k, A.RAISE), 1.0, k
    try:
        while True: W *= rand()**(1.0/k); i += (s := M.floor(M.log(rand(), 1-W))+1); R[rrange(k)] = await anth(it, s)
    except StopAsyncIteration: return R
async def asample_weighted(it, k, *, rrange=_rr, rand=_ra):
    if k < 0: raise ValueError('asyncutils.iters.asample_weighted: expected non-negative sample size')
    if k == 0: return []
    W, u, p = 0.0, rand(), 1.0
    async def agen(it):
        nonlocal W
        async for i, w in iter_to_agen(it):
            if w < 0: raise ValueError(f'asyncutils.iters.asample_weighted: weight {w} for item {i!r} is negative')
            W += w; yield i, w
    r = await A.collect(it := agen(it), k, A.RAISE)
    async for i, w in it:
        w /= W; u -= w*p; p *= 1-w # ruff: ignore[redefined-for-or-with-target]
        if u <= 0: r[rrange(k)], u, p = i, rand(), 1.0
    return list(map(_g0, r))
async def astarfilter(pred, it, await_pred=False):
    it = iter_to_agen(it)
    if await_pred:
        if pred is None: raise ValueError('asyncutils.iters.astarfilter: pred cannot be None if await_pred is True')
        async for i in it:
            if await pred(*await to_list(i)): yield i
    else:
        if pred is None: pred = bool
        async for i in it:
            if pred(*await to_list(i)): yield i
async def astarfilterfalse(pred, it, await_pred=False):
    it = iter_to_agen(it)
    if await_pred:
        if pred is None: raise ValueError('asyncutils.iters.astarfilterfalse: pred cannot be None if await_pred is True')
        async for i in it:
            if not await pred(*await to_list(i)): yield i
    else:
        if pred is None: pred = bool
        async for i in it:
            if not pred(*await to_list(i)): yield i
def amultistarfilter(p, /, *i, strict=False, await_pred=False): return astarfilter(p, azip(*i, strict=strict), await_pred)
def amultistarfilterfalse(p, /, *i, strict=False, await_pred=False): return astarfilterfalse(p, azip(*i, strict=strict), await_pred)
def amultifilter(p, /, *i, strict=False, await_pred=False): return afilter(p, azip(*i, strict=strict), await_pred)
def amultifilterfalse(p, /, *i, strict=False, await_pred=False): return afilterfalse(p, azip(*i, strict=strict), await_pred)
def hamming_dist(u, v, cmpeq=H.check): return ailen(amultistarfilterfalse(cmpeq, u, v, strict=True))
async def batch(it, n, *, item_timeout=None, strict=False):
    f, g, _ = iter_to_agen(it).__anext__, (b := []).append, 0
    while True:
        for _ in range(n):
            try: g(await B.wait_for(f(), item_timeout))
            except StopAsyncIteration: break
            except TimeoutError:
                if b: break
        else: _ += 1
        if not b: break
        if strict and _ < n: raise A.ItemsExhausted('asyncutils.iters.batch: incomplete batch')
        yield H.copy_and_clear(b)
def batch2(it, n): return A.aiter_from_f(partial(A.collect, it, n), [])
async def aside_effect(f, it, /, size=None, *, await_=True):
    if size is None:
        it = iter_to_agen(it)
        if await_:
            async for i in it: await f(i); yield i
        else:
            async for i in it: f(i); yield i
    else:
        it = batch(it, size)
        if await_:
            async for i in it:
                await f(i)
                for _ in i: yield _
        else:
            async for i in it:
                f(i)
                for _ in i: yield _
def asliced(seq, n, strict=False):
    I = atakewhile(None, (seq[i:i+n] async for i in count(step=n)))
    if not strict: return I
    async def r():
        async for s in I:
            if len(s) != n: raise ValueError(f'asyncutils.iters.asliced: length of {seq!r} is not divisible by {n}')
            yield s
    return r()
async def _bc(g, d, f, t, c, /):
    x = t+c()
    while True:
        yield await g(); d()
        if c() > x: await f(); x = t+c()
def buffer(it, maxsize=0, *, timeout_get=None, timeout_put=None, cooldown=0.0, _=_bc):
    q = B.Queue(maxsize)
    async def f():
        try:
            async for i in _(q.get, q.task_done, B.sleep.__get__(cooldown), float('inf') if timeout_get is None else timeout_get, monotonic): yield i
        finally: await A.safe_cancel(t)
    async def g(p=q.put):
        try:
            async for _ in iter_to_agen(it):
                try: await B.wait_for(p(_), timeout_put)
                except TimeoutError: break
        finally: await c.aclose()
    c, t = f(), H.get_loop_and_set().create_task(g()); return c
async def asplitat(it, pred, maxsplit=-1, keep_sep=False):
    it, f = iter_to_agen(it), (b := []).append
    if not maxsplit: yield await to_list(it); return
    async for i in it:
        if not pred(i): f(i); continue
        yield b
        if keep_sep: yield [i]
        if maxsplit == 1: yield await to_list(it); return
        f = (b := []).append; maxsplit -= 1
    yield b
def batch_map(items, size, func): return amap(func, batch(items, size), await_=True)
async def window(it, size, step=1):
    if not size > 0 < step: raise ValueError('asyncutils.iters.window: size and step should both be positive')
    a, c = (b := deque(maxlen=size)).append, 0
    async for i in iter_to_agen(it):
        a(i)
        if len(b) == size:
            if not c%step and (t := (yield tuple(b))) is not None: size, step = t; a, c = (b := deque(b, maxlen=size)).append, 0
            c += 1
async def aall(it):
    async for _ in iter_to_agen(it):
        if not _: return False
    return True
async def aany(it):
    async for _ in iter_to_agen(it):
        if _: return True
    return False
async def aisempty(it):
    async for _ in iter_to_agen(it): return False
    return True
async def _xt(I, K, a, c, d, /):
    try:
        k, r = await anext(I := iterate_with_key(I[0] if len(I) == 1 else I, K, a))
    except StopAsyncIteration:
        if d is _NO_DEFAULT: raise ValueError('empty (async) iterable passed to asyncutils.iters.amax or asyncutils.iters.amin with no default value')
        return d
    async for i, x in I:
        if c(i, k): k, r = i, x
    return r
def amax(*i, key=None, default=_NO_DEFAULT, await_key=False, _=_xt): return _(i, key, await_key, O.gt, default)
def amin(*i, key=None, default=_NO_DEFAULT, await_key=False, _=_xt): return _(i, key, await_key, O.lt, default)
def azip(*I, strict=False): return (_az if strict else _zp)(tuple(map(iter_to_agen, I))) if I else empty_agen()
async def _az(I):
    a, c = (r := []).append, r.clear
    while True:
        for x, y in (J := enumerate(I)):
            with A.ignore_stop_async_iteration: a(await anext(y)); continue
            if x: raise ValueError('asyncutils.iters.azip: iterable 1 longer than shortest iterable')
            break
        else: yield tuple(r); c(); continue
        for x, y in J:
            with A.ignore_stop_async_iteration: await anext(y); raise ValueError(f'asyncutils.iters.azip: iterable {x+1} longer than shortest iterable')
        return
async def _zp(I, _=A.ignore_stop_async_iteration.combined(RuntimeError)): # ruff: ignore[function-call-in-parameter-default]
    with _:
        while True: yield tuple(await B.gather(*map(anext, I))) # ruff: ignore[yield-in-context-manager-in-async-generator]
async def amap(f, /, *i, await_=False, strict=False):
    i = azip(*i, strict=strict)
    if await_:
        async for _ in i: yield await f(*_)
    else:
        async for _ in i: yield f(*_)
async def afilter(f, it, await_=False):
    async for k, i in iterate_with_key(it, f, await_):
        if k: yield i
def amapif(f, p, it, await_transform=False, await_pred=False): return amap(f, afilter(p, it, await_pred), await_=await_transform)
def amultimapif(f, /, *a, await_transform=False, await_pred=False): return astarmap(f, amultifilter(*a, await_pred=await_pred), await_transform)
def amultistarmapif(f, /, *a, await_transform=False, await_pred=False): return astarmap(f, amultistarfilter(*a, await_pred=await_pred), await_transform)
def arange(*a): return iter_to_agen(range(*a))
def count(start=0, step=1):
    if isinstance(step, float):
        if step.is_integer(): step = int(step)
        else: start = float(start)
    elif start.is_integer(): start = int(start)
    return iter_to_agen(_count(start, step))
async def acycle(it):
    if type(it) in C.s: l = tuple(it)
    else:
        a = (l := []).append
        async for i in iter_to_agen(it): yield i; a(i)
        l = tuple(l)
    del it
    while True:
        for i in l: yield i
        await A.yield_to_event_loop
async def arepeat(elem, n=None):
    if n is None or n < 0:
        while True: yield elem
    while n: yield elem; n -= 1
async def aaccumulate(it, func=O.add, *, initial=None):
    it = iter_to_agen(it)
    if initial is None:
        try: initial = await anext(it)
        except StopAsyncIteration: return
    yield initial
    async for _ in it: yield (initial := func(initial, _))
async def acompress(data, selectors):
    async for i, j in azip(data, selectors):
        if j: yield i
async def adropwhile(pred, it, await_pred=False):
    async for p, _ in iterate_with_key(it := iter_to_agen(it), pred, await_pred):
        if not p: yield _; break
    async for _ in it: yield _
async def adropwhile_exclusive(pred, it, await_pred=False):
    async for p, _ in iterate_with_key(it := iter_to_agen(it), pred, await_pred):
        if not p: break
    async for _ in it: yield _
async def adropuntil(pred, it, await_pred=False):
    async for p, _ in iterate_with_key(it := iter_to_agen(it), pred, await_pred):
        if p: yield _; break
    async for _ in it: yield _
async def adropuntil_exclusive(pred, it, await_pred=False):
    async for p, _ in iterate_with_key(it := iter_to_agen(it), pred, await_pred):
        if p: break
    async for _ in it: yield _
async def ac3merge(seqs):
    seqs, g, d, c = await to_list(afilter(None, seqs)), (n := []).append, n.clear, None
    while seqs:
        for s in seqs:
            c = s[0]
            for t in seqs:
                next(t := iter(t))
                if any(H.check(_, c) for _ in t): c = None; break
            else: break
        if c is None: raise ValueError('asyncutils.iters.ac3merge: cannot resolve sequences')
        yield c
        for s in seqs:
            if s[0] == c: del s[0]
            if s: g(s)
        seqs = tuple(n); d(); await A.yield_to_event_loop
async def afilterfalse(f, it, await_=False):
    async for k, i in iterate_with_key(it, f, await_):
        if not k: yield i
async def agroupby(it, key=None, await_=False):
    it, c = iterate_with_key(it, key, await_), True
    async def f(t):
        nonlocal c, k, v; yield v
        async for k, v in it:
            if k != t: return
            yield v
        c = False
    try: k, v = await anext(it)
    except StopAsyncIteration: return
    while c:
        yield k, (g := f(t := k))
        if k == t: await aconsume(g)
async def aislice(it, /, *a, _=lambda x: x if x is None else int(x, 0) if isinstance(x, str) else int(x)):
    x, y, z = 0 if (s := slice(*map(_, a))).start is None else s.start, s.stop, 1 if s.step is None else s.step
    if x < 0: raise ValueError(f'asyncutils.iters.aislice: start={x} is invalid')
    if y is not None and y < 0: raise ValueError(f'asyncutils.iters.aislice: stop={y} is invalid')
    if z <= 0: raise ValueError(f'asyncutils.iters.aislice: step={z} is invalid')
    async for i, j in azip(count() if y is None else arange(max(x, y)), it):
        if i == x: yield j; x += z
async def aiter_idx(it, value, start=0, stop=None, _=H.check):
    async for i, j in aenumerate(aislice(it, start, stop), start):
        if _(j, value): yield i
async def asieve(n):
    if n < 2: return # ruff: ignore[magic-value-comparison]
    yield 2; s, d = 3, bytearray((0, 1))*(n>>1)
    async for p in aiter_idx(d, 1, s, M.isqrt(n)+1):
        async for i in aiter_idx(d, 1, s, s := p*p): yield i
        d[s:n:x] = bytes(len(range(s, n, x := p<<1)))
    async for i in aiter_idx(d, 1, s): yield i
async def apairwise(it):
    try: a = await anext(it := iter_to_agen(it))
    except StopAsyncIteration: return
    async for b in it: yield a, b; a = b
@aawgenf2agenf
async def atriplewise(it): a, b, c = tee(iter_to_agen(it), 3); await B.gather(*(anext(g, None) for g in (b, c, c))); return azip(a, b, c)
async def aproduct(*i, repeat=1):
    if repeat < 0: raise ValueError('asyncutils.iters.aproduct: repeat cannot be negative')
    r = [()]
    async for p in ancycles(amap(to_list, i, await_=True), repeat): r = [(*x, y) for x in r for y in p]
    return r
async def astarmap(f, it, /, await_=False):
    it = iter_to_agen(it)
    if await_:
        async for _ in it: yield await f(*_)
    else:
        async for _ in it: yield f(*_)
async def atakewhile(pred, it, await_pred=False):
    async for k, i in iterate_with_key(it, pred, await_pred):
        if not k: break
        yield i
async def atakewhile_inclusive(pred, it, await_pred=False):
    async for k, i in iterate_with_key(it, pred, await_pred):
        yield i
        if not k: break
async def atakeuntil(pred, it, await_pred=False):
    async for k, i in iterate_with_key(it, pred, await_pred):
        if k: break
        yield i
async def atakeuntil_inclusive(pred, it, await_pred=False):
    async for k, i in iterate_with_key(it, pred, await_pred):
        yield i
        if k: break
def asum_of_squares(it): return asumprod(*tee(it))
async def aziplongest(*i, fillvalue=None):
    n = len(i := list(map(iter_to_agen, i)))
    while True:
        f = (v := []).append
        for j, a in enumerate(i):
            try: x = await anext(a)
            except StopAsyncIteration:
                n -= 1
                if not n: return
                i[j], x = arepeat(fillvalue), fillvalue
            f(x)
        yield tuple(v)
def asumprod(p, q, /): return asum(amap(O.mul, p, q, strict=True))
async def aconvolve(signal, kernel, _=A.AChain):
    f = (w := deque((0,), n := len(K := await to_tuple(areversed(kernel))))*n).append
    async for x in _(signal, arepeat(0, n-1)): f(x); yield await asumprod(K, w)
def atabulate(f, start=0, step=1, /, *, await_=True): return amap(f, _count(start, step), await_=await_)
async def asum(it, start=0):
    async for i in iter_to_agen(it): start += i
    return start
async def aprod(it, start=1):
    async for i in iter_to_agen(it): start *= i
    return start
async def amatprod(it, start):
    async for i in iter_to_agen(it): start @= i
    return start
async def to_tuple(it): return tuple(it) if type(it) in C.s else tuple([_ async for _ in iter_to_agen(it)])
async def to_set(it, frozen=False): r = set(it) if type(it) in C.s else {_ async for _ in iter_to_agen(it)}; return frozenset(r) if frozen else r
async def to_list(it): return list(it) if type(it) in C.s else [_ async for _ in iter_to_agen(it)]
async def to_deque(it, n=None):
    if type(it) in C.s: return deque(it, n)
    a = (d := deque(maxlen=n)).append
    async for i in iter_to_agen(it): a(i)
    return d
async def aconsume(it, n=None, _=H.check_methods):
    if isinstance(n, int):
        if n == 0: return
        it = A.take(it, n, A.RAISE)
    if _(it, '__iter__'): await H.get_loop_and_set().run_in_executor(H.create_executor(aconsume) if (E := getattr(aconsume, 'executor', None)) is None else E, deque, it, 0)
    else:
        async for _ in it: ...
def anth(it, n, default=_NO_DEFAULT): return anext(aislice(it, n, None), *H.filter_out(default, s=_NO_DEFAULT))
async def aall_equal(it, key=None, strict=False):
    async for _ in (it := agroupby(it, key)):
        async for _ in it: return False
        return True
    if strict: raise ValueError('asyncutils.aall_equal: iterable cannot be empty with strict=True')
    return True
async def acombinations(it, r):
    if r > (n := len(p := await to_tuple(it))): return
    I = list(range(r)); yield p[:r]
    while True:
        for i in range(r-1, -1, -1):
            if I[i] != i+n-r: break
        else: return
        I[i] += 1
        for j in range(i+1, r): I[j] = I[j-1]+1
        yield tuple(p[i] for i in I)
async def acombinations_with_replacement(it, r):
    if not (n := len(it := await to_tuple(it))):
        if not r: yield ()
        return
    I = [0]*r; yield (it[0],)*r
    while True:
        for i in range(r-1, -1, -1):
            if I[i] != n-1: break
        else: return
        I[i:] = (I[i]+1,)*(r-i); yield tuple(it[i] for i in I)
async def apermutations(it, r=None):
    n = len(it := await to_tuple(it))
    if (r := n if r is None else r) > n: return
    I, C, x = list(range(n)), list(range(n, n-r, -1)), r-1; yield it[:r]
    while n:
        for i in range(x, -1, -1):
            C[i] -= 1
            if C[i]: I[i], I[-j] = I[-(j := C[i])], I[i]; yield tuple(it[i] for i in I[:r]); break
            else: I[i:], C[i] = I[i+1:]+I[i:i+1], n-i
        else: return
@aawgenf2agenf
async def apowerset(it): s = await to_tuple(it); return aflatten(acombinations(s, r) for r in range(len(s)+1))
def aquantify(it, pred=None, await_pred=False): return asum(bool(k) async for k, i in iterate_with_key(it, pred, await_pred))
async def apadded(it, fillvalue, n=None):
    if n is None:
        async for i in iter_to_agen(it): yield i
        while True: yield fillvalue
    async for n, j in aenumerate(it, n-1, -1): yield j # ruff: ignore[loop-variable-overrides-iterator,redefined-parameter-from-local,unused-loop-control-variable]
    async for _ in aloops(n): yield fillvalue
def apadnone(it, n=None): return apadded(it, None, n)
def agrouper(it, n, fillvalue=_NO_DEFAULT): I = (iter_to_agen(it),)*n; return azip(*I, strict=fillvalue is A.RAISE) if isinstance(fillvalue, type(A.RAISE)) else aziplongest(*I, fillvalue=fillvalue)
async def aroundrobin(*i):
    if (L := len(i)) > 255: # ruff: ignore[magic-value-comparison]
        async for _ in afilter(partial(O.is_not, _NO_DEFAULT), aflatten(aziplongest(*i, fillvalue=_NO_DEFAULT))): yield _
        return
    I = (iter_to_agen(_) for _ in i)
    for j in range(L, 0, -1):
        async for _ in (I := acycle(aislice(I, j))): yield await anext(_)
async def aunique_everseen(it, key=None, await_key=False):
    A, a = (S := set()).add, (s := []).append
    async for k, i in iterate_with_key(it, key, await_key):
        try:
            if k not in S: A(k); yield i
        except TypeError:
            if k not in s: a(k); yield i
def aunique_justseen(it, key=None): return amap(_g0, agroupby(it)) if key is None else amap(anext, amap(_g1, agroupby(it, key)), await_=True)
@aawgenf2agenf
async def aunique(it, key=_id, *, reverse=False, await_key=False): return aunique_justseen(await asorted(it, key=key, reverse=reverse, await_key=await_key), key)
@aawgenf2agenf
async def ancycles(it, n): return aflatten(arepeat(await to_list(it), n))
def apartition(pred, it, await_pred=False):
    it = iterate_with_key(it, pred, await_pred)
    async def g(q):
        p = q.popleft
        while q: yield p()
        async for k, v in it:
            if (d := T if k else F) is q:
                yield v
                while q: yield p()
            else: d.append(v)
    return map(g, (T := deque(), F := deque()))
async def aiterexcept(f, exc):
    with A.IgnoreErrors(exc):
        while True: yield await f() # ruff: ignore[yield-in-context-manager-in-async-generator]
async def ailen(it):
    i = 0
    async for _ in iter_to_agen(it): i += 1
    return i
async def aiterate(f, start):
    while True: yield start; start = await f(start)
async def asorted(it, *, key=_id, reverse=False, await_key=False):
    g, f, b, a = (m := C if reverse else __import__('heapq')).heappop, m.heapify, (m := []).append, (r := []).append
    if await_key:
        async for i, j in aenumerate(it): b((await key(j), i, j))
    else:
        async for i, j in aenumerate(it): b((key(j), i, j))
    f(m)
    while m: a(g(m)[2])
    return r
def acanonical(it): return asorted(it, key=id)
async def _pf(a, _):
    while True:
        yield tuple(a)
        async for i in arange(_-2, -1, -1):
            if a[i] < a[i+1]: break
        else: return
        async for j in arange(j := _-1, i, -1): # ruff: ignore[loop-variable-overrides-iterator]
            if a[i] < a[j]: break
        a[i], a[j] = a[j], a[i]; a[i+1:] = a[:i-_:-1]
async def _pp(a, r):
    h, R, L = a[:r], range(r-1, -1, -1), range(len(t := a[r:]))
    while True:
        yield tuple(h); p = t[-1]
        for i in R:
            if (z := h[i]) < p: break
            p = z
        else: return
        p = h[i]
        for j in L:
            if (c := t[j]) > p: h[i], t[j] = c, p; break
        else:
            for j in R:
                if (c := h[j]) > p: h[i], h[j] = c, p; break
        t += h[:i-r:-1]; i += 1; h[i:], t[:] = t[:(x := r-i)], t[x:]; await A.yield_to_event_loop
async def empty_agen(): return; yield
async def agives(x, /): yield x
@aawgenf2agenf
async def adistinct_permutations(it, r=None, f=(_pp, _pf)):
    if (S := len(it := await to_list(it))) < (_ := S if r is None else r): return agives(())
    if _ <= 0: return empty_agen()
    a = f[_ == S]
    try: it.sort(); return a(it, _)
    except TypeError:
        d = defaultdict(list)
        for i in it: d[it.index(i)].append(i)
        return amap(lambda i, E={k: acycle(v) for k, v in d.items()}: to_tuple(await anext(E[_]) for _ in i), a(await asorted(amap(it.index, it)), _), await_=True) # ruff: ignore[function-call-in-parameter-default]
async def aunique_to_each(*i): c = Counter(chain.from_iterable(map(frozenset, p := [await to_list(_) for _ in i]))); f = frozenset(e for e in c if c[e] == 1).__contains__; return tuple(tuple(filter(f, _)) for _ in p)
async def aderangements(it, r=None):
    async for _ in acompress(apermutations(X := await to_tuple(it), r), amap(aall, amap(partial(amap, O.is_not), arepeat(Y := tuple(range(len(X)))), apermutations(Y, r)), await_=True)): yield _
async def aspy(it, n=1): l = await A.collect(it, n); return l, A.AChain(l, it)
def aintersperse(e, it, m=1, n=1):
    if m <= 0: raise ValueError('asyncutils.iters.aintersperse: m must be positive')
    if n <= 0: raise ValueError('asyncutils.iters.aintersperse: n must be positive')
    return aflatten(ainterleave_stopearly(batch(arepeat(e), m), batch(it, n)))
def ainterleave_stopearly(*i): return aflatten(azip(*i))
def ainterleave_longest(*i): return filter_identical(aflatten(aziplongest(*i, fillvalue=_NO_DEFAULT)), _NO_DEFAULT)
async def ainterleave_evenly(its, lengths=None):
    I = await to_tuple(its)
    try:
        if (X := len(I)) != len(L := await to_tuple(lengths or map(len, I))): raise ValueError('asyncutils.iters.ainterleave_evenly: mismatch in length of its and lengths')
    except TypeError: raise ValueError('asyncutils.iters.ainterleave_evenly: cannot determine lengths of (async) iterables') from None
    A, *a = map(f := L.__getitem__, _ := sorted(range(X), key=f, reverse=True)); B, *b = (iter_to_agen(I[i]) for i in _); E, t = [A//X]*len(a), sum(L)
    while t:
        yield await anext(B); t -= 1; E[:] = map(O.sub, E, a)
        for i, e in enumerate(E):
            if e < 0: yield await anext(b[i]); t -= 1; E[i] += A
async def ainterleave_randomly(its, _=_rr):
    x = len(I := await to_list(amap(iter_to_agen, its)))
    while x:
        i = _(x)
        try: yield await anext(I[i])
        except StopAsyncIteration: I[i] = I[-1]; del I[-1]; x -= 1
async def batching(it, f):
    n = iter_to_agen(it).__anext__
    with A.ignore_stop_async_iteration:
        while True: yield await f(n) # ruff: ignore[yield-in-context-manager-in-async-generator]
async def acollapse(it, base_typ=(str, bytes), levels=None):
    if levels is None: levels = float('inf')
    (g := (s := deque()).appendleft)((0, arepeat(iter_to_agen(it), 1))); f = s.popleft
    while s:
        l, n = N = f()
        if l > levels:
            async for i in n: yield i
            continue
        async for _ in n:
            if isinstance(_, base_typ): yield _
            else:
                try: t = iter_to_agen(_); g((l+1, t)); g(N); break
                except TypeError: yield _
def afirsttrue(it, default=_NO_DEFAULT, pred=None, await_pred=False): return afirst(afilter(pred, it, await_pred), default)
def afirstfalse(it, default=_NO_DEFAULT, pred=None, await_pred=False): return afirst(afilterfalse(pred, it, await_pred), default)
async def aprepend(val, it):
    yield val
    async for i in iter_to_agen(it): yield i
async def aappend(val, it):
    async for i in iter_to_agen(it): yield i
    yield val
async def awrap(it, start, end):
    yield start
    async for i in iter_to_agen(it): yield i
    yield end
async def arandom_product(*a, n=1, _=_randinst.choice):
    async for i in ancycles(amap(to_tuple, a, await_=True), n): yield _(i)
async def arandom_combination(it, r, _=_sa):
    (_ := _(range(len(p := await to_tuple(it))), r)).sort()
    for i in _: yield p[i]
@aawgenf2agenf
async def arandom_combination_with_replacement(it, r, _=_rr): return amap((p := await to_tuple(it)).__getitem__, await asorted(arepeat_func(_, r, len(p))))
async def arandom_permutation(it, r=None, _=_sa):
    p = await to_tuple(it)
    if r is None: r = len(p)
    for i in _(p, r): yield i
async def afirst(it, default=_NO_DEFAULT):
    async for i in iter_to_agen(it): return i
    if default is _NO_DEFAULT: raise ValueError('asyncutils.iters.afirst: called on empty iterable without default value')
    return default
async def alast(it, default=_NO_DEFAULT, _=H.check_methods):
    try:
        if _(it, '__getitem__'): return it[-1]
        return (await to_list(it)).pop() if (f := getattr(it, '__reversed__', None)) is None else next(f())
    except (IndexError, TypeError, StopIteration, StopAsyncIteration):
        if default is _NO_DEFAULT: raise ValueError('asyncutils.iters.alast: called on empty iterable without default value') from None
        return default
def anth_or_last(it, n, default=_NO_DEFAULT): return alast(aislice(it, n+1), default)
async def wrapf(it, before=None, after=None):
    if before is not None:
        r = before()
        with A.ignore_type_errors: await r
    it = iter_to_agen(it)
    try:
        async for i in it: yield i
    finally:
        if after is not None:
            r = after()
            with A.ignore_type_errors: await r
def abefore_and_after(pred, it, await_pred=False): it, b = tee(it, maxqsize=2); return acompress(atakewhile(pred, it, await_pred), azip(b)), b
async def anth_combination(it, r, n):
    if not 0 <= r <= (l := len(p := await to_tuple(it))): raise IndexError(f'asyncutils.iters.anth_combination: {r=} is out of range')
    c, k = 1, min(r, l-r)
    for i in range(1, k+1): c = c*(l-k+i)//i
    if n < 0: n += c
    if n < 0 or n >= c: raise IndexError(f'asyncutils.iters.anth_combination: {n=} is out of range')
    while r:
        c, l, r = c*r//l, l-1, r-1
        while n >= c: n -= c; c, l = c*(l-r)//l, l-1
        yield p[~l]
@aawgenf2agenf
async def asubslices(it): return astarmap(O.getitem, azip(arepeat(s := await to_tuple(it)), astarmap(slice, acombinations(range(len(s)+1), 2))))
async def arepeat_func(f, n=None, /, *a):
    async def g(i=A.ignore_type_errors, _=partial(f, *a)): # ruff: ignore[function-call-in-parameter-default]
        r = _()
        with i: r = await r
    async for _ in aloops(n): await g()
async def polynomial_from_roots(roots, _=(1,)):
    async for r in iter_to_agen(roots): _ = aconvolve(_, (1, -r))
    async for i in iter_to_agen(_): yield i
@aawgenf2agenf
async def atranspose(mat): return azip(*await to_list(mat), strict=True)
@aawgenf2agenf
async def aflatten_tensor(tensor, base_typ=(str, bytes), _=H.check_methods):
    I = iter_to_agen(tensor)
    while True:
        try: v = await anext(I)
        except StopAsyncIteration: break
        I = aprepend(v, I)
        if isinstance(v, base_typ) or not (_(v, '__iter__') or _(v, '__aiter__')): break
        I = aflatten(I)
    return I
@aawgenf2agenf
async def polynomial_derivative(coeff): return amap(O.mul, r := await to_tuple(coeff), range(len(r)-1, 0))
async def polynomial_eval(coeff, x):
    if not (n := len(t := await to_tuple(coeff))): return type(x)(0)
    return await asumprod(t, areversed(await A.collect(apowers(x), n-1)))
@aawgenf2agenf
async def areshape(mat, shape):
    if isinstance(shape, int): return batch(aflatten(mat), shape)
    d = await anext(shape := iter_to_agen(shape)); return aislice(await A.areduce(batch, areversed(shape), aflatten_tensor(mat), await_=False), d)
async def _fp(n):
    if n == 4: return 2 # ruff: ignore[magic-value-comparison]
    async for b in arange(1, n):
        x = y = 2; d = 1
        while (d := M.gcd((x := (x*x+b)%n)-(y := ((z := (y*y+b)%n)*z+b)%n), n)) == 1: ...
        if d != n: return d
    raise ValueError(f'asyncutils.iters.afactor: internal error: {n} is prime')
@lru_cache
def _so(n):
    if not ((1<<(s := ((n-1)^n).bit_length()-1))*(d := n>>s) == n and d&1 and s > -1): raise ValueError(f'asyncutils.iters.aisprime: internal error: {n} is invalid')
    return s-1, d
async def _pr(n, base, _=_so):
    s, d = _(m := n-1)
    if (x := pow(base, d, n)) in {1, m}: return True
    async for _ in aloops(s):
        if (x := x*x%n) == m: return True
    return False
async def aisprime(n, s=_sp, p=_pt, r=_rr, f=_pr):
    if n < 210: return n in s # ruff: ignore[magic-value-comparison]
    if not (n&1 and n%3 and n%5 and n%7 and n%11 and n%13 and n%17): return False
    for l, _ in p:
        if n < l: break
    else: _ = arepeat_func(r, 64, 2, n-1)
    return await aall(amap(partial(f, n), _, await_=True))
async def afactor(n, _=_lp, F=_fp):
    if n < 1: raise ValueError('asyncutils.iters.afactor: no prime factors')
    if n == 1: return
    for p in _:
        while not n%p: yield p; n //= p
    if n == 1: return
    e = (t := [n]).extend
    for n in t:
        if n < 44521 or await aisprime(n): yield n # ruff: ignore[magic-value-comparison]
        else: e((f := await F(n), n//f))
async def arunning_median(it, *, maxlen=None):
    if maxlen is None:
        r, l, h = iter_to_agen(it).__anext__, [], []; from asyncutils._internal.compat import heappush as a, heappushpop as c; from heapq import heappush as b
        while True:
            try: a(l, await r())
            except StopAsyncIteration: return
            yield l[0]; b(h, c(l, await r())); yield (l[0]+h[0])/2
    if (m := O.index(maxlen)) <= 0: raise ValueError('asyncutils.iters.arunning_median: window size should be positive')
    a, p, o = (w := deque()).append, w.popleft, []; from bisect import bisect_left as b, insort_right as f
    async for i in iter_to_agen(it):
        a(i); f(o, i)
        if (n := len(o)) > maxlen: del o[b(o, p())]; n -= 1
        m = n>>1; yield o[m] if n&1 else (o[m-1]+o[m])/2
async def arandom_derangement(it, _=_randinst.shuffle):
    if (l := len(s := await to_tuple(it))) < 2: # ruff: ignore[magic-value-comparison]
        if s: raise ValueError('asyncutils.iters.arandom_derangement: no derangements to choose from')
        return ()
    i = tuple(p := list(range(l)))
    while any(map(O.is_, i, p)): _(p); await to_tuple(it)
    return O.itemgetter(*p)(s)
@aawgenf2agenf
async def amatmul(*a):
    M, N = map(iter_to_agen, a); N = aprepend(t := await to_tuple(await anext(N)), N)
    return batch(astarmap(asumprod, await aproduct(M, atranspose(N)), True), len(t))
@aawgenf2agenf
async def mat_vec_mul(M, V): return amap(asumprod.__get__(await to_tuple(V)), amap(to_tuple, M, await_=True), await_=True)
async def vecs_eq(u, v, cmpeq=H.check, *, strict=True):
    try: return await aall(amap(cmpeq, u, v, strict=strict))
    except ValueError:
        if strict: return False
        raise
async def tensors_eq(m, n, cmpeq=H.check, *, strict=True):
    try: return await aall(amap(partial(tensors_eq, cmpeq=cmpeq, strict=strict), m, n, await_=True))
    except TypeError: return cmpeq(m, n)
    except ValueError:
        if strict: return False
        raise
async def afreivalds(A, B, C, k=None, _r=_rr): n = len(A := await to_tuple(A)); return await aall(await vecs_eq(mat_vec_mul(A, mat_vec_mul(B, r := await to_tuple(arepeat_func(_r, n, 2)))), mat_vec_mul(C, r), int.__eq__) async for _ in aloops(getcontext().AFREIVALDS_DEFAULT_K if k is None else k))
def basic_collect(*_): return to_list(aislice(*_) if len(_) > 1 else _[0])
async def asubstrings(it):
    for i in (s := await to_tuple(it)): yield i,
    async for n in arange(2, c := len(s)+1):
        async for i in arange(c-n): yield s[i:i+n]
def asubstr_indices(seq, reverse=False):
    r = range(1, x := len(seq)+1)
    if reverse: r = reversed(r)
    return ((seq[i:(j := i+L)], i, j) for L in r async for i in arange(x-L))
async def _ta(s, i, f): t = f(); await s(i); return f()-t
def iter_task(it, summaryf=aconsume, _=_ta): return (l := H.get_loop_and_set()).create_task(_(summaryf, it, l.time))
def extract(it, indices, fut=None, finish=False, _='index %d beyond the ends of (async) iterable {!r}'.format, _c=A.AChain, _m=O.methodcaller('done')): # ruff: ignore[too-many-statements]
    L, r, it = H.get_loop_and_set(), [], iter_to_agen(it)
    async def y(f=r.append): # ruff: ignore[too-many-branches, too-many-statements]
        audit('asyncutils.iters.extract', H.fullname(it)); s, d = L.time(), defaultdict(list); M = m = 0
        async for x in amap(O.index, indices):
            if M is not None:
                if x < 0: M, m = None, min(m, x)
                else: M = max(x, M)
            d[x].append(F := L.create_future()); f(F)
        def h(i, j, p=d.pop):
            for x, F in enumerate(p(i, ())):
                if F.cancelled(): continue
                if F.done(): raise A.FutureCorrupted(f'asyncutils.iters.extract: future at index {x} associated with index {i} called on (async) iterable {it!r} had its result/exception set by an external party')
                F.set_result(j)
        try:
            if M is None:
                b = deque(maxlen=-m)
                def j(*a): h(*a); b.append(a[1])
                await aconsume(_c(astarmap(j, aenumerate(it)), amap(h, _count(-1, -1), A.adisembowel_left(b))))
            else: await aconsume(astarmap(h, aenumerate(A.take(it, M))))
        except A.Critical: raise
        except A.CRITICAL: raise A.Critical
        except BaseException as e:
            async for F in afilterfalse(_m, r): F.set_exception(e)
            raise
        a = _(it)
        for i, l in d.items():
            e = IndexError(a%i)
            for x, F in enumerate(l):
                if F.cancelled(): continue
                if F.done(): raise A.FutureCorrupted(f'asyncutils.iters.extract: future at index {x} associated with index {i} called on (async) iterable {it!r} had its result/exception set by an external party')
                F.set_exception(e)
            await A.yield_to_event_loop
        if finish: await aconsume(it)
        if fut is None: return
        if fut.cancelled(): return
        if fut.done(): raise A.FutureCorrupted(f'asyncutils.iters.extract: future at {id(fut):#x} had its result set by an external party')
        fut.set_result(L.time()-s)
    c = L.create_task(y())
    if fut is not None: fut.add_done_callback(lambda _: setattr(_, '_ct', t := B.gather(A.safe_cancel(c), A.safe_cancel_batch(r))) or t.add_done_callback(lambda _: delattr(fut, '_ct')))
    return r
async def aintersend(i1, i2):
    audit('asyncutils.iters.aintersend', H.fullname(i1), H.fullname(i2)); t = None, None; f, g = i1.asend, i2.asend
    while True: yield (t := tuple(await B.gather(f(t[1]), g(t[0]))))
def asendstream(i1, i2): audit('asyncutils.iters.asendstream', H.fullname(i1), H.fullname(i2)); return amap(i1.asend, i2, await_=True)
async def acat(first=None):
    audit('asyncutils.iters.acat', first)
    while True: first = yield first
async def aforever():
    while True: yield
async def _gu(I, l, K, d, e, C, c, a, x, _=_xt, /): # ruff: ignore[too-many-parameters,too-many-positional-parameters]
    if l is None and (l := O.length_hint(I, -1)) < 0: raise ValueError('asyncutils.iters.aguessmax or asyncutils.iters.aguessmin called without estlen argument on iterable not implementing length (hint)')
    if (r := await _(A.take(aside_effect(c, I := iter_to_agen(I), await_=a), M.ceil(l*A.RECIPROCAL_E)), K, x, C, o := object())) is o:
        if d is _NO_DEFAULT: raise ValueError('empty (async) iterable passed to asyncutils.iters.aguessmax or asyncutils.iters.aguessmin without default value')
        return d
    k, I = K(r), iterate_with_key(I, K, x)
    if x: k = await k
    try:
        if c is None:
            async for t, i in I:
                if C(t, k): return i
        elif a:
            async for t, i in I:
                if C(t, k): return i
                await c(i)
        else:
            async for t, i in I:
                if C(t, k): return i
                c(i)
        return r
    finally:
        if not (e is None or e.is_set()): (t := (_ := H.get_loop_and_set().create_task)(aconsume(I))).add_done_callback(lambda _: e.set()); _(e.wait()).add_done_callback(t.cancel)
def aguessmax(it, estlen=None, *, key=None, await_key=False, default=_NO_DEFAULT, finish_event=None, reject_cb=None, await_cb=False, _=_gu): return _(it, estlen, key, default, finish_event, O.gt, reject_cb, await_cb, await_key)
def aguessmin(it, estlen=None, *, key=None, await_key=False, default=_NO_DEFAULT, finish_event=None, reject_cb=None, await_cb=False, _=_gu): return _(it, estlen, key, default, finish_event, O.lt, reject_cb, await_cb, await_key)
async def apowers_of_two(*, init=1, init_shift=0, shift=1):
    init <<= init_shift
    while True: yield init; init <<= shift
def apowers(base, start=1): return aprepend(start, arepeat(0)) if base == 0 else arepeat(start) if base == 1 else apowers_of_two(init=base, shift=base.bit_length()-1) if base.bit_count() == 1 else aaccumulate(arepeat(base), O.mul, initial=start)
async def areversed(it, /):
    try:
        async for i in iter_to_agen(reversed(it)): yield i
    except TypeError:
        f = (it := await to_list(it)).pop
        while it: yield f()
async def arunlength_encode(it, /):
    async for k, g in agroupby(it): yield k, await ailen(g)
def arunlength_decode(it, /): return aflatten(astarmap(arepeat, it))
async def _df(a, i=False, /): return await to_tuple(A.take(apowers(M.e**((1 if i else -1)*1j*M.tau/(N := len(a := await to_tuple(a))))), N)), N, a
async def adft(a, /, _=_df):
    R, N, a = await _(a)
    for k in range(N): yield M.sumprod(a, (R[k*i%N] for i in range(N)))
async def aidft(A, /, _=_df):
    R, N, A = await _(A, True)
    for k in range(N): yield M.sumprod(A, (R[k*n%N] for n in range(N)))/N
async def _ax(i, k, d, f, a): return (await f(aenumerate(amap(k, i, await_=a)), key=_g1, default=(d,)))[0]
def aargmin(it, key=_id, default=-1, *, await_key=False, _=_ax): return _(it, key, default, amin, await_key)
def aargmax(it, key=_id, default=-1, *, await_key=False, _=_ax): return _(it, key, default, amax, await_key)
(FirstMismatch := namedtuple('FirstMismatch', 'i lrem rrem', module=__name__)).collect_left = (Shorter := namedtuple('Shorter', 'i lrem', module=__name__)).collect = lambda self: A.collect(self.lrem) # ty: ignore[missing-attribute]
FirstMismatch.collect_right = (Longer := namedtuple('Longer', 'i rrem', module=__name__)).collect = lambda self: A.collect(self.rrem) # ty: ignore[missing-attribute]
FirstMismatch.remainder = lambda self, strict=False: azip(self.lrem, self.rrem, strict=strict) # ty: ignore[missing-attribute]
def longest_common_prefix(*i): return amap(_g0, atakewhile(aall_equal, azip(*i)))
async def diff_with(*_, cmpeq=O.eq):
    i, j = map(iter_to_agen, _)
    async for n in count():
        try: v = await anext(i)
        except StopAsyncIteration: return Longer(n, j)
        try: w = await anext(j)
        except StopAsyncIteration: return Shorter(n, aprepend(v, i))
        if not cmpeq(v, w): return FirstMismatch(n, aprepend(v, i), aprepend(w, j))
def cloned(it, _=O.methodcaller('copy')): return amap(_, it)
async def fuse(it, end_at=None, *, keep_end=False, yield_after=_NO_DEFAULT):
    async for i in iter_to_agen(it):
        if H.check(i, end_at):
            if keep_end: yield i
            break
        yield i
    if yield_after is _NO_DEFAULT: yield_after = end_at
    while True: yield yield_after
def map_windows(it, f, n, *, await_=False, star=True): return (astarmap if star else amap)(f, window(it, n), await_=await_)
def advance_by(it, n): return aconsume(aislice(it, n-1))
def distribute(n, it): return tuple(aislice(j, i, None, n) for i, j in enumerate(tee(it, n)))
def stagger(it, offsets=(-1, 0, 1), **k): return azip_offset(*tee(it, len(offsets)), offsets=offsets, **k)
@aawgenf2agenf
async def azip_offset(*i, offsets, longest=False, fillvalue=None): s = [A.AChain(arepeat(fillvalue, -n), j) if n < 0 else aislice(j, n, None) if n > 0 else j async for j, n in azip(i, offsets, strict=True)]; return aziplongest(*s, fillvalue=fillvalue) if longest else azip(*s)
async def at_most_one(it, default=None):
    try: i = await anext(it := iter_to_agen(it))
    except StopAsyncIteration:
        if default is A.RAISE: raise ValueError('asyncutils.iters.at_most_one: empty (async) iterable and no default value specified')
        return default
    try: j = await anext(it)
    except StopAsyncIteration: return i
    raise A.MoreThanOne(aiter(A.AChain((i, j), it)), f'asyncutils.iters.at_most_one: more than one item in (async) iterable; offending item: {j!r}')
async def counts(it, key=None, await_key=False, _=namedtuple('CountItem', 'count key item', module=__name__)):
    g = (d := {}).get
    async for k, i in iterate_with_key(it, key, await_key): d[k] = (c := g(k, 0))+1; yield _(c, k, i)
async def lstrip(it, pred=None, await_pred=False):
    async for k, i in iterate_with_key(it := iter_to_agen(it), pred, await_pred):
        if not k: yield i; break
    async for i in it: yield i
async def rstrip(it, pred=None, await_pred=False):
    a, c = (b := []).append, b.clear
    async for k, i in iterate_with_key(it, pred, await_pred):
        if k: a(i); continue
        for j in b: yield j
        c(); yield i
def strip(it, pred=None, await_pred=False): return lstrip(rstrip(it, pred, await_pred), pred, await_pred)
async def aichunked(it, n):
    it, n = iter_to_agen(it), n-1
    async for i in it: a, b = tee(r := aislice(it, n)); yield A.AChain((i,), r, a); await aconsume(b)
async def product_index(p, *i, repeat=1):
    r = 0
    async for e, j in azip(p, ancycles(amap(to_tuple, i, await_=True), repeat), strict=True): r = r*len(j)+j.index(e)
    return r
async def circular_shifts(it, steps=1):
    r, n = (b := await to_deque(it)).rotate, len(b)
    if steps == 0: raise ValueError('asyncutils.iters.circular_shifts: steps must be non-zero')
    async for _ in arepeat(None, n//M.gcd(n, steps := -steps)): yield tuple(b); r(steps)
async def gray_product(*i, repeat=1):
    for a in (i := await to_tuple(ancycles(amap(to_tuple, i, await_=True), repeat))):
        if len(a) < 2: raise ValueError('asyncutils.iters.gray_product: each iterable must have at least two items') # ruff: ignore[magic-value-comparison]
    b, f, o = [0]*(c := len(i)), list(range(c+1)), [1]*c
    while True:
        yield tuple(i[j][b[j]] for j in range(c))
        j, f[0] = f[0], 0
        if j == c: return
        if (x := b[j]+o[j]) == 0 or x == len(i[j])-1: o[j], f[j], f[k] = -o[j], f[k := j+1], k
        b[j] = x
async def partial_product(*i, repeat=1):
    i = await to_tuple(amap(iter, ancycles(amap(to_tuple, i, await_=True), repeat)))
    try: p = [next(j) for j in i]
    except StopIteration: return
    yield tuple(p)
    async for k, a in aenumerate(i):
        for p[k] in a: yield tuple(p)
async def partitions(it):
    async for i in apowerset(arange(1, n := len(s := await to_tuple(it)))): yield tuple(s[j:k] for j, k in zip((0, *i), (*i, n), strict=True))
def scan(f, s, /, *i, await_=False): return amap(partial(f, deque((s,), 1)), *i, await_=await_)
async def sort_together(its, key_list=(0,), key=None, reverse=False, strict=False, *, await_key=False):
    key_list = await to_tuple(key_list)
    if key is None:
        if await_key: raise ValueError('asyncutils.iters.sort_together: cannot await key function if key is None')
        a = O.itemgetter(*key_list)
    elif len(key_list) == 1:
        def a(z, _=key_list[0]): return key(z[_])
    else:
        def a(z, _=O.itemgetter(*key_list)): return key(*_(z))
    return list(zip(*await asorted(azip(*await to_list(its), strict=strict), key=a, reverse=reverse, await_key=await_key), strict=strict))
def atabulate_finite(f, *a, await_=True): return amap(f, range(*a), await_=await_)
async def pad_using(it, f, size=None, *, await_=True):
    i = 0
    async for j in iter_to_agen(it): yield j; i += 1
    async for j in atabulate(f, i, await_=await_) if size is None else atabulate_finite(f, i, size, await_=await_): yield j
async def mark_ends(it):
    if (a := await anext(it := iter_to_agen(it), _NO_DEFAULT)) is _NO_DEFAULT: return
    f = True
    async for b in it: yield f, False, a; a, f = b, False
    yield f, True, a
def locate(it, pred=bool, window_size=None, await_pred=False):
    if window_size is None: return acompress(count(), amap(pred, it, await_=await_pred))
    if window_size < 1: raise ValueError('asyncutils.iters.locate: window_size must be at least 1')
    return acompress(count(), (pred(*w) async for w in window(it, window_size)))
async def split_when(it, pred, maxsplit=-1, *, await_pred=False):
    if maxsplit == 0: yield await to_list(it); return
    it = iter_to_agen(it)
    try: c = await anext(it)
    except StopAsyncIteration: return
    b = [c]
    async for i in it:
        x = pred(c, i)
        if await x if await_pred else x:
            yield b
            if maxsplit == 1: yield await to_list(aprepend(i, it)); return
            b = []; maxsplit -= 1
        b.append(i); c = i
    yield b
def increasing_runs(it, typ=None, max_runs=-1): return split_when(it, O.ge if typ is None else typ.__ge__, max_runs)
def decreasing_runs(it, typ=None, max_runs=-1): return split_when(it, O.le if typ is None else typ.__le__, max_runs)
async def coalesce(it, f, await_=False):
    try: c = await anext(it := iter_to_agen(it))
    except StopAsyncIteration: return
    async for i in it:
        j = f(c, i)
        if await_: j = await j
        if j is A.NO_COALESCE: yield c; c = i
        else: c = j
    yield c
async def duplicates(it, key=None, *, await_key=False):
    g = (d := {}).get
    async for k, i in iterate_with_key(it, key, await_key):
        if (r := g(k)) is None: d[k] = True
        elif r: yield i; d[k] = False
def filter_identical(it, s): return afilter(partial(O.is_not, s), it)
async def afirsttrue_or_last(it, default=_NO_DEFAULT, pred=None, *, await_pred=False):
    async for k, i in iterate_with_key(it, pred, await_pred):
        if k: return i
        default = i
    if default is _NO_DEFAULT: raise ValueError('asyncutils.iters.afirsttrue_or_last: called on empty iterable without default value')
    return default
async def afirsttrue_or_first(it, default=_NO_DEFAULT, pred=None, *, await_pred=False):
    it = iterate_with_key(it, pred, await_pred)
    try: k, x = await anext(it)
    except StopAsyncIteration:
        if default is _NO_DEFAULT: raise ValueError('asyncutils.iters.afirsttrue_or_first: called on empty iterable without default value')
        return default
    if not k:
        async for k, i in it:
            if k: return i
    return x
async def afirstfalse_or_last(it, default=_NO_DEFAULT, pred=None, *, await_pred=False):
    async for k, i in iterate_with_key(it, pred, await_pred):
        if not k: return i
        default = i
    if default is _NO_DEFAULT: raise ValueError('asyncutils.iters.afirstfalse_or_last: called on empty iterable without default value')
    return default
async def afirstfalse_or_first(it, default=_NO_DEFAULT, pred=None, *, await_pred=False):
    it = iterate_with_key(it, pred, await_pred)
    try: k, x = await anext(it)
    except StopAsyncIteration:
        if default is _NO_DEFAULT: raise ValueError('asyncutils.iters.afirstfalse_or_first: called on empty iterable without default value')
        return default
    if k:
        async for k, i in it:
            if not k: return i
    return x
async def aiequals(*i, strict=True):
    try: return await aall(amap(aall_equal, azip(*i, strict=strict), await_=True))
    except ValueError: return False
async def map_if_else(pred, it, func, func_else=None, *, await_func=False, await_func_else=False, await_pred=False):
    if func_else is None and await_func_else: raise TypeError('asyncutils.iters.map_if_else: func_else cannot be None if await_func_else is True')
    async for k, i in iterate_with_key(it, pred, await_pred):
        if k: yield (await func(i)) if await_func else func(i)
        else: yield i if func_else is None else (await func_else(i)) if await_func_else else func_else(i)
async def is_sorted(it, key=None, reverse=False, strict=False, *, await_key=False):
    if key is None:
        if await_key: raise TypeError('asyncutils.iters.is_sorted: key cannot be None if await_key is True')
    else: it = amap(key, it, await_=await_key)
    a, b = tee(it); await anext(b, None)
    if reverse: b, a = a, b
    return await aall(amap(O.lt, a, b)) if strict else not await aany(amap(O.lt, b, a))
async def _am(I, K, d, a, c, /):
    I = iterate_with_key(I, K, a)
    try: k, i = await anext(I)
    except StopAsyncIteration:
        if d is _NO_DEFAULT: raise ValueError('asyncutils.iters.all_min or asyncutils.iters.all_max called on empty iterable without default value')
        return [d]
    a = (m := [i]).append
    async for x, i in I:
        if x == k: a(i)
        elif c(x, k): k, m[:] = x, (i,)
    return m
def all_min(it, key=None, default=_NO_DEFAULT, *, await_key=False, _=_am): return _(it, key, default, await_key, O.lt)
def all_max(it, key=None, default=_NO_DEFAULT, *, await_key=False, _=_am): return _(it, key, default, await_key, O.gt)
def iterate_with_key(it, key=None, await_key=False):
    if key is None:
        if await_key: raise TypeError('asyncutils.iters.iterate_with_key: key cannot be None if await_key is True')
        def k(i): return i, i
    elif await_key:
        async def k(i): return await key(i), i
    else:
        def k(i): return key(i), i
    return amap(k, it, await_=await_key)
def flat_map(*a, **k): return aflatten(amap(*a, **k))
async def extract_monotonic(it, indices):
    n = 0
    async for i in iter_to_agen(indices):
        a = i-n
        try: v = await anext(aislice(it, a, None))
        except ValueError:
            if a != -1 or i < 0: raise
        except StopAsyncIteration: raise IndexError(i) from None
        else: n += a+1; yield v
def arunning_mean(it): return amap(O.truediv, aaccumulate(it), _count(1))
async def arunning_mean_windowed(it, maxlen):
    a, p, s = (w := deque()).append, w.popleft, 0
    async for i in iter_to_agen(it):
        a(i); s += i
        if (n := len(w)) > maxlen: s -= p(); n -= 1
        yield s/n
@aawgenf2agenf
async def apowerset_of_sets(it, *, frozen=True): S = tuple(dict.fromkeys(await to_list(amap(frozenset, azip(it))))); return aflatten(astarmap((frozenset() if frozen else set()).union, acombinations(S, r)) async for r in arange(len(S)+1))
async def aserialize(it):
    l, it = B.Lock(), iter_to_agen(it)
    while True:
        async with l: x = await anext(it)
        yield x
async def aonline_sorter(it, key=None, reverse=False, *, await_key=False):
    audit('asyncutils.iters.aonline_sorter', id(it)); c = C if reverse else __import__('heapq')
    if key is None: it = [(x, i) async for i, x in aenumerate(it)]
    else: it = [(k, i, x) async for i, (k, x) in aenumerate(iterate_with_key(it, key, await_key))]
    if len(it) < 0x20000: c.heapify(it) # ruff: ignore[magic-value-comparison]
    else:
        if (e := getattr(aonline_sorter, 'executor', None)) is None: e = H.create_executor(aonline_sorter)
        H.get_loop_and_set().run_in_executor(e, c.heapify, it)
    a, b, i = partial(c.heappop, it), partial(c.heappush, it), len(it)
    if key is None:
        while it:
            if (j := (yield a()[1])) is not None: b((j, i)); i += 1
    elif await_key:
        while it:
            if (j := (yield a()[2])) is not None: b((await key(j), i, j)); i += 1
    else:
        while it:
            if (j := (yield a()[2])) is not None: b((key(j), i, j)); i += 1
async def count_cycle(it, n=None):
    if n is None: c = count(1)
    else:
        if n == 0: return
        if n < 0: raise ValueError('asyncutils.iters.count_cycle: n must be non-negative')
        c = arange(1, n)
    a = (s := []).append
    async for i in iter_to_agen(it): yield 0, i; a(i)
    async for i in azip(arepeat_each(c, len(s := tuple(s))), acycle(s)): yield i
def arepeat_each(it, n=2): return aflatten(amap(arepeat, it, arepeat(n)))
async def arepeat_last(it, default=_NO_DEFAULT):
    async for default in iter_to_agen(it): yield default # ruff: ignore[redefined-parameter-from-local]
    if default is _NO_DEFAULT: return
    if default is A.RAISE: raise A.ItemsExhausted('asyncutils.iters.arepeat_last: (async) iterable exhausted and ``default`` was :const:`~asyncutils.constants.RAISE`')
    while True: yield default
def aadjacent(pred, it, dist=1, *, await_pred=False):
    if dist < 0: raise ValueError('asyncutils.iters.aadjacent: dist must be non-negative')
    if pred is None:
        if await_pred: raise TypeError('asyncutils.iters.aadjacent: pred cannot be None if await_pred is True')
        pred = bool
    u, v = tee(it); return azip(amap(aany, window(A.AChain(arepeat(False, dist), amap(pred, u, await_=await_pred), arepeat(False, dist)), (dist<<1)+1), await_=True), v)
def agroupby_transform(it, kf=_id, vf=None, rf=None, *, await_kf=False, await_vf=False, await_rf=False):
    r = agroupby(it, kf, await_=await_kf)
    if vf is None:
        if await_vf: raise TypeError('asyncutils.iters.agroupby_transform: vf cannot be None if await_vf is True')
    else: r = ((k, amap(vf, g, await_=await_vf)) async for k, g in r)
    if rf is None:
        if await_rf: raise TypeError('asyncutils.iters.agroupby_transform: rf cannot be None if await_rf is True')
    else: r = ((k, await rf(g)) async for k, g in r) if await_rf else ((k, rf(g)) async for k, g in r)
    return r
def group_from(keys, values, strict=True): return agroupby_transform(azip(keys, values, strict=strict), _g0, _g1)
async def awindowed_complete(it, n):
    if n < 0: raise ValueError('asyncutils.iters.awindowed_complete: n must be non-negative')
    if n > (l := len(s := await to_tuple(it))): raise ValueError('asyncutils.iters.awindowed_complete: n cannot exceed the length of the iterable')
    async for i in arange(l+1): yield s[:(j := i-n)], s[j:i], s[i:]
async def aall_unique(it, key=None, *, await_key=False):
    a, b = (s := set()).add, (l := []).append
    if key is None:
        if await_key: raise TypeError('asyncutils.iters.aall_unique: key cannot be None if await_key is True')
        it = iter_to_agen(it)
    else: it = amap(key, it, await_=await_key)
    async for i in it:
        try:
            if i in s: return False
            a(i)
        except TypeError:
            if i in l: return False
            b(i)
    return True
async def anth_product(n, *i, repeat=1):
    c = M.prod(N := tuple(map(len, i := await to_tuple(amap(to_tuple, reversed(i), await_=True))*repeat)))
    if n < 0: n += c
    if not 0 <= n < c: raise IndexError(f'asyncutils.iters.anth_product: {n=} is out of range')
    a = (r := []).append
    for p, x in zip(i, N, strict=True): n, m = divmod(n, x); a(p[m])
    return tuple(reversed(r))
async def anth_permutation(it, r, n):
    l = len(it := await to_list(it))
    if r is None: r = l
    c = M.perm(l, r)
    if n < 0: n += c
    if not 0 <= n < c: raise IndexError(f'asyncutils.iters.anth_permutation: {n=} is out of range')
    a, q = [0]*r, n*M.factorial(l)//c if r < l else n
    async for d in arange(1, n+1):
        q, i = divmod(q, d)
        if 0 <= (x := n-d) < r: a[x] = i
        if q == 0: break
    return tuple(map(it.pop, a))
async def anth_combination_with_replacement(it, r, n):
    if r < 0: raise ValueError('asyncutils.iters.anth_combination_with_replacement: r must be non-negative')
    l = len(it := await to_tuple(it)); c, i, a = M.comb(l+r-1, r) if l else 0 if r else 1, 0, (b := []).append
    if n < 0: n += c
    if not 0 <= n < c: raise IndexError(f'asyncutils.iters.anth_combination_with_replacement: {n=} is out of range')
    while r:
        r -= 1
        while l >= 0:
            if n < (x := M.comb(l+r-1, r)): break
            l, i, n = l-1, i+1, n-x
        a(it[i]); await A.yield_to_event_loop
    return tuple(b)
async def adifference(it, func=O.sub, *, yield_initial=True, await_func=False):
    u, v = tee(it); i = await anext(u)
    if yield_initial: yield i
    async for i in amap(func, u, v, await_=await_func): yield i
async def aminmax(*I, default=_NO_DEFAULT):
    if not I: raise TypeError('asyncutils.iters.aminmax: expected at least 1 iterable, got none')
    if len(I) == 1: I = I[0]
    I = iter_to_agen(I)
    try: l = h = await anext(I)
    except StopAsyncIteration:
        if default is _NO_DEFAULT: raise ValueError('asyncutils.iters.aminmax: got empty iterable and default not passed') from None
        return default
    async for x, y in aziplongest(I, I, fillvalue=l): l, h = (min(l, y), max(h, x)) if y < x else (min(l, x), max(h, y))
    return l, h
async def aminmax_keyed(*I, key, await_key=False, default=_NO_DEFAULT):
    if not I: raise TypeError('asyncutils.iters.aminmax_keyed: expected at least 1 iterable, got none')
    if len(I) == 1: I = I[0]
    I = iter_to_agen(I)
    try: l = h = await anext(I)
    except StopAsyncIteration:
        if default is _NO_DEFAULT: raise ValueError('asyncutils.iters.aminmax_keyed: got empty iterable and default not passed') from None
        return default
    H = L = await key(l) if await_key else key(l)
    async for (X, x), (Y, y) in aziplongest(*(iterate_with_key(I, key, await_key) for _ in range(2)), fillvalue=(l, L)):
        if Y < X:
            if Y < L: l, L = y, Y
            if H < X: h, H = x, X
        else:
            if X < L: l, L = x, X
            if H < Y: h, H = y, Y
    return l, h
@aawgenf2agenf
async def aouter_product(f, X, Y, /, *a, _await_f_=False, **k): return batch(astarmap(C.partial(f, *((C.Placeholder, C.Placeholder) if a else ()), *a, **k), await aproduct(X, Y := await to_tuple(Y)), _await_f_), len(Y))
P.patch_function_signatures((aunzip, 'it, *, fillvalue={0}, put_batch=None, maxqsize=None, fail_fast=None'), (adifference, 'it, func={}, *, yield_initial=True, await_func=False'), (agroupby_transform, 'it, kf={}, vf=None, rf=None, *, await_kf=False, await_vf=False, await_rf=False'), (tee, 'it, n=2, *, sentinel={0}, maxqsize=None, fail_fast=None, put_batch=None'), (aonline_sorter, 'it, *, key={}, reverse=False, slow=None'), (aside_effect, 'f, it, /, *, size=None, before=None, after=None'), (polynomial_from_roots, 'roots'), (adistinct_permutations, 'it, r=None'), (abfs, _ := 'start, neighbours, *, include_start=True'), (adfs, _), (aaccumulate, 'it, func={}, *, initial=None'), (aconvolve, 'signal, kernel'), (aislice, 'it, /, *a'), (ainterleave_randomly, 'its'), (hamming_dist, 'i1, i2, /, cmpeq={}'), (aiter_idx, 'it, value, start=0, stop=None'), (amax, _ := '*it, key={}, default=_NO_DEFAULT'), (amin, _), (asample_weighted, _ := 'it, k, *, rrange={0}, rand={0}'), (asample_l, _), (arandom_combination, _ := 'it, r'), (arandom_combination_with_replacement, _), (asorted, 'it, *, key={}, reverse=False'), (aunique_justseen, _ := 'it, key={}'), (aunique_everseen, _), (agroupby, _), (vecs_eq, 'u, v, cmpeq={}, *, strict=True'), (adft, 'xarr, /'), (aidft, 'Xarr, /'), (aconsume, 'it, n=None'), (aall_equal, 'it, key={}, strict=False'), (aprepend, 'val, it'), (arandom_product, '*a, n=1'), (asattolo, 'it, /'), (aargmin, _ := 'it, key={}, default=-1'), (aargmax, _), (afactor, _ := 'n'), (extract, 'it, indices, fut=None, finish=False'), (alast, 'it, default=_NO_DEFAULT'), (aisprime, _), (aguessmax, _ := 'it, estlen, *, key={}, default=_NO_DEFAULT, finish_event=None'), (aguessmin, _), (aflatten, _ := 'it'), (arandom_derangement, _), (afreivalds, 'A, B, C, k=None'), (basic_collect, 'it, n'), (iter_task, 'it, summaryf={}'), (apadnone, 'it'), (aunzip, 'ait, put_batch=None, fillvalue={}'), (aflatten_tensor, 'tensor, base_typ={}'), (arandom_permutation, 'it, r=None')) # ty: ignore[invalid-argument-type]
del P, BaseConsumer, FakeConsumer, _pp, _pf, _tr, _ao, _ap, _mc, _gu, _ax, _xt, _bc, _fp, _so, _pr, _df, _lp, _rr, _sa, _sp, _pt, _ra, _randinst, _id, _
