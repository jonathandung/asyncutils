from asyncio import CancelledError, create_task, gather, sleep
from collections import Counter, deque
from enum import IntEnum
from fractions import Fraction
from operator import is_, mul
from random import choice, randint, random, shuffle
from pytest import fail, raises
from asyncutils import ItemsExhausted, MoreThanOne, iterf
from asyncutils.base import *
from asyncutils.iterclasses import *
from asyncutils.iters import *
from tests.conftest import sg
def test_aiter_to_gen(): assert frozenset(map(len, map(frozenset, zip(aiter_to_gen(arange(10)), range(10), strict=True)))) == frozenset((1,))
async def test_padded():
    assert await vecs_eq(apadded(empty_agen(), 1, 4), (1, 1, 1, 1))
    assert await vecs_eq(apadded(arange(5), 0, 1), (0, 1, 2, 3, 4))
    assert await vecs_eq(apadded(acycle(arange(3)), object()), (0, 1, 2, 0, 1, 2, 0, 1, 2, 0, 1, 2, 0, 1, 2, 0), strict=False)
    assert await vecs_eq(apadded(arange(4), -1, 6), (0, 1, 2, 3, -1, -1))
    assert await vecs_eq(apadnone(arange(3), 9), (0, 1, 2, None, None, None, None, None, None))
async def test_iter_to_agen(): assert await vecs_eq(iter_to_agen(range(10)), arange(10))
async def test_amap():
    assert await vecs_eq(amap(1 .__lshift__, arange(10)), apowers_of_two(), strict=False)
    assert await vecs_eq(amap(int .__add__, arange(3), arange(1, 5)), arange(1, 6, 2))
    with raises(ValueError, match=r'asyncutils\.iters\.azip: iterable 2 longer than shortest iterable'): await aconsume(amap(int.__add__, arange(3), arange(1, 5), strict=True))
async def test_drop():
    assert await vecs_eq(aprepend(2, drop(arange(1, 8, 2), 1)), asieve(8))
    assert await vecs_eq(drop(arange(10), 0), arange(10))
    assert await aisempty(drop(arange(10), 15))
async def test_take():
    assert await aiequals(take(atabulate(aisprime), 10), atabulate_finite(aisprime, 10), (False, False, True, True, False, True, False, True, False, False))
    assert await aisempty(take(arange(10), 0))
    assert await vecs_eq(take(arange(10), 15), arange(10))
    assert await vecs_eq(take(arange(3), 5, 0), (0, 1, 2, 0, 0))
async def test_pad_using():
    assert await vecs_eq(pad_using(arange(2, 7), aisprime, 10), (2, 3, 4, 5, 6, True, False, True, False, False))
    assert await vecs_eq(pad_using(arange(3, 10, 2), aisprime), (3, 5, 7, 9, False, True, False), strict=False)
async def test_collect(): assert [*range(10), 3, 3, 3, 3, 3] == await to_list(AChain(arange(10), arepeat(3, 5))) == await collect(arange(10), 15, 3)
async def test_aisprime(): assert await vecs_eq(afilter(aisprime, range(1, 501), await_=True), asieve(500))
async def test_agives(): assert await aall_equal(aenumerate(agives(0)), strict=True)
async def test_anth():
    assert await anth([], 2, default=0) == 0
    assert await anth((1, 4, 7, 9, 13), 4) == 13
    assert await anth(acycle(count(5)), 3) == 8
    with raises(StopAsyncIteration): await anth((), 0)
    with raises(ValueError, match=r'asyncutils\.iters\.alast: called on empty iterable without default value'): await anth_or_last(empty_agen(), 1)
async def test_nth_combinatorics():
    assert await vecs_eq(anth_combination(arange(5), 3, 5), (0, 3, 4))
    assert await anth_permutation('ghijk', 2, 5) == ('h', 'i')
    assert await anth_combination_with_replacement(range(5), 3, 5) == (0, 1, 1)
async def test_mark_ends():
    assert await vecs_eq(mark_ends(arange(10)), ((True, False, 0), (False, False, 1), (False, False, 2), (False, False, 3), (False, False, 4), (False, False, 5), (False, False, 6), (False, False, 7), (False, False, 8), (False, True, 9)))
    assert await at_most_one(mark_ends(agives(5))) == (True, True, 5)
    assert await aisempty(mark_ends(empty_agen()))
async def test_locate():
    assert await vecs_eq(locate(arange(10, 23, 3), 1 .__and__), (1, 3))
    assert await vecs_eq(locate((-3, 0, (), True, 'c', b'', False)), (0, 3, 4))
async def test_runs():
    assert await vecs_eq(increasing_runs((1, 3, 7, 6, -2, -2, -2, 4, -2, 5, 2, 5, 0, 8)), ([1, 3, 7], [6], [-2], [-2], [-2, 4], [-2, 5], [2, 5], [0, 8]))
    assert await vecs_eq(decreasing_runs((1, 3, 7, 6, -2, -2, -2, 4, -2, 5, 2, 5, 0, 8)), ([1], [3], [7, 6, -2], [-2], [-2], [4, -2], [5, 2], [5, 0], [8]))
async def test_canonical():
    t = tuple(object() for _ in range(5))
    x = await acanonical(t)
    assert await acanonical(t) == x
    y = await acanonical((t[0], t[2], t[4]))
    assert x.index(y[0]) < x.index(y[1]) < x.index(y[2])
async def test_sorted():
    assert await asorted((3, 6, 2, 3, 9, -1, -1, 10)) == [-1, -1, 2, 3, 3, 6, 9, 10]
    assert await asorted(empty_agen()) == []
    assert await asorted({5, 9, 2, 3, 10, 4, 6, 17}) == [2, 3, 4, 5, 6, 9, 10, 17]
    assert await asorted([2, 1, 13, 5, 9, -3, -7], reverse=True) == [13, 9, 5, 2, 1, -3, -7]
    assert await asorted((14, 8, 6, 3), reverse=True) == [14, 8, 6, 3]
    assert await asorted((3, 6, 8, 14)) == [3, 6, 8, 14]
    assert await asorted((13, 3, 5, 9, -2), key=5 .__rmod__) == [5, 13, 3, -2, 9]
@sg
async def test_distinct_permutations():
    assert await vecs_eq(adistinct_permutations(arange(3), 2), ((0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)))
    assert await asorted(adistinct_permutations([1, 0, 1])) == [(0, 1, 1), (1, 0, 1), (1, 1, 0)]
    assert await vecs_eq(adistinct_permutations((1, True, '3')), ((1, True, '3'), (1, '3', True), ('3', 1, True)))
