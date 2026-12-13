from math import ceil, floor, trunc
from pytest import fixture, raises
from asyncutils import VersionNormalizerMissing, VersionValueError, __version__
from asyncutils.version import *
@fixture(scope='module')
def ver(): from asyncutils.config import _randinst as _; return VersionInfo(*map(_.randrange, (10, 20)), _.randint(256, 300))
def test_hash(ver):
    assert (h := hash(ver)) != -1
    assert VersionInfo.from_hash(h) == ver
    with raises(VersionValueError): VersionInfo.from_hash(-1)
    assert hash(VersionInfo(42, 0xdead, 0xbeef)) == -0x4945ce289172b3b6
def test_ver(ver, tmp_path):
    ver.assert_valid()
    assert type(ver) is VersionInfo
    assert floor(ver) == trunc(ver) == ver.major == ver[0] == ceil(ver)-1
    with raises(AttributeError, match=r"asyncutils\.version\.VersionInfo: immutable attribute: 'parts'"): ver.parts = 0, 0, 0
    with raises(OverflowError, match=r'cannot pack version \d+\.\d+\.\d+ into an integer'): int(ver)
    assert ((ver := VersionInfo(float(round(ver, 2))))+3).patch == len(ver) == 3
    tmp_path /= 'shelved.bin'
    ver.shelve(tmp_path, True)
    assert VersionInfo.unshelve(tmp_path, True) == ver
    import pickle
    assert eval(repr(ver)) == VersionInfo(ver) == round(ver, 3) == pickle.loads(pickle.dumps(ver)) == VersionInfo(ver.change_sep('-').split('-', 2)) == VersionInfo(ver.to_complex()) == ver.replace_parts() == ver
def test_fmt(ver):
    assert (_ := str(ver)) == f'{ver:0}.{ver:1}.{ver:2}' == f'{ver:maj}.{ver:min}.{ver:patch}' == ver.representation.removeprefix('asyncutils v')
    assert ver == VersionInfo(_)
    ver = ver.next_major
    assert ver[0] == (ver := ver.next_minor)[0]
    assert (ver[0], ver[1]) == (ver := ver.next_patch)[:2]
    assert hex(int(_ := f'{ver:x}', 0)) == _ == f'{ver:hex}'
    assert oct(int(_ := f'{ver:o}', 0)) == _ == f'{ver:oct}'
    assert bin(int(_ := f'{ver:b}', 0)) == _ == f'{ver:bin}'
    assert repr(int(_ := f'{ver:d}')) == _ == f'{ver:dec}'
    assert eval(f'{ver:t}') == ver.parts
def test_cls():
    assert issubclass(VersionInfo, str)
    with raises(TypeError): type('', (VersionInfo,), {}) # ty: ignore[subclass-of-final-class]
    assert __version__ is VersionInfo.get_current_version()
    assert isinstance(__version__, str)
def test_normalize():
    assert normalize_allow_unimplemented(object()) is None
    class cls:
        __slots__ = 'x',
        def __init__(self, *x): self.x = x or None
    register_normalizer(cls, lambda c: c.x)
    assert normalize(cls(3, 5, 2)) == (3, 5, 2)
    with raises(VersionNormalizerMissing): normalize(cls())
