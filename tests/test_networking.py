import asyncio, pytest, socket
from asyncutils.networking import *
from tests.conftest import mk
class FakeTransport:
    def __init__(self):
        self.written = bytearray()
        self.closed = False
        self.closing = False
    def write(self, data): self.written.extend(data)
    def is_closing(self): return self.closing
    def close(self, _=None):
        self.closed = True
        self.closing = True
@pytest.fixture
def transp(): return FakeTransport()
@pytest.fixture
def proto(): return LineProtocol()
def test_close_marks_closed(proto, transp):
    proto.connection_made(transp)
    assert proto.close() is True
    assert transp.closed
    assert proto.close() is True
def test_socket_transport_uses_line_protocol():
    st = SocketTransport()
    old = st.get_protocol()
    assert isinstance(old, LineProtocol)
    with pytest.raises(TypeError): st.set_protocol(5) # ty: ignore[invalid-argument-type]
    new = LFProtocol()
    st.set_protocol(new)
    assert st.get_protocol() is new
    assert st.get_protocol() is not old
    assert st.can_write_eof()
def test_socket_transport_write_buffer_limits():
    st = SocketTransport()
    st.set_write_buffer_limits(high=4096, low=1024)
    assert st.get_write_buffer_limits() == (1024, 4096)
    st.set_write_buffer_limits(high=10**9, low=-5)
    lo, hi = st.get_write_buffer_limits()
    assert lo >= 0
    assert hi <= 10**9
def test_newline_variants():
    assert LFProtocol.NEWLINE == b'\n'
    assert CRLFProtocol.NEWLINE == b'\r\n'
    assert CRProtocol.NEWLINE == b'\r'
def test_connection_made_sets_transport(proto, transp):
    with pytest.raises(ConnectionError): _ = proto.connected_transport
    proto.connection_made(transp)
    assert proto.transport is transp
    assert proto.connected_transport is transp
def test_write_line_appends_newline(proto, transp):
    proto.connection_made(transp)
    proto.write_line('hi')
    assert bytes(transp.written) == b'hi'+proto.NEWLINE
def test_write_line_ignores_when_closing(proto, transp):
    transp.closing = True
    proto.connection_made(transp)
    proto.write_line('hi')
    assert bytes(transp.written) == b''
def test_write_literal_writes_raw(proto, transp):
    proto.connection_made(transp)
    proto.write_literal(b'raw')
    assert bytes(transp.written) == b'raw'
@pytest.mark.skipif('sys.platform == "win32"')
def test_socket_transport_disconnect_returns_sock():
    a, b = socket.socketpair()
    try:
        st = SocketTransport(a)
        sock = st.disconnect_sock()
        assert sock is a
        assert st.disconnect_sock() is None
    finally:
        a.close()
        b.close()
@mk
async def test_write_line_with_backpressure_drains_first(proto, transp):
    proto.connection_made(transp)
    proto.pause_writing()
    fut = proto.loop.create_future()
    proto._LineProtocol__dw = fut
    task = asyncio.create_task(proto.write_line_with_backpressure('x'))
    await asyncio.sleep(0)
    assert bytes(transp.written) == b''
    proto.resume_writing()
    await task
    assert bytes(transp.written) == b'x'+proto.NEWLINE
@mk
async def test_eof_received_flushes_and_signals(proto, transp):
    proto.connection_made(transp)
    proto.data_received(b'tail')
    proto.eof_received()
    assert await proto.read_line() == 'tail'
@mk
async def test_eof_received_signal_none_when_empty(proto, transp):
    proto.connection_made(transp)
    proto.eof_received()
    assert await proto.read_line() is None
@mk
@pytest.mark.skipif('sys.platform == "win32"')
async def test_socket_transport_integration_socketpair():
    a, b = socket.socketpair()
    a.setblocking(False)
    b.setblocking(False)
    st = SocketTransport(a)
    p = st.get_protocol()
    received = bytearray()
    def on_readable():
        try:
            chunk = b.recv(4096)
        except BlockingIOError:
            return
        if not chunk:
            st.loop.remove_reader(b.fileno())
            return
        received.extend(chunk)
    st.loop.add_reader(b.fileno(), on_readable)
    p.write_line('hello')
    st.loop.call_soon(st.loop.stop)
    try:
        await asyncio.sleep(0.05)
    finally:
        st.loop.remove_reader(b.fileno())
        st.close()
        b.close()
    assert bytes(received) == b'hello\n'
@mk
@pytest.mark.skipif('sys.platform == "win32"')
async def test_socket_transport_read_path_eof():
    a, b = socket.socketpair()
    a.setblocking(False)
    b.setblocking(False)
    st = SocketTransport(a)
    p = st.get_protocol()
    b.sendall(b'line\n')
    b.shutdown(socket.SHUT_WR)
    lines = []
    try:
        while True:
            item = await asyncio.wait_for(p.read_line(), timeout=1.0)
            if item is None:
                break
            lines.append(item)
    except TimeoutError: ...
    finally:
        st.close()
        b.close()
    assert lines == ['line']
@mk
async def test_data_received_splits_lines(transp):
    proto = LFProtocol()
    proto.connection_made(transp)
    proto.data_received(b'hello\nworld\n')
    assert await proto.read_line() == 'hello'
    assert await proto.read_line() == 'world'
    proto.data_received(b'line\r\n')
    proto.flush()
    assert await proto.read_line() == 'line'
    proto.data_received(b'part')
    task = asyncio.create_task(proto.read_line())
    await asyncio.sleep(0)
    assert not task.done()
    proto.data_received(b'ial\n')
    proto.flush()
    await asyncio.sleep(0)
    assert task.result() == 'partial'
    proto.data_received('épée'.encode())
    proto.flush()
    assert await proto.read_line() == 'épée'