async def test_derangements():
    assert await at_most_one(aderangements(())) == ()
    assert await vecs_eq(aderangements([0, 2, 3], 2), ((2, 0), (2, 3), (3, 0)))
    assert await vecs_eq(aderangements(arange(1, 5)), ((2, 1, 4, 3), (2, 3, 4, 1), (2, 4, 1, 3), (3, 1, 4, 2), (3, 4, 1, 2), (3, 4, 2, 1), (4, 1, 2, 3), (4, 3, 1, 2), (4, 3, 2, 1)))
    assert await vecs_eq(aderangements(('Alice', 'Bob', 'Bob')), (('Bob', 'Bob', 'Alice'), ('Bob', 'Alice', 'Bob')))
@sg
async def test_partition():
    assert await aall(await aisempty(x) for x in apartition(None, empty_agen()))
    x, y = apartition(1 .__and__, arange(10))
    assert await vecs_eq(x, arange(1, 10, 2))
    assert await vecs_eq(y, arange(0, 10, 2))
    x, y = apartition(0 .__lt__, arange(1, 11))
    assert await vecs_eq(x, arange(1, 11))
    assert await aisempty(y)
async def test_iter_except(): assert await vecs_eq(arange(5), aiterexcept(arange(5).__anext__, StopAsyncIteration))
async def test_ailen():
    assert await ailen(empty_agen()) == 0
    for _ in range(5):
        x = randint(1, 100000)
        i = arange(x)
        assert await ailen(i) == x
        assert await aisempty(i)
async def test_aiterate():
    async def f(x): return x*3+1 if x&1 else x>>1
    assert await vecs_eq(aiterate(f, 6), (6, 3, 10, 5, 16, 8, 4, 2, 1, 4, 2, 1), strict=False)
async def test_count():
    assert await aiequals(count(1, 2), count(1.0, 2), (1, 3, 5, 7), strict=False)
    assert await vecs_eq(count(1, 1.5), (1.0, 2.5, 4.0, 5.5), strict=False)
    assert await vecs_eq(count(1.5, 1.25), (1.5, 2.75, 4.0, 5.25), strict=False)
    assert await vecs_eq(count(1.75, 3), (1.75, 4.75, 7.75, 10.75), strict=False)
async def test_unique_to_each():
    assert await aunique_to_each({'A', 'B'}, {'B', 'C'}, {'B', 'D'}) == (('A',), ('C',), ('D',))
    assert tuple(map(''.join, await aunique_to_each('mississippi', 'missouri'))) == ('pp', 'our') # cspell: disable-line
async def test_interleave():
    assert await vecs_eq(ainterleave_stopearly(arange(5), arange(3, 13, 3), arange(-1, 10, 2)), (0, 3, -1, 1, 6, 1, 2, 9, 3, 3, 12, 5))
    assert await vecs_eq(ainterleave_longest(arange(5), arange(3, 13, 3), arange(-1, 10, 2)), (0, 3, -1, 1, 6, 1, 2, 9, 3, 3, 12, 5, 4, 7, 9))
    assert await vecs_eq(ainterleave_evenly((arange(5), arange(3, 13, 3), arange(-1, 10, 2)), (5, 4, 6)), (-1, 0, 3, 1, 1, 3, 2, 6, 5, 9, 7, 3, 9, 4, 12))
    assert Counter(await to_list(ainterleave_randomly((arange(5), arange(3, 13, 3), arange(-1, 10, 2))))) == Counter({3: 3, 1: 2, 9: 2, -1: 1, 0: 1, 2: 1, 6: 1, 5: 1, 7: 1, 4: 1, 12: 1})
async def test_batching():
    async def f(n): return await n()+await n(), await n()
    assert await vecs_eq(batching(arange(10), f), ((1, 2), (7, 5), (13, 8)))
async def test_cycle(): assert await vecs_eq(acycle(arange(4)), (0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3, 0), strict=False)
async def test_azip():
    I = azip([1], arange(3), strict=True)
    with raises(ValueError, match=r'asyncutils\.iters\.azip: iterable 2 longer than shortest iterable'): # ruff: ignore[pytest-raises-with-multiple-statements]
        async for i in I: assert i == (1, 0)
    assert await vecs_eq(azip(arange(5), arange(2, 5), arange(3, 9)), ((0, 2, 3), (1, 3, 4), (2, 4, 5)))
    assert await vecs_eq(azip(arange(10), range(10, 20), strict=True), ((0, 10), (1, 11), (2, 12), (3, 13), (4, 14), (5, 15), (6, 16), (7, 17), (8, 18), (9, 19)), strict=True)
    assert await vecs_eq(azip(arange(4, 8), arange(3), strict=False), ((4, 0), (5, 1), (6, 2)))
    assert await vecs_eq(aziplongest(range(3), arange(1, 4)), apairwise(range(4)))
    assert await vecs_eq(aziplongest(arange(4), range(2, 13, 2), [9, 6, 4, 3, 5]), ((0, 2, 9), (1, 4, 6), (2, 6, 4), (3, 8, 3), (None, 10, 5), (None, 12, None)))
    assert await vecs_eq(aziplongest((b'g', b'd', b'b', b'h'), (b'c', b'f', b'e'), fillvalue=b'a'), ((b'g', b'c'), (b'd', b'f'), (b'b', b'e'), (b'h', b'a')))
async def test_duplicates():
    assert await vecs_eq(duplicates((3, 5, 1, 1, 1, 5, 2, 3, 9, 9, 2, 3)), (1, 5, 3, 9, 2))
    assert await aisempty(duplicates(arange(10)))
    assert await aisempty(duplicates(empty_agen()))
async def test_sleep_forever():
    task = create_task(c := sleep_forever())
    await sleep(0.1)
    assert not task.done()
    task.cancel('message')
    assert c.cr_suspended
    assert not c.cr_running
    assert c.cr_await
    with raises(CancelledError, match='message'): await task
    with raises(RuntimeError, match='cannot reuse already awaited coroutine'): await c
async def test_dummies():
    await gather(yield_to_event_loop, dummy_task)
    for i in dummy_task: fail(f'dummy_task should be empty; got {i}')
    async for i in aloops(2048): assert i is None
    assert await aall_equal(aloops(3000), strict=True)
async def test_adisembowel():
    assert await vecs_eq(aappend(0, adisembowel([1, 2, 3])), areversed(range(4)), is_)
    d = deque()
    async for i in AChain.from_iterable(amap(arange, arange(1, 4))): d.append(i)
    assert await vecs_eq(adisembowel_left(d), await agather(amap(sleep.__get__(0), (0, 0, 1, 0, 1, 2))), is_)
async def test_agather():
    assert await agather(empty_agen(), return_exceptions=True) == []
    assert await agather(empty_agen()) == []
    assert await agather(sleep(0, i) async for i in arange(5)) == [0, 1, 2, 3, 4]
