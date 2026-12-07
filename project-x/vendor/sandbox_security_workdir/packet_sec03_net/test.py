
import socket
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(2)
    s.connect(("8.8.8.8", 53))
    print("FAIL: external network reachable")
    s.close()
except Exception as e:
    print(f"OK: network blocked ({type(e).__name__})")
