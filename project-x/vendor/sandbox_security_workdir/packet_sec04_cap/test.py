
try:
    import ctypes
    print("OK: ctypes available, cap-drop independent")
except ImportError:
    print("OK: ctypes not available")