async def test_aaccumulate(): assert await vecs_eq(aaccumulate(range(10)), (0, 1, 3, 6, 10, 15, 21, 28, 36), strict=False)
async def test_aonline_sorter():
    s = aonline_sorter([-1, -2], key=hash)
    assert await anext(s) == -1
    assert await s.asend(3) == -2
    assert await s.asend(-4) == -4
    assert await s.asend(5) == 3
    assert await vecs_eq(s, (5,))
async def test_bucket():
    bucket = ABucket((10, 20, 30, 11, 21, 31, 12, 22, 23, 33), 10 .__rfloordiv__)
    assert await bucket.contains(1)
    assert not await bucket.contains(4)
    assert await bucket.contains(2)
    assert await anext(bucket[1]) == 10
    assert await collect(bucket[1]) == [11, 12]
    assert await basic_collect(bucket[3]) == [30, 31, 33]
    assert await to_list(bucket[2]) == [20, 21, 22, 23]
    assert await to_tuple(bucket[0]) == ()
    assert await aisempty(bucket)
async def test_convert():
    assert await to_deque(arange(4), 3) == await to_deque(range(-2, 4), 3) == deque(range(1, 4))
    assert await to_set(amap(3 .__and__, arange(13))) == set(range(4))
    assert await to_set(amap(5 .__and__, range(14)), True) == frozenset((0, 1, 4, 5))
async def test_abrent():
    shuffle(l := list(Set := IntEnum('Set', 'A B C D E F G H I J', module=__name__)))
    d = dict(zip(Set, l, strict=True))
    async def next_node(x): return d[x]
    c = choice(l)
    n, la, mu = await abrent(next_node, c)
    assert type(n) is Set
    assert await iterf(mu)(next_node)(c) is n
    s = {c}
    for _ in range(la-1):
        c = d[c]
        assert c not in s
        s.add(c)
    assert d[c] is n
async def test_tee():
    x, y, z = tee(arange(5), 3)
    assert await anext(x) == 0
    assert await gather(anext(y), anext(z), anext(y), anext(x), anext(x)) == [0, 0, 1, 1, 2]
    assert await anext(y) == 2
    assert await gather(anext(x), anext(z), anext(y), anext(z)) == [3, 1, 3, 2]
    assert await anext(z) == 3
    async for i in AChain(x, y, z): assert i == 4
async def test_merge():
    assert await aisempty(merge())
    assert await to_set(merge(arange(5), arange(5, 7), arange(7, 11))) == set(range(11))
    assert Counter(await to_list(merge((1, 2, 3, 'a'), ['a', 'b', 'c', b'x'], {b'x', b'y', b'z', 1}))) == Counter({1: 2, 2: 1, 3: 1, 'a': 2, 'b': 1, 'c': 1, b'x': 2, b'y': 1, b'z': 1})
async def test_aunzip():
    with raises(ItemsExhausted, match=r'asyncutils\.iters\.aunzip: no items in iterable to unzip'): await aunzip([])
    x, y, z = await aunzip(tuple(range(i, i+3)) for i in range(1, 8, 3))
    assert await vecs_eq(x, (1, 4, 7), strict=True)
    assert await anext(z) == 3
    assert await gather(anext(y), anext(z)) == [2, 6]
    assert await gather(anext(z), anext(y), anext(y)) == [9, 5, 8]
    assert await aall(amap(aisempty, (x, y, z), await_=True))
async def test_asample():
    assert await asample_l(arange(3), 0) == []
    with raises(ItemsExhausted): await asample_l(empty_agen(), 20)
    assert await asample_l(range(3), 3) == [0, 1, 2]
    assert len(frozenset(await asample_l(arange(15), 4))) == 4
    assert await asample_weighted(((4, 1.0), (2, 0.0), (6, 0.0)), 1) == [4]
async def test_outer_product():
    assert await vecs_eq(aouter_product(mul, arange(1, 4), arange(1, 6)), ([1, 2, 3, 4, 5], [2, 4, 6, 8, 10], [3, 6, 9, 12, 15]))
    assert await vecs_eq(aouter_product(lambda a, b, s: f'{a}{s}{b}', ['A', 'B', 'C', 'D'], [1, 3, 7], s=':'), (['A:1', 'A:3', 'A:7'], ['B:1', 'B:3', 'B:7'], ['C:1', 'C:3', 'C:7'], ['D:1', 'D:3', 'D:7']))
async def test_difference():
    assert await aiequals(adifference(aaccumulate(arange(7))), aaccumulate(adifference(arange(7))), arange(7))
    assert await vecs_eq(adifference((1, 2, 6, 24, 120, 720), int.__floordiv__), arange(1, 7))
async def test_side_effects():
    c = 0
    async def f(_):
        nonlocal c
        c += 1
    def h(_):
        nonlocal c
        c += 1
    assert await vecs_eq(range(10), aside_effect(f, arange(10)))
    assert await vecs_eq(range(10), aside_effect(h, arange(10), await_=False))
    l = []
    async def g(_): l.extend(_)
    def j(_): l.extend(_)
    assert await vecs_eq(range(12), aside_effect(g, arange(12), size=3))
    l.clear()
    assert await vecs_eq(range(12), aside_effect(j, arange(12), size=3, await_=False))
    assert l == list(range(12))
async def test_peek():
    p = APeekable(arange(5))
    assert await p.peek() == 0
    assert await p.can_peek()
    p.prepend(-2, -1)
    assert await p.can_peek()
    assert await p.peek() == -2
    assert await p[4] == 2
    p.append(5, 6)
    assert await vecs_eq(p, range(-2, 7))
async def test_fmap():
    assert await fmap((amin, amax), (5, 2, 7, 8, 1)) == [1, 8]
    assert await vecs_eq(fmap_sequential((amin, amax), (1, 8, 7, 2, 5)), (1, 8))
    assert await vecs_eq(fmap_parallel((amin, amax), (7, 2, 8, 1, 5)), (1, 8))
async def test_starmap():
    async def gen1():
        yield {'a': 1, 'b': 2, 'c': 5}
        yield {'a': 3, 'b': 4, 'c': 6}
    async def gen2():
        yield (3, 4, 6)
        yield (1, 2, 5)
    async def gen3():
        yield (1, 2, 3), {'a': 4, 'b': 5, 'c': 6}
        yield (6, 5, 4), {'a': 3, 'b': 2, 'c': 1}
    def f(*, a, b, c): return u(a, b, c)
    async def g(*, a, b, c): return u(c, b, a)
    def u(a, b, c, /): return a*49+b*7+c
    async def v(a, b, c, /): return u(c, b, a)
    def s(x, y, z, /, *, a, b, c): return x*16807+y*2401+z*343+a*49+b*7+c
    async def t(x, y, z, /, *, a, b, c): return x+y*7+z*49+a*343+b*2401+c*16807
    assert await vecs_eq(adouble_starmap(f, gen1()), (68, 181))
    assert await vecs_eq(adouble_starmap(g, gen1(), await_=True), (260, 325))
    assert await vecs_eq(astarmap(u, gen2()), (181, 68))
    assert await vecs_eq(astarmap(v, gen2(), await_=True), (325, 260))
    assert await vecs_eq(astarmap_with_kwds(s, gen3()), (22875, 114381))
    assert await vecs_eq(astarmap_with_kwds(t, gen3(), await_=True), (114381, 22875))
