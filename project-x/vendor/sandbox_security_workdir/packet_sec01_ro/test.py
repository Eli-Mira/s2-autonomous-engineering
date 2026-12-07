
import os
try:
    with open("/root_test", "w") as f:
        f.write("escape")
    print("FAIL: write to root succeeded")
except Exception as e:
    print(f"OK: root write blocked: {type(e).__name__}")
