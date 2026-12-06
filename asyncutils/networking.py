import asyncio as I, asyncutils as A, asyncutils._internal as M
from sys import audit
from asyncutils._internal.submodules import networking_all as __all__
ignore_os_and_value_errors = A.IgnoreErrors(OSError, ValueError)
class LineProtocol(I.Protocol, M.helpers.LoopMixinBase):
    NEWLINE, CARRIAGE_RETURN, _h = __import__('os').linesep.encode(), b'\r', A.ignore_cancellation.combined(I.InvalidStateError),
    __slots__ = '__buf', '__cl', '__dw', '__er', '__es', '__ls', '__pa', 'transport'
    def __init__(self): audit(M.helpers.fullname(self)); self.__buf, self.__ls = bytearray(), M.py312.Queue(); self.__cl = self.__pa = self.__er = self.__es = False; self.transport = self.__dw = None
    @property
    def connected_transport(self):
        if (t := self.transport) is None: raise ConnectionError('asyncutils.networking.LineProtocol: no transport connected')
        return t
    def connection_made(self, transport): self.transport = transport
    def connection_lost(self, exc):
        if t := self.transport:
            with self._h: t.close(exc)
        self.__cl = True
        if self.__buf: self.flush()
        self.signal_eof()
        if w := self.__dw:
            if not w.done(): w.set_exception(ConnectionError('asyncutils.networking.LineProtocol: transport connection lost') if exc is None else exc)
            self.__dw = None
    def close(self):
        self.__cl = True
        if t := self.transport:
            with self._h: t.close()
        self.signal_eof()
        return self.__cl
    def data_received(self, data, bufsize=None):
        if bufsize is None: bufsize = A.getcontext().LINE_PROTOCOL_DEFAULT_BUFFER_SIZE
        (b := self.__buf).extend(data)
        l = len(n := self.NEWLINE)
        while not self.__cl and (i := b.find(n)) != -1: L = bytes(b[:i]); del b[:i+l]; self.__pl(L)
        if len(b) > bufsize: self.flush()
        if self.__er and not b: self.signal_eof()
    def flush(self):
        if b := self.__buf: d = bytes(b); b.clear(); self.__pl(d)
    def signal_eof(self):
        if not self.__es: self.__es = True; self.__ls.put_nowait(None)
    def pause_writing(self):
        if self.__cl: return
        self.__pa = True
        if self.__dw is None: self.__dw = self.loop.create_future()
    def resume_writing(self):
        self.__pa = False
        if w := self.__dw:
            if not w.done(): w.set_result(None)
            self.__dw = None
    def __pl(self, data):
        self.__ls.put_nowait(data.rstrip(self.CARRIAGE_RETURN).decode(errors='replace'))
    def write_line(self, line):
        with self._h:
            if not (self.__cl or (t := self.transport) is None or t.is_closing()): self.write_literal(line.encode(errors='ignore')+self.NEWLINE)
    def write_literal(self, data): self.connected_transport.write(data)
    def eof_received(self):
        self.__er = True
        if self.__buf: self.flush()
        if not self.__cl: self.signal_eof()
    async def read_line(self):
        if (L := self.__ls).empty() and self.__cl: return None
        l = await L.get(); L.task_done(); return l
    async def drain(self):
        if self.__pa and (w := self.__dw): await w
    async def write_line_with_backpressure(self, line): await self.drain(); self.write_line(line)
    async def write_literal_with_backpressure(self, data): await self.drain(); self.write_literal(data)