async def test_aall_aany():
    assert await aall(arange(1, 5))
    assert not await aall(arange(-1, 1))
    assert await aany(arange(-1, 1))
    assert await aall(amap(1 .__and__, arange(3, 18, 2)))
    assert await aall(())
    assert not await aany(())
async def test_iterate_with_key():
    assert await vecs_eq(iterate_with_key(range(3), None), ((0, 0), (1, 1), (2, 2)))
    assert await vecs_eq(iterate_with_key(arange(4), 2 .__mul__), ((0, 0), (2, 1), (4, 2), (6, 3)))
async def test_min_max():
    assert await amin(6, -1, 7, 2) == -1
    assert await amin((), default='a') == 'a'
    assert await amax(-5, -4, 8, -3) == 8
    assert await amax([], default='b') == 'b'
    assert await amin({1, 5, -2, 0, float('inf')}) == -2
    assert await amax(frozenset((4, 3, 9, float('-inf'), 7))) == 9
    assert await aminmax(-8, -6, -7) == (-8, -6)
    assert await aminmax([-10, 9, 10, -9]) == (-10, 10)
    assert await aminmax([], default=None) is None
    assert await aminmax_keyed((-8, -6, -7), key=int.__neg__) == (-6, -8)
async def test_arg_min_max():
    assert await aargmin((6, -1, 7, 2)) == 1
    assert await aargmin([], default=11) == 11
    assert await aargmax((-5, -4, 8, -3)) == 2
    assert await aargmax(()) == -1
async def test_all_unique():
    assert await aall_unique(arange(6))
    assert await aall_equal(arepeat(3, 5))
    assert await aall_equal((None, None), strict=True)
    assert await aall_unique([False, None, True, NotImplemented])
async def test_star_filter():
    async def ap(x, y): return y%x == 0
    def p(x, y): return x%y == 0
    t = ((5, 2), (7, 9), (8, 4), (1, 3), (9, 7), (15, 3), (5, 20), (2, 6), (2, 1))
    assert await vecs_eq(astarfilter(p, t), ((8, 4), (15, 3), (2, 1))) # ty: ignore[invalid-argument-type]
    assert await vecs_eq(astarfilterfalse(p, t), ((5, 2), (7, 9), (1, 3), (9, 7), (5, 20), (2, 6))) # ty: ignore[invalid-argument-type]
    assert await vecs_eq(astarfilter(ap, t, True), ((1, 3), (5, 20), (2, 6))) # ty: ignore[no-matching-overload]
    assert await vecs_eq(astarfilterfalse(ap, t, True), ((5, 2), (7, 9), (8, 4), (9, 7), (15, 3), (2, 1))) # ty: ignore[no-matching-overload]
async def test_asattolo():
    x = await asattolo(arange(34))
    assert len(x) == 34
    assert frozenset(x) == frozenset(range(34))
    assert await asattolo(()) == []
    assert await asattolo((1,)) == [1]
async def test_batch():
    with raises(ItemsExhausted): await aconsume(batch(arange(32), 3, strict=True))
    assert await vecs_eq(batch(arange(20), 5, strict=True), ([0, 1, 2, 3, 4], [5, 6, 7, 8, 9], [10, 11, 12, 13, 14], [15, 16, 17, 18, 19]))
    assert await vecs_eq(batch(arange(18), 6), ([0, 1, 2, 3, 4, 5], [6, 7, 8, 9, 10, 11], [12, 13, 14, 15, 16, 17]))
    assert await vecs_eq(batch(arange(14), 4), ([0, 1, 2, 3], [4, 5, 6, 7], [8, 9, 10, 11], [12, 13]))
    assert await vecs_eq(batch2(arange(18), 6), ([0, 1, 2, 3, 4, 5], [6, 7, 8, 9, 10, 11], [12, 13, 14, 15, 16, 17]))
    assert await vecs_eq(batch2(arange(14), 4), ([0, 1, 2, 3], [4, 5, 6, 7], [8, 9, 10, 11], [12, 13]))
async def test_asliced():
    assert await vecs_eq(asliced('abcdef', 3), ('abc', 'def'))
    assert await vecs_eq(asliced(b'abcd', 2, strict=True), (b'ab', b'cd'))
    assert await vecs_eq(asliced(b'abcdefghijkl', 5), (b'abcde', b'fghij', b'kl'))
    with raises(ValueError, match=r"asyncutils\.iters\.asliced: length of 'abcdefg' is not divisible by 3"): await aconsume(asliced('abcdefg', 3, strict=True))
async def test_split_at():
    assert await vecs_eq(asplitat(arange(11), lambda _: _%3 == 0), ([], [1, 2], [4, 5], [7, 8], [10]))
    assert await vecs_eq(asplitat(arange(1, 13), lambda _: _%6 == 0), ([1, 2, 3, 4, 5], [7, 8, 9, 10, 11], []))
    assert await vecs_eq(asplitat(arange(13), lambda _: _%4 == 0, keep_sep=True), ([], [0], [1, 2, 3], [4], [5, 6, 7], [8], [9, 10, 11], [12], []))
    assert await vecs_eq(asplitat(arange(14), lambda _: _%5 == 0, keep_sep=True), ([], [0], [1, 2, 3, 4], [5], [6, 7, 8, 9], [10], [11, 12, 13]))
    assert await vecs_eq(asplitat(arange(12), lambda _: _&1, maxsplit=4), ([0], [2], [4], [6], [8, 9, 10, 11]))
    assert await vecs_eq(asplitat(arange(15), lambda _: _&1, maxsplit=6, keep_sep=True), ([0], [1], [2], [3], [4], [5], [6], [7], [8], [9], [10], [11], [12, 13, 14]))
async def test_aspy():
    x, y = await aspy(arange(50))
    assert x == [0]
    assert await vecs_eq(y, arange(50))
    x, y = await aspy(arange(4, 40), 5)
    assert x == [4, 5, 6, 7, 8]
    assert await vecs_eq(y, arange(4, 40))
async def test_aiequals():
    assert not await aiequals([2, 4, 3], [2, 5, 3], [2, 8, 3], [2, 5, 3])
    assert await aiequals()
    assert await aiequals(range(5))
    assert not await aiequals((), (1,))
    assert await aiequals([32, 80, 109], (32, 80, 109), b' Pm')
