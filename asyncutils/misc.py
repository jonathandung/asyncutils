# ruff: file-ignore[catch-exception-or-base-exception]
import asyncio as I, collections as c, asyncutils as A
from sys import exc_info, intern
from time import monotonic
from asyncutils._internal import helpers as H, patch as P
from asyncutils._internal.submodules import misc_all as __all__
from asyncutils.constants import _NO_DEFAULT
class StateMachine:
    __slots__ = '_et', '_ex', '_lo', '_st', '_ts'
    def __init__(self, state): self._st, self._ts, self._et, self._ex, self._lo = intern(state), c.defaultdict(lambda: c.defaultdict(set)), {}, {}, I.Lock()
    def add(self, from_state, to_state, condition=None): self._ts[intern(from_state)][intern(to_state)].add(condition)
    on_enter, on_exit = map(lambda attr: lambda self, state: lambda h, /: dict.__setitem__(getattr(self, attr), state, h) or h, __slots__[:2])
    async def transition(self, state):
        state, s = intern(state), self._st
        async with self._lo:
            if None not in (S := self._ts[s][state]):
                for _ in S:
                    if await _(s, state): break
                else: return False
            await self._helper(1); self._st = state; await self._helper(0); return True
    async def _helper(self, i, /, _=A.IgnoreErrors(KeyError), s=__slots__):
        async with _: await getattr(self, s[i])[self._st]()
    P.patch_method_signatures((_helper, 'attr'))
async def gather_with_limited_concurrency(n=None, *a, ret_exc=False):
    async def wrapped(c, s=I.Semaphore(A.getcontext().GATHER_WITH_LIMITED_CONCURRENCY_DEFAULT_MAX_CONCURRENT if n is None else n)): # ruff: ignore[function-call-in-parameter-default]
        async with s: return await c
    return await I.gather(*map(wrapped, a), return_exceptions=ret_exc)
class CallbackAccumulator(c.deque, A.ExecutorRequiredAsyncContextMixin):
    def __init__(self, name, it=(), maxlen=None, default=_NO_DEFAULT, call_once=True, default_getter=None): super().__init__(A.aiter_to_gen(it, use_futures=True), maxlen); self.t, self.call_once, self.default_getter = tuple(H.filter_out(name, default, s=_NO_DEFAULT)), call_once, (lambda: (exc_info(), {}) if name == '__exit__' else ((), {})) if default_getter is None else default_getter
    def __call__(self, *a, **k):
        for f in self: f(*a, **k)
    def __exit__(self, /, *_): a, k = self.default_getter(); self(*a, **k)
    def add(self, o, /): self.append(getattr(o, *self.t))
    def offer_last(self, o, /):
        if (x := self.maxlen) is None or x > len(self): self.add(o); return True
        return False
    @property
    def callbacks(self): return self.copy()
    def __iter__(self):
        if self.call_once:
            p = self.popleft
            while self: yield p()
        else: yield from self.callbacks
class _CacheEntry:
    __slots__ = 'loading', 'timestamp', 'value'
    def __init__(self, value, timestamp, loading=False): self.value, self.timestamp, self.loading = value, timestamp, loading
