# ruff: file-ignore[blind-except]
import asyncio as I, collections as c, asyncutils as A
from sys import audit, exc_info, intern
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
    async def wrapped(c, s=I.Semaphore(A.getcontext().GATHER_WITH_LIMITED_CONCURRENCY_DEFAULT_MAX_CONCURRENT if n is None else n)): # ruff: ignore[function-call-in-default-argument]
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
class CacheWithBackgroundRefresh(H.LoopMixinBase):
    _executor = None; __slots__ = '__c', '__e', '__ld', '__lo', '__p', '__r', '__ti', '__tk', '__ttl'
    def __init__(self, ttl=None, refresh=None, *, processor=None, default_loader=None, timer=monotonic):
        C = A.getcontext()
        if ttl is None: ttl = C.BACKGROUND_REFRESH_CACHE_DEFAULT_TTL
        if refresh is None: refresh = C.BACKGROUND_REFRESH_CACHE_DEFAULT_REFRESH
        audit(H.fullname(self), ttl, refresh); super().__init__(); self.__c, self.__lo, self.__ld, self.__tk, self.__e, self.__ti = {}, I.Lock(), c.defaultdict(lambda: default_loader), None, I.Event(), timer; self.configure(ttl, refresh, processor)
    def __contains__(self, k, /): return k in self.__c
    def register_loader(self, key, loader): self.__ld[key] = loader
    def expired(self, key): return self.time_past(key) > self.__ttl
    def should_refresh(self, key): return self.time_past(key) > self.__ttl-self.__r if key in self else False
    def time_past(self, key): return self.__ti()-self.__c[key].timestamp
    def configure(self, ttl, refresh, processor=None, _=lambda *_: None): self.__ttl, self.__r, self.__p = max(ttl, refresh), min(ttl, refresh), processor or getattr(self, '_processor', _)
    def get_loader(self, key):
        if (k := self.__ld[key]) is None: raise LookupError(f'asyncutils.misc.CacheWithBackgroundRefresh: no loader registered for key {key!r}')
        return k
    async def _process_error(self, e, b, /):
        if (x := (c := type(self))._executor) is None: x = H.create_executor(c)
        if I.iscoroutine(r := await self.loop.run_in_executor(x, self.__p, e, b)): await r
    async def get(self, key, loader=None):
        async with self.__lo:
            if loader is not None: self.register_loader(key, loader)
            if self.should_refresh(key): await self.refresh_item(key)
            if key not in self.__c or self.expired(key): await self.load_item(key)
            return self.__c[key].value
    async def __aenter__(self):
        if self.__tk is None: self.__e.clear(); self.__tk = self.make(self.refresh_loop())
    async def __aexit__(self, /, *_):
        if t := self.__tk: self.__e.set(); await A.safe_cancel(t); self.__tk = None
    async def load_item(self, key, _=c.namedtuple('CacheEntry', 'value timestamp loading', module='asyncutils.misc')):
        _ = _(await self.get_loader(key)(key), self.__ti(), False)
        async with self.__lo: self.__c[key] = _
    async def refresh_item(self, key):
        async with self.__lo:
            if key not in self.__ld or (t := self.__c.get(key)) is None or t.loading: return
            t.loading = True
        try: await self.load_item(key)
        except A.Critical: raise
        except A.CRITICAL: raise A.Critical
        except BaseException as e: t.loading = False; await self._process_error(e, False)
    async def refresh_loop(self):
        r, t = self.__r, []
        while True:
            await I.sleep(r)
            try:
                async with self.__lo: d, f = self.__ti()-self.__ttl+self.__r, self.refresh_item; t.extend(self.make(f(k)) for k, v in self.__c.items() if not v.loading and d > v.timestamp)
                if t: await I.gather(*t); t.clear()
            except A.Critical: raise
            except A.CRITICAL: raise A.Critical
            except I.CancelledError: raise
            except BaseException as e: await self._process_error(e, True)
    async def invalidate(self, key):
        async with self.__lo: return self.__c.pop(key, None)
    async def clear(self):
        async with self.__lo: self.__c.clear()
    P.patch_method_signatures((__init__, 'ttl=None, refresh=None, *, processor=None, default_loader=None, timer={}'), (configure, 'ttl, refresh, processor=None'), (load_item, 'key'))