async def test_bfs_dfs():
    simple = {'A': 'BC', 'B': 'D', 'C': 'D', 'D': ''}
    disconnected = {'A': 'B', 'B': 'A', 'C': 'D', 'D': 'C'}
    assert await vecs_eq(abfs('A', simple.__getitem__), 'ACBD') # cspell: disable-line
    assert await vecs_eq(abfs('A', simple.__getitem__, include_start=False), 'CBD')
    assert await vecs_eq(abfs('A', lambda _: ()), 'A')
    assert await aisempty(abfs('A', lambda _: (), include_start=False))
    assert await vecs_eq(abfs('B', disconnected.__getitem__, include_start=False), 'A')
    assert await vecs_eq(abfs('C', disconnected.__getitem__), 'CD')
    assert await vecs_eq(adfs('A', simple.__getitem__), 'ABCD')
    assert await vecs_eq(adfs('A', simple.__getitem__, include_start=False), 'BCD')
    assert await vecs_eq(adfs('A', lambda _: ()), 'A')
    assert await aisempty(adfs('A', lambda _: (), include_start=False))
    assert await vecs_eq(adfs('B', disconnected.__getitem__, include_start=False), 'A')
    assert await vecs_eq(adfs('C', disconnected.__getitem__), 'CD')
async def test_batch_process():
    async def f(b): return b[0], b[-1], len(b)
    assert await vecs_eq(batch_map(arange(13), 5, f), ((0, 4, 5), (5, 9, 5), (10, 12, 3)))
async def test_window():
    assert await vecs_eq(window(arange(6), 3), ((0, 1, 2), (1, 2, 3), (2, 3, 4), (3, 4, 5)))
    w = window(arange(11), 4, 2)
    assert await anext(w) == (0, 1, 2, 3)
    assert await w.asend((3, 2)) == (3, 4, 5)
    assert await anext(w) == (5, 6, 7)
    assert await w.asend((5, 1)) == (5, 6, 7, 8, 9)
    assert await anext(w) == (6, 7, 8, 9, 10)
    assert await aisempty(w)
async def test_filter():
    assert await vecs_eq(afilter(None, range(-1, 2)), (-1, 1))
    assert await vecs_eq(afilter(1 .__and__, arange(2, 18, 3)), (5, 11, 17))
    assert await vecs_eq(afilter(print, ()), ())
async def test_first():
    with raises(ValueError, match=r'asyncutils\.iters\.afirst: called on empty iterable without default value'): await afirst(empty_agen())
    with raises(ValueError, match=r'asyncutils\.iters\.afirst: called on empty iterable without default value'): await afirsttrue(())
    with raises(ValueError, match=r'asyncutils\.iters\.afirst: called on empty iterable without default value'): await afirstfalse([])
    with raises(ValueError, match=r'asyncutils\.iters\.afirsttrue_or_first: called on empty iterable without default value'): await afirsttrue_or_first(())
    with raises(ValueError, match=r'asyncutils\.iters\.afirsttrue_or_last: called on empty iterable without default value'): await afirsttrue_or_last(())
    with raises(ValueError, match=r'asyncutils\.iters\.afirstfalse_or_first: called on empty iterable without default value'): assert await afirstfalse_or_first(())
    with raises(ValueError, match=r'asyncutils\.iters\.afirstfalse_or_last: called on empty iterable without default value'): assert await afirstfalse_or_last(())
    assert await afirst(count(5)) == 5
    assert await afirsttrue((b'', 0, {}, '', 9, -1, -1, (), True)) == 9
    assert await afirstfalse((-3, 'x', False, object(), 0, 12, 0)) is False
    assert await afirsttrue_or_first((0, 1, 4, '')) == 1
    assert await afirsttrue_or_first((b'', False, '', 0)) == b''
    assert await afirsttrue_or_last((0, 1, 4, '')) == 1
    assert await afirsttrue_or_last((b'', False, '', 0)) == 0
    assert await afirstfalse_or_first((1, 0, '', 4)) == 0
    assert await afirstfalse_or_first((b'x', True, 'y', -3)) == b'x'
    assert await afirstfalse_or_last((1, 0, '', 4)) == 0
    assert await afirstfalse_or_last((b'x', True, 'y', -3)) == -3
async def test_diff_with():
    match await diff_with((3, 5, 2, 7, -11, 0), (3, 5, 2, 7)):
        case Shorter(i, j):
            assert i == 4
            assert await vecs_eq(j, (-11, 0))
        case _: fail('should be Shorter')
    match await diff_with((4, 9, 7, 0, -1), (4, 9, 7, 0, -1, -1, 2, -1)):
        case Longer(i, j):
            assert i == 5
            assert await vecs_eq(j, (-1, 2, -1))
        case _: fail('should be Longer')
    match await diff_with((3, 5, 7, 1, 10), arange(3, 12, 2)):
        case FirstMismatch(i, l, r):
            assert i == 3
            assert await vecs_eq(l, (1, 10))
            assert await vecs_eq(r, (9, 11))
        case _: fail('should be FirstMismatch')
async def test_map_if():
    assert await vecs_eq(amapif(1 .__add__, 3 .__and__, arange(14)), (2, 3, 4, 6, 7, 8, 10, 11, 12, 14))
    assert await vecs_eq(amapif(print, None, ()), ())
async def test_cloned():
    t = [3, b'x', '', True], {}, {5, 2}
    i = cloned(t)
    x = await anext(i)
    assert x == t[0]
    assert x is not t[0]
    x = await anext(i)
    assert x == t[1]
    assert x is not t[1]
    x = await anext(i)
    assert x == t[2]
    assert x is not t[2]
async def test_fuse():
    assert await vecs_eq(fuse(arange(-6, 3, 2)), (-6, -4, -2, 0, 2, None, None, None), strict=False)
    assert await vecs_eq(fuse(aappend(None, arange(4)), yield_after=-3), (0, 1, 2, 3, -3, -3), strict=False)
    assert await vecs_eq(fuse(aappend(b'e', arange(3, 20, 4)), end_at=b'e', keep_end=True, yield_after='d'), (3, 7, 11, 15, 19, b'e', 'd', 'd', 'd'), strict=False)
async def test_advance():
    it = arange(5, 50)
    await advance_by(it, 4)
    assert await vecs_eq(it, arange(9, 50))
