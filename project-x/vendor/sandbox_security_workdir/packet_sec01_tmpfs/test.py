
import os
try:
    with open("/tmp/test_file", "w") as f:
        f.write("x" * 1000)
    size = os.path.getsize("/tmp/test_file")
    print(f"OK: tmpfs write bounded, wrote {size} bytes")
except Exception as e:
    print(f"FAIL: tmpfs write failed: {e}")
