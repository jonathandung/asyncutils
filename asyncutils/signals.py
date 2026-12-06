import signal as B, sys as M, asyncutils as A, asyncutils._internal.helpers as H
from asyncio.tasks import wait_for
from asyncutils._internal.running_console import get
from asyncutils._internal.submodules import signals_all as __all__
async def wait_for_signal(p, /, *S, timeout=None, raise_on_timeout=False, loop=None, possible_errors=(Exception,), default_on_processor_failure=None, sigs=None, logger=A._internal.log): # ruff: ignore[complex-structure,too-many-branches,too-many-statements]
    if loop is None: loop = H.get_loop_and_set()
    P, x, a, h = (S := {*S, *(A.getcontext().WAIT_FOR_SIGNAL_DEFAULT_SIGNALS if sigs is None else sigs)}).pop, 0, (F := loop.create_future()).add_done_callback, lambda s, _=None, F=F: F.done() or F.set_result(B.Signals(s)); M.audit('asyncutils.signals.wait_for_signal', S)
    if M.platform == 'win32':
        if get() is None: __import__('_warnings').warn('signals.wait_for_signal has limited functionality on Windows', RuntimeWarning, 2)
        while S:
            s = P()
            try: s = B.Signals(s)
            except ValueError: logger.exception('signals.wait_for_signal: invalid signal %r', s); continue
            try: o = B.signal(s, h)
            except OSError: logger.exception('signals.wait_for_signal: OS-level error for signal %s', s.name)
            else: a(lambda _, s=s, o=o: B.signal(s, o)); x += 1; logger.debug('signals.wait_for_signal: registered handler for signal %s', s.name)
    else:
        while S:
            s = P()
            try: o = B.getsignal(s := B.Signals(s))
            except ValueError: logger.exception('signals.wait_for_signal: invalid signal %r', s); continue
            try: loop.add_signal_handler(s, h, s)
            except NotImplementedError: break
            except PermissionError: logger.exception('signals.wait_for_signal: insufficient permissions for signal %s', s.name)
            except OSError: logger.exception('signals.wait_for_signal: OS-level error for signal %s', s.name)
            except RuntimeError: logger.exception('signals.wait_for_signal: error registering signal handler for signal %s', s.name)
            else: a(lambda _, s=s, o=o: loop.remove_signal_handler(s) and B.signal(s, o)); x += 1; logger.debug('signals.wait_for_signal: registered handler for signal %s', s.name)
    try:
        if x: logger.info('signals.wait_for_signal: signal handler registered successfully for total of %d signals', x); del x
        else: raise RuntimeError('asyncutils.signals.wait_for_signal: failed to register signal handler')
        try: s = await wait_for(F, timeout)
        except TimeoutError:
            if raise_on_timeout: raise
            return logger.warning('signals.wait_for_signal: timed out')
        logger.info('signals.wait_for_signal: signal received: %s', s.name)
        try:
            r = p(s)
            with A.ignore_type_errors: r = await r
        except possible_errors: logger.exception('signals.wait_for_signal processor %r encountered error for signal %s', p, s); return default_on_processor_failure
        except A.Critical: raise
        except A.CRITICAL: raise A.Critical
        except BaseException as e: raise RuntimeError(f'asyncutils.signals.wait_for_signal: unexpected {H.fullname(e)} in processor {p!r} for signal {s.name}') from e
        return r
    finally: await A.safe_cancel(F)
wait_for_signal.__text_signature__ = '(processor, /, *signals, sigs=None, timeout=None, raise_on_timeout=False, loop=None, possible_errors=<unrepresentable>, default_on_processor_failure=None, logger=<unrepresentable>)' # ty: ignore[missing-attribute]