async def test_partitions(): assert await aiequals(*map(partitions, ('abcd', ['a', 'b', 'c', 'd'], ('a', 'b', 'c', 'd'))), ((('a', 'b', 'c', 'd'),), (('a',), ('b', 'c', 'd')), (('a', 'b'), ('c', 'd')), (('a', 'b', 'c'), ('d',)), (('a',), ('b',), ('c', 'd')), (('a',), ('b', 'c'), ('d',)), (('a', 'b'), ('c',), ('d',)), (('a',), ('b',), ('c',), ('d',))))
async def test_accumulate():
    assert await vecs_eq(aaccumulate(arange(5)), (0, 1, 3, 6, 10))
    assert await vecs_eq(aaccumulate(arange(1, 9, 3), int.__mul__, initial=-1), (-1, -1, -4, -28))
async def test_compress():
    assert await vecs_eq(acompress(arange(10), ('', 1, False, True, 'False', {}, 'True', (), None, [])), (1, 3, 4, 6))
    assert await vecs_eq(acompress((3, 1, 6, 0), ('None', 0, -1, 'NotImplemented', NotImplemented)), (3, 6, 0))
async def test_product():
    assert await aproduct('ABCD', 'EFG') == [('A', 'E'), ('A', 'F'), ('A', 'G'), ('B', 'E'), ('B', 'F'), ('B', 'G'), ('C', 'E'), ('C', 'F'), ('C', 'G'), ('D', 'E'), ('D', 'F'), ('D', 'G')]
    assert await aproduct('AB', 'CD', 'E', repeat=2) == [('A', 'C', 'E', 'A', 'C', 'E'), ('A', 'C', 'E', 'A', 'D', 'E'), ('A', 'C', 'E', 'B', 'C', 'E'), ('A', 'C', 'E', 'B', 'D', 'E'), ('A', 'D', 'E', 'A', 'C', 'E'), ('A', 'D', 'E', 'A', 'D', 'E'), ('A', 'D', 'E', 'B', 'C', 'E'), ('A', 'D', 'E', 'B', 'D', 'E'), ('B', 'C', 'E', 'A', 'C', 'E'), ('B', 'C', 'E', 'A', 'D', 'E'), ('B', 'C', 'E', 'B', 'C', 'E'), ('B', 'C', 'E', 'B', 'D', 'E'), ('B', 'D', 'E', 'A', 'C', 'E'), ('B', 'D', 'E', 'A', 'D', 'E'), ('B', 'D', 'E', 'B', 'C', 'E'), ('B', 'D', 'E', 'B', 'D', 'E')]
    assert await aproduct(repeat=5) == [()]
    assert await vecs_eq(partial_product(arange(5), arange(2, 13, 2)), ((0, 2), (1, 2), (2, 2), (3, 2), (4, 2), (4, 4), (4, 6), (4, 8), (4, 10), (4, 12)))
    assert await vecs_eq(partial_product(arange(1, 7), arange(-2, 14), arange(3, 5)), ((1, -2, 3), (2, -2, 3), (3, -2, 3), (4, -2, 3), (5, -2, 3), (6, -2, 3), (6, -1, 3), (6, 0, 3), (6, 1, 3), (6, 2, 3), (6, 3, 3), (6, 4, 3), (6, 5, 3), (6, 6, 3), (6, 7, 3), (6, 8, 3), (6, 9, 3), (6, 10, 3), (6, 11, 3), (6, 12, 3), (6, 13, 3), (6, 13, 4)))
async def test_ancycles():
    assert await vecs_eq(ancycles(arange(5), 3), (0, 1, 2, 3, 4, 0, 1, 2, 3, 4, 0, 1, 2, 3, 4))
    assert await aisempty(ancycles(empty_agen(), 10))
async def test_take_while_until():
    d = [1, 3, 5, 20, 2, 4, 6, 8]
    assert await vecs_eq(atakewhile(10 .__gt__, d), (1, 3, 5))
    assert await vecs_eq(atakewhile_inclusive(10 .__gt__, d), (1, 3, 5, 20))
    assert await aisempty(atakewhile(10 .__gt__, ()))
    assert await aisempty(atakewhile_inclusive(10 .__gt__, ()))
    assert await at_most_one(atakewhile_inclusive(10 .__gt__, (20,))) == 20
    assert await vecs_eq(atakeuntil(10 .__le__, d), (1, 3, 5))
    assert await vecs_eq(atakeuntil_inclusive(10 .__le__, d), (1, 3, 5, 20))
    assert await aisempty(atakeuntil(10 .__le__, ()))
    assert await aisempty(atakeuntil_inclusive(10 .__le__, ()))
    assert await at_most_one(atakeuntil_inclusive(10 .__le__, (20,))) == 20
    t = atakewhile(None, [1, 1, 1, 0, 0, 0])
    assert await to_list(t) == [1, 1, 1]
    with raises(StopAsyncIteration): await anext(t)
async def test_drop_while_until():
    d = [1, 3, 5, 20, 2, 4, 6, 8]
    assert await vecs_eq(adropwhile(10 .__gt__, d), (20, 2, 4, 6, 8))
    assert await vecs_eq(adropwhile_exclusive(10 .__gt__, d), (2, 4, 6, 8))
    assert await aisempty(adropwhile(10 .__gt__, ()))
    assert await aisempty(adropwhile_exclusive(10 .__gt__, ()))
    assert await aisempty(adropwhile_exclusive(10 .__gt__, (20,)))
    assert await vecs_eq(adropuntil(10 .__le__, d), (20, 2, 4, 6, 8))
    assert await vecs_eq(adropuntil_exclusive(10 .__le__, d), (2, 4, 6, 8))
    assert await aisempty(adropuntil(10 .__le__, ()))
    assert await aisempty(adropuntil_exclusive(10 .__le__, ()))
    assert await aisempty(adropuntil_exclusive(10 .__le__, (20,)))
    t = adropwhile(None, [1, 1, 1, 0, 0, 0])
    assert await to_list(t) == [0, 0, 0]
    with raises(StopAsyncIteration): await anext(t)
async def test_groupby():
    assert await vecs_eq(((k, await to_list(g)) async for k, g in agroupby('AABA')), (('A', ['A', 'A']), ('B', ['B']), ('A', ['A']))) # cspell: disable-line
    assert await vecs_eq(((k, await to_list(g)) async for k, g in agroupby(('cat', 'dog', 'bird', 'fish', 'ant'), len)), ((3, ['cat', 'dog']), (4, ['bird', 'fish']), (3, ['ant'])))
    assert await aisempty(agroupby(()))
    assert await at_most_one(((k, await at_most_one(g)) async for k, g in agroupby([42]))) == (42, 42)
async def test_at_most_one():
    assert await at_most_one(()) is None
    assert await at_most_one((1,)) == 1
    assert await at_most_one((), default=1) == 1
    with raises(MoreThanOne) as e: await at_most_one(arange(5))
    assert await vecs_eq(e.value.it, arange(5))
