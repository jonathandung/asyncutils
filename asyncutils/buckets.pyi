from types import TracebackType
from typing import overload
from ty_extensions import JustFloat
from ._internal.helpers import LoopMixinBase
from ._internal.prots import ExcType, Timer
from .mixins import AsyncContextMixin
__all__ = 'LeakyBucket', 'TokenBucket'
class TokenBucket:
    '''
    | A token bucket rate limiter that controls the rate of operations.
    | The bucket fills up with tokens at a fixed rate, with each operation consuming a certain amount of tokens.
    | If there are not enough tokens, the operation must wait until there are.
    '''
    def __init__(self, rate: float, capacity: float, timer: Timer=...):
        '''
        * ``rate``: The number of tokens the bucket gains per time interval as a float, as defined by the timer.
        * ``capacity``: The maximum number of tokens the bucket can hold as a float.
        * ``timer`` (optional): A function such as :func:`time.time` that returns the current time; default :func:`~time.monotonic`.
        '''
    async def consume(self, tokens: float=...) -> None: '''Consume tokens from the bucket as described. The default amount to consume if ``tokens`` is not passed can be set through :const:`~asyncutils.context.Context.TOKEN_BUCKET_DEFAULT_CONSUME_TOKENS`.'''
    @property
    def capacity(self) -> JustFloat: '''The capacity of the bucket.'''
class LeakyBucket(AsyncContextMixin[LeakyBucket], LoopMixinBase):
    '''
    | A leaky bucket rate limiter with adaptive flow control. Use as a context manager.
    | In the context, tokens leak from the bucket at a constant rate. Operations can add tokens to the bucket.
    | The bucket includes an adaptive factor that adjusts based on current fill level to provide smoother rate limiting under varying loads, as dictated by :const:`~asyncutils.context.Context.LEAKY_BUCKET_ADJMAP`, a sequence of dictionaries with keys 'mincap', 'lbound', 'lfactor', 'ubound', 'ufactor' strictly decreasing in ``mincap``.
    | The first entry such that ``mincap`` does not exceed the current capacity of the bucket will be used.
    | If the current :attr:`factor` is less than ``lbound``, it is multiplied by ``lfactor``. If it is more than ``ubound``, it is multiplied by ``ufactor``.
    '''
    def __init__(self, capacity: float, leak: float, min_factor: float=..., max_factor: float=..., external_factor_settable: bool=..., timer: Timer=...):
        '''
        * ``capacity``: The maximum number of tokens the bucket can hold
        * ``leak``: The rate at which tokens leak from the bucket
        * ``min_factor`` (optional): Minimum adaptive factor; default :const:`~asyncutils.context.Context.LEAKY_BUCKET_DEFAULT_MIN_FACTOR`.
        * ``max_factor`` (optional): Maximum adaptive factor; default :const:`~asyncutils.context.Context.LEAKY_BUCKET_DEFAULT_MAX_FACTOR`.
        * ``external_factor_settable`` (optional): Whether the factor attribute can be modified; default :const:`~asyncutils.context.Context.LEAKY_BUCKET_DEFAULT_EXT_CAN_SET_FACTOR`.
        '''
    @overload
    def __exit__(self, exc_typ: ExcType, exc_val: BaseException, exc_tb: TracebackType, /) -> None: ...
    @overload
    def __exit__(self, exc_typ: None, exc_val: None, exc_tb: None, /) -> None: '''Stop draining the tokens in the bucket.'''
    async def acquire(self, amount: float=...) -> bool: '''Attempt to add ``amount`` tokens to the bucket immediately (default :const:`~asyncutils.context.Context.LEAKY_BUCKET_DEFAULT_ACQUIRE_TOKENS`); return success.'''
    async def wait_for_tokens(self, amount: float=...) -> JustFloat:
        '''
        Keep asynchronously sleeping, with a maximum interval of :const:`~asyncutils.context.Context.LEAKY_BUCKET_WAIT_FOR_TOKENS_TICK` each time, until ``amount`` tokens can be added to the bucket *at once* (default :const:`~asyncutils.context.Context.LEAKY_BUCKET_DEFAULT_WAIT_FOR_TOKENS_TOKENS`), and do so, returning the total wait time.

        .. note::
          The sleep interval is calculated based on the amount of tokens requested, the current number of tokens, the bucket capacity, the leaking
          rate and the current factor.
        '''
    @property
    def factor(self) -> float: '''The current adaptive factor.'''
    @factor.setter
    def factor(self, value: float, /) -> None: '''Manually set the adaptive factor to ``value``, clamped to ``min_factor`` and ``max_factor``.'''
