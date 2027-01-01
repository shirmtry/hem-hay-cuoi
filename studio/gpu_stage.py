"""Optional hidden OpenGL surface; CPU rendering remains available."""
import atexit
import skia as sk

_context = None
_window = None
_failed = False


def cleanup():
    global _context,_window
    if _context is not None:
        _context.flushAndSubmit()
        _context.abandonContext()
        _context = None
    if _window is not None:
        import glfw
        glfw.destroy_window(_window)
        glfw.terminate()
        _window = None


def surface(width,height):
    global _context,_window,_failed
    if _failed:return None
    try:
        import glfw
        if _context is None:
            if not glfw.init():raise RuntimeError('GLFW initialization')
            glfw.window_hint(glfw.VISIBLE,glfw.FALSE)
            glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR,3)
            glfw.window_hint(glfw.CONTEXT_VERSION_MINOR,3)
            _window=glfw.create_window(64,64,'HHC render',None,None)
            if not _window:raise RuntimeError('OpenGL context')
            glfw.make_context_current(_window)
            _context=sk.GrDirectContext.MakeGL()
            if _context is None:raise RuntimeError('Skia GPU context')
            _context.setResourceCacheLimit(128*1024*1024)
            atexit.register(cleanup)
        glfw.make_context_current(_window)
        result=sk.Surface.MakeRenderTarget(_context,sk.Budgeted.kNo,sk.ImageInfo.MakeN32Premul(width,height),0)
        if result is None:raise RuntimeError('GPU surface allocation')
        return result
    except Exception as exc:
        print('CPU rendering fallback:',repr(exc),flush=True)
        cleanup()
        _failed=True
        return None