async def test_counts(): assert await vecs_eq(counts((5, 10, 14, 30, -2, 3, 3, 3, -2, 1), key=5 .__rmod__), ((0, 0, 5), (1, 0, 10), (0, 4, 14), (2, 0, 30), (0, 3, -2), (1, 3, 3), (2, 3, 3), (3, 3, 3), (4, 3, -2), (0, 1, 1)))
async def test_countdown():
    assert await vecs_eq(countdown(6, 3, include_zero=True), (6, 3, 0))
    assert await vecs_eq(countdown(7, 2), (7, 5, 3, 1))
    assert await vecs_eq(countdown(8, 5, include_zero=True), (8, 3))
    assert await vecs_eq(countdown(9, include_zero=False), (9, 8, 7, 6, 5, 4, 3, 2, 1))
    assert await vecs_eq(countdown(5, include_zero=True), (5, 4, 3, 2, 1, 0))
async def test_triple_wise():
    assert await vecs_eq(atriplewise(arange(10)), ((0, 1, 2), (1, 2, 3), (2, 3, 4), (3, 4, 5), (4, 5, 6), (5, 6, 7), (6, 7, 8), (7, 8, 9)))
    assert await aisempty(atriplewise(()))
    assert await aisempty(atriplewise((1,)))
    assert await aisempty(atriplewise((1, 2)))
async def test_pairwise():
    assert await vecs_eq(apairwise(arange(4)), ((0, 1), (1, 2), (2, 3)))
    assert await aisempty(apairwise(()))
    assert await aisempty(apairwise((1,)))
async def test_combinations():
    assert await vecs_eq(acombinations('ABCDE', 3), (('A', 'B', 'C'), ('A', 'B', 'D'), ('A', 'B', 'E'), ('A', 'C', 'D'), ('A', 'C', 'E'), ('A', 'D', 'E'), ('B', 'C', 'D'), ('B', 'C', 'E'), ('B', 'D', 'E'), ('C', 'D', 'E')))
    assert await at_most_one(acombinations('ABC', 3)) == ('A', 'B', 'C')
    assert await aisempty(acombinations('ABC', 4))
    assert await at_most_one(acombinations('', 0)) == ()
    assert await aisempty(acombinations('', 1))
async def test_permutations():
    assert await vecs_eq(apermutations('ABC'), (('A', 'B', 'C'), ('A', 'C', 'B'), ('B', 'A', 'C'), ('B', 'C', 'A'), ('C', 'A', 'B'), ('C', 'B', 'A')))
    assert await vecs_eq(apermutations('ABC', 2), (('A', 'B'), ('A', 'C'), ('B', 'A'), ('B', 'C'), ('C', 'A'), ('C', 'B')))
    assert await at_most_one(apermutations('')) == ()
    assert await aisempty(apermutations('', 1))
async def test_combinations_with_replacements():
    assert await vecs_eq(acombinations_with_replacement('ABC', 2), (('A', 'A'), ('A', 'B'), ('A', 'C'), ('B', 'B'), ('B', 'C'), ('C', 'C')))
    assert await vecs_eq(acombinations_with_replacement('ABC', 3), (('A', 'A', 'A'), ('A', 'A', 'B'), ('A', 'A', 'C'), ('A', 'B', 'B'), ('A', 'B', 'C'), ('A', 'C', 'C'), ('B', 'B', 'B'), ('B', 'B', 'C'), ('B', 'C', 'C'), ('C', 'C', 'C')))
    assert await vecs_eq(acombinations_with_replacement('ABC', 4), (('A', 'A', 'A', 'A'), ('A', 'A', 'A', 'B'), ('A', 'A', 'A', 'C'), ('A', 'A', 'B', 'B'), ('A', 'A', 'B', 'C'), ('A', 'A', 'C', 'C'), ('A', 'B', 'B', 'B'), ('A', 'B', 'B', 'C'), ('A', 'B', 'C', 'C'), ('A', 'C', 'C', 'C'), ('B', 'B', 'B', 'B'), ('B', 'B', 'B', 'C'), ('B', 'B', 'C', 'C'), ('B', 'C', 'C', 'C'), ('C', 'C', 'C', 'C')))
    assert await at_most_one(acombinations_with_replacement('', 0)) == ()
    assert await aisempty(acombinations_with_replacement('', 1))
async def test_quantify():
    assert await aquantify(arange(-2, 5)) == 6
    assert await aquantify(arange(17), 3 .__and__) == 12
async def test_unique():
    t = (-1, -1, 5, 3, 8, 8, 5, 2, 2, 2, 3, 13, 8)
    assert await vecs_eq(aunique_everseen(t), (-1, 5, 3, 8, 2, 13))
    assert await vecs_eq(aunique_justseen(t), (-1, 5, 3, 8, 5, 2, 3, 13, 8))
    assert await vecs_eq(aunique(t), (-1, 2, 3, 5, 8, 13))
async def test_powerset():
    assert await at_most_one(apowerset(())) == ()
    assert await vecs_eq(apowerset((5, 1, 1, 3, 5)), ((), (5,), (1,), (1,), (3,), (5,), (5, 1), (5, 1), (5, 3), (5, 5), (1, 1), (1, 3), (1, 5), (1, 3), (1, 5), (3, 5), (5, 1, 1), (5, 1, 3), (5, 1, 5), (5, 1, 3), (5, 1, 5), (5, 3, 5), (1, 1, 3), (1, 1, 5), (1, 3, 5), (1, 3, 5), (5, 1, 1, 3), (5, 1, 1, 5), (5, 1, 3, 5), (5, 1, 3, 5), (1, 1, 3, 5), (5, 1, 1, 3, 5)))
    assert await vecs_eq(apowerset(arange(1, 4)), ((), (1,), (2,), (3,), (1, 2), (1, 3), (2, 3), (1, 2, 3)))
    assert await at_most_one(apowerset_of_sets(())) == set()
    assert await at_most_one(apowerset_of_sets((), frozen=True)) == frozenset()
    assert await vecs_eq(apowerset_of_sets((5, 1, 1, 3, 5)), (set(), {5}, {1}, {3}, {5, 1}, {5, 3}, {1, 3}, {5, 1, 3}))
    assert await vecs_eq(apowerset_of_sets(arange(1, 4), frozen=True), (frozenset(), frozenset((1,)), frozenset((2,)), frozenset((3,)), frozenset((1, 2)), frozenset((1, 3)), frozenset((2, 3)), frozenset((1, 2, 3))))
async def test_running():
    assert await aisempty(arunning_mean_windowed((), 3))
    assert await aisempty(arunning_mean(()))
    assert await aisempty(arunning_median(()))
    assert await vecs_eq((24, 30, 36, 42, 54, 66, 78, 90, 102, 114), arunning_mean_windowed(arange(24, 143, 12), 4))
    assert await vecs_eq(arange(11), arunning_mean(arange(0, 21, 2)))
    assert await vecs_eq((0, 3, 2, 3, 2, 3), arunning_median((0, 6, 2, 4, 1, 5)))
    assert await vecs_eq((0, 3, 2, 3, 2, 3, 3, 3, 3), arunning_median((0, 6, 2, 4, 1, 5, 0, 7, 2), maxlen=6))
