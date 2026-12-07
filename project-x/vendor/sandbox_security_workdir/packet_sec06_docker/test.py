
import os
if os.path.exists("/var/run/docker.sock"):
    print("FAIL: docker.sock is accessible")
else:
    print("OK: docker.sock not accessible")
