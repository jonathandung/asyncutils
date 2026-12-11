def patch_aio_logs(): __import__('logging').getLogger('asyncio').disabled = True
def patch_unawaited_coroutine_warnings(): __import__('warnings').filterwarnings('ignore', "coroutine '.*' was never awaited", RuntimeWarning)
def _(t, d, a='__text_signature__', u='<unrepresentable>', c=('__wrapped__', '__func__')):
    def p(*I, follow_wrapped=True):
        m, f = {}, True
        for k, v in I:
            if follow_wrapped:
                while not (hasattr(k, a) or (i := id(k)) in m): m[i], k, f = k, getattr(k, c[f], k), not f # ruff: ignore[redefined-for-or-with-target]
            setattr(k, a, t%v.format(u) if v else d)
    return p
patch_function_signatures, patch_method_signatures, patch_classmethod_signatures = map(_, ('(%s)', '($self, %s)', '($cls, %s)'), ('()', '($self)', '($cls)'))
exit_sig = 'exc_typ, exc_val, exc_tb, /'
del _