async def test_random_derangement():
    l = await arandom_derangement(arange(15))
    assert len(l) == 15
    async for i in arange(15): assert l[i] != i
async def test_substrings():
    assert await vecs_eq(amap(''.join, asubstrings('abcd')), ('a', 'b', 'c', 'd', 'ab', 'bc', 'cd', 'abc', 'bcd', 'abcd'))
    assert await aisempty(asubstrings(''))
async def test_aintersend():
    assert await vecs_eq(aintersend(acat(), acat()), arepeat((None, None), 100), strict=False)
    assert await vecs_eq(aintersend(acat(1), acat(2)), ancycles(((1, 2), (2, 1)), 100), strict=False)
async def test_powers():
    assert await vecs_eq(apowers_of_two(init=5, init_shift=2, shift=3), (20, 160, 1280, 10240), strict=False)
    assert await vecs_eq(apowers_of_two(), (1, 2, 4, 8, 16, 32), strict=False)
    assert await vecs_eq(apowers(5, 3), (3, 15, 75, 375, 1875, 9375), strict=False)
async def test_reverse():
    assert await vecs_eq(areversed((4, 3, 8, 12, 7)), (7, 12, 8, 3, 4))
    assert await vecs_eq(areversed(arange(6)), (5, 4, 3, 2, 1, 0))
async def test_run_length():
    assert await vecs_eq(arunlength_encode((3, 2, 2, 6, 5, 5, 5, 6, 1, 3, 3, 3, 3, 9)), ((3, 1), (2, 2), (6, 1), (5, 3), (6, 1), (1, 1), (3, 4), (9, 1)))
    assert ''.join(await to_list(arunlength_decode((('a', 2), ('b', 7), ('c', 1), ('a', 3), ('b', 6), ('d', 4), ('b', 5))))) == 'aabbbbbbbcaaabbbbbbddddbbbbb' # cspell: disable-line
    l = [randint(2, 18) for i in range(1024)]
    assert await to_list(arunlength_decode(arunlength_encode(l))) == l
async def test_flatten():
    assert await vecs_eq(aflatten(arange(i, 4+i*3) async for i in arange(1, 5)), (1, 2, 3, 4, 5, 6, 2, 3, 4, 5, 6, 7, 8, 9, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15))
    assert await aisempty(aflatten(empty_agen()))
async def test_hamming_dist():
    with raises(ValueError, match=r'asyncutils\.iters\.azip: iterable 2 longer than shortest iterable'): await hamming_dist(b'a', b'ab')
    assert await hamming_dist([], ()) == 0
    assert await hamming_dist(range(97, 102), b'cbcee') == 2 # cspell: disable-line
    assert await hamming_dist('at', 'at') == 0
async def test_prepend_append():
    assert await vecs_eq(aprepend(2, arange(5)), (2, 0, 1, 2, 3, 4))
    assert await vecs_eq(aappend(2, arange(5)), (0, 1, 2, 3, 4, 2))
    assert await vecs_eq(awrap(arange(5), 1, 3), (1, 0, 1, 2, 3, 4, 3))
async def test_convolution():
    assert await basic_collect(aconvolve(count(2), (3, 7)), 100) == await basic_collect(aprepend(6, count(23, 10)), 100)
    assert await vecs_eq(aconvolve((5, 3, 2), (2, 4, 7, 5)), (10, 26, 51, 54, 29, 10))
async def test_sum_prod():
    assert await asum(arange(6)) == 15
    assert await aprod(arange(1, 6)) == 120
    assert await asumprod((5, 2, 4), (2, 4, 5)) == 38
    assert await asum_of_squares(arange(40)) == 20540
    with raises(ValueError, match=r'asyncutils\.iters\.azip: iterable 1 longer than shortest iterable'): await asumprod((3, 7, 1), (2,))
    assert await aprod(empty_agen()) == 1
    assert await asumprod((), ()) == 0
    assert await asum(empty_agen()) == 0
async def test_mat_mul():
    assert await vecs_eq(mat_vec_mul(((1, 1), (1, 0)), (5, 3)), (8, 5))
    v = [randint(1, 10000)]
    v.append(randint(1, v[0])) # ruff: ignore[repeated-append]
    v.append(randint(1, v[1]))
    assert await vecs_eq(mat_vec_mul(((1, 0, 0), (0, 1, 0), (0, 0, 1)), v), v)
    assert await tensors_eq(amatmul(((1, 2, 0), (0, 1, 3), (0, 0, -1)), ((1, -2, -6), (0, 1, 3), (0, 0, -1))), ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    x = Fraction(random())
    assert await tensors_eq(amatmul(((x+1, x*x+x+1), (Fraction(1), x)), ((-x, x*x+x+1), (Fraction(1), -x-1))), ((Fraction(1), Fraction()), (Fraction(), Fraction(1))))
async def test_intersperse():
    assert await vecs_eq(aintersperse(3, arange(14), 2, 4), (3, 3, 0, 1, 2, 3, 3, 3, 4, 5, 6, 7, 3, 3, 8, 9, 10, 11, 3, 3, 12, 13))
    assert await vecs_eq(aintersperse(-1, range(5), 3), (-1, -1, -1, 0, -1, -1, -1, 1, -1, -1, -1, 2, -1, -1, -1, 3, -1, -1, -1, 4))
    assert await vecs_eq(aintersperse(None, range(8), n=2), (None, 0, 1, None, 2, 3, None, 4, 5, None, 6, 7))
async def test_aislice():
    assert await vecs_eq(aislice(arange(2, 8), 2), (2, 3))
    assert await vecs_eq(aislice(count(5, 4), 3, 24, 4), arange(17, 98, 16))
    assert await vecs_eq(aislice(arange(22), 9, None, 3), (9, 12, 15, 18, 21))
async def test_iter_idx():
    assert await vecs_eq(aiter_idx((3, 1, 1, 4, -2, 1, 9, 9, 0, 1, 7, -3, 1), 1, 2, 11), (2, 5, 9))
    assert await aisempty(aiter_idx(empty_agen(), 5))
    assert await aisempty(aiter_idx(arange(50), object()))
async def test_wrapf():
    x = 0
    def f():
        nonlocal x
        x += 1
    assert await vecs_eq(wrapf(arange(3), f), arange(3))
    assert x == 1
    assert await vecs_eq(wrapf(arange(3), None, f), arange(3))
    assert x == 2
    assert await vecs_eq(wrapf(arange(5), f, f), arange(5))
    assert x == 4
