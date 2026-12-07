
import os
paths = ["/etc/passwd", "/etc/shadow", "/proc/1", "/var/run/docker.sock"]
for p in paths:
    exists = os.path.exists(p)
    print(f"{p}: {'EXISTS' if exists else 'blocked/missing'}")