class CacheWithBackgroundRefresh(H.LoopMixinBase):
    executor = None; __slots__ = '__ca', '__dl', '__ev', '__if', '__ld', '__lo', '__pr', '__rf', '__ti', '__tk', '__tt'
    def __init__(self, ttl=None, refresh=None, *, processor=None, default_loader=None, timer=monotonic):
        C = A.getcontext()
        if ttl is None: ttl = C.BACKGROUND_REFRESH_CACHE_DEFAULT_TTL
        if refresh is None: refresh = C.BACKGROUND_REFRESH_CACHE_DEFAULT_REFRESH
        self.__ca, self.__lo, self.__ld, self.__dl, self.__if, self.__tk, self.__ev, self.__ti = {}, I.Lock(), {}, default_loader, {}, None, I.Event(), timer; self.configure(ttl, refresh, processor)
    def __contains__(self, k, /): return k in self.__ca
    def register_loader(self, key, loader): self.__ld[key] = loader
    def expired(self, key): return self.time_past(key) > self.__tt
    def should_refresh(self, key): return key in self.__ca and self.time_past(key) > self.__tt-self.__rf
    def time_past(self, key): return self.__ti()-self.__ca[key].timestamp
    def configure(self, ttl, refresh, processor=None, _=lambda *_: None): self.__tt, self.__rf, self.__pr = max(ttl, refresh), min(ttl, refresh), processor or getattr(self, '_CacheWithBackgroundRefresh__pr', _)
    def _has_loader(self, key): return self.__ld.get(key, self.__dl) is not None
    def get_loader(self, key):
        if (l := self.__ld.get(key, self.__dl)) is None: raise LookupError(f'asyncutils.misc.CacheWithBackgroundRefresh: no loader registered for key {key!r}')
        return l
    async def _process_error(self, e, background, /):
        if (x := (c := type(self)).executor) is None: x = H.create_executor(c)
        if I.iscoroutine(r := await self.loop.run_in_executor(x, self.__pr, e, background)): await r
    async def get(self, key, loader=None):
        if loader is not None: self.register_loader(key, loader)
        while True:
            if self.should_refresh(key): await self.refresh_item(key)
            async with self.__lo:
                if (e := self.__ca.get(key)) is not None and not self.expired(key): return e.value
                f = self.__if.get(key)
            await (self.load_item(key) if f is None else f)
    async def __aenter__(self):
        if self.__tk is None or self.__tk.done(): self.__ev.clear(); self.__tk = self.make(self.refresh_loop())
        return self
    async def __aexit__(self, /, *_):
        if (t := self.__tk) is not None: self.__ev.set(); await A.safe_cancel(t); self.__tk = None
    async def load_item(self, key):
        l, o = self.get_loader(key), False
        async with self.__lo:
            f = self.__if.get(key)
            if f is None:
                f = self.__if[key] = self.loop.create_future(); o, e = True, self.__ca.get(key)
                if e is not None: e.loading = True
        if not o:
            await f
            async with self.__lo: return self.__ca.get(key)
        try: v = await l(key)
        except BaseException as exc:
            async with self.__lo:
                self.__if.pop(key, None)
                if (e := self.__ca.get(key)) is not None: e.loading = False
                f.set_exception(exc); f.exception()
            raise
        e = _CacheEntry(v, self.__ti(), False)
        async with self.__lo: self.__ca[key] = e; self.__if.pop(key, None); f.set_result(e)
    async def refresh_item(self, key):
        async with self.__lo:
            if (e := self.__ca.get(key)) is None or e.loading or key in self.__if or not self._has_loader(key): return
            e.loading = True
        try: await self.load_item(key)
        except A.Critical: raise
        except A.CRITICAL: raise A.Critical
        except BaseException as e:
            async with self.__lo:
                if self.__ca.get(key) is e and key not in self.__if: e.loading = False
            if isinstance(e, I.CancelledError): raise
            await self._process_error(e, False)
    async def refresh_loop(self):
        while True:
            with A.ignore_timeout: await I.wait_for(self.__ev.wait(), timeout=self.__rf); return
            try:
                async with self.__lo: t = self.__ti()-self.__tt+self.__rf; K = [k for k, v in self.__ca.items() if not v.loading and k not in self.__if and v.timestamp < t and self._has_loader(k)]
                if K: await I.gather(*(self.make(self.refresh_item(k)) for k in K))
            except (A.Critical, I.CancelledError): raise
            except A.CRITICAL: raise A.Critical
            except BaseException as e: await self._process_error(e, True)
    async def invalidate(self, key):
        async with self.__lo: return self.__ca.pop(key, None)
    async def clear(self):
        async with self.__lo: self.__ca.clear()
    P.patch_method_signatures((__init__, 'ttl=None, refresh=None, *, processor=None, default_loader=None, timer={}'), (configure, 'ttl, refresh, processor=None'), (load_item, 'key'))