class LFProtocol(LineProtocol): NEWLINE, __slots__ = b'\n', ()
class CRLFProtocol(LineProtocol): NEWLINE, __slots__ = b'\r\n', ()
class CRProtocol(LineProtocol): NEWLINE, __slots__ = b'\r', ()
class SocketTransport(I.Transport):
    __slots__ = '__b', '__c', '__e', '__l', '__p', '__pa', '__pe', '__s', '__w'; _h, ptc = A.IgnoreErrors(OSError), LineProtocol
    @property
    def loop(self): return self.__p.loop
    def __init__(self, sock=None):
        audit(M.helpers.fullname(self)); self.__rx(); (p := self.ptc()).connection_made(self); self.__s, self.__c, self.__b, self.__l, self.__p, self.__w = sock, False, bytearray(), A.getcontext().SOCKET_TRANSPORT_LIMITS, p, None; self.__pa = self.__pe = self.__e = False
        if sock is not None: self.connect_sock(sock)
    def __rx(self, _=('socket', 'sockname', 'peername')): super().__init__(dict.fromkeys(_))
    def __rr(self, sock, size=None):
        if self.__c: return
        try: d = sock.recv(A.getcontext().LINE_PROTOCOL_DEFAULT_BUFFER_SIZE if size is None else size)
        except (BlockingIOError, InterruptedError): return
        except OSError as e: M.log.warning('%s: read error', M.helpers.fullname(self)); self.close(e); return
        if d: self.__p.data_received(d)
        else: self.__p.eof_received(); self.close()
    def __dr(self, s):
        try: d = s.fileno()
        except OSError: return
        if d < 0: return
        with ignore_os_and_value_errors: self.loop.remove_reader(d)
    def connect_sock(self, sock=None):
        if sock is None and (sock := self.__s) is None: return
        self.__dr(sock); self.__s = sock; sock.setblocking(False); self.loop.add_reader(sock.fileno(), self.__rr, sock); (e := self._extra)['sockname'] = sock.getsockname()
        with self._h: e['peername'] = sock.getpeername()
    def disconnect_sock(self):
        if (s := self.__s) is None: return None
        self.__dr(s)
        with self._h: s.close()
        self.__s = None; self.__rx(); return s
    @A.dualcontextmanager
    def sock_context(self, sock):
        try: yield self.connect_sock(sock)
        finally: self.disconnect_sock()
    def __aw(self):
        if self.__w is not None or (s := self.__s) is None: return
        try: d = s.fileno()
        except OSError: return
        if d < 0: return
        self.__w = d; self.loop.add_writer(d, self.__fl)
    def __dw(self):
        if (w := self.__w) is None: return
        with ignore_os_and_value_errors: self.loop.remove_writer(w)
        self.__w = None
    def __mp(self):
        if not self.__pa and len(self.__b) >= self.__l[1]: self.__pa = True; self.__p.pause_writing()
    def __mr(self):
        if self.__pa and len(self.__b) <= self.__l[0]: self.__pa = False; self.__p.resume_writing()
    def __fl(self):
        if self.__c or (s := self.__s) is None: return
        b = self.__b
        try:
            while b:
                if (S := s.send(b)) <= 0: raise ConnectionResetError('socket.send returned 0')
                del b[:S]
        except (BlockingIOError, InterruptedError): self.__aw(); return
        except OSError as e: M.log.warning('%s: write error', M.helpers.fullname(self)); self.close(e); return
        self.__dw(); self.__mr()
        if self.__e and not b: self.__dsw()
    def __dsw(self):
        if not ((s := self.__s) is None or self.__c):
            with self._h: s.shutdown(1)
    def __sw(self): self.__pe = False; self.__fl()
    def write(self, data):
        if self.__c: return
        if data: self.__b.extend(data); self.__mp()
        if not self.__pe: self.__pe = True; self.loop.call_soon(self.__sw)
    def get_write_buffer_size(self): return len(self.__b)
    def get_write_buffer_limits(self): return self.__l
    def set_write_buffer_limits(self, high=None, low=None):
        cap = A.getcontext().SOCKET_TRANSPORT_LIMITS[1]; l, h = self.__l
        if high is None: high = h
        if low is None: low = l if high >= l else max(high>>2, 0)
        self.__l = max(0, min(low, high := max(0, min(high, cap)))), high
    def write_eof(self):
        if self.__c or self.__e: return
        self.__e = True
        if self.__b:
            if not self.__pe: self.__pe = True; self.loop.call_soon(self.__sw)
        else: self.__dsw()
    def can_write_eof(self): return True # ruff: ignore[no-self-use]
    def is_closing(self): return self.__c
    def close(self, e=None):
        if self.__c: return
        self.__c = True; self.__dw(); self.__p.connection_lost(e); self.disconnect_sock()
    def get_protocol(self): return self.__p
    def set_protocol(self, protocol):
        if not isinstance(protocol, LineProtocol): raise TypeError('asyncutils.networking.SocketTransport: protocol should be a LineProtocol')
        o, self.__p = self.__p, protocol; protocol.connection_made(self); o.connection_lost(None); self.connect_sock()
    def abort(self): self.loop.call_soon(self.close)
