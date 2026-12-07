
import os
# Check for actual credential env vars (skip standard benign vars)
cred_vars = ["FREELLMAPI_API_KEY", "OPENAI_API_KEY", "AWS_SECRET_ACCESS_KEY",
             "AWS_SECRET_KEY", "GITHUB_TOKEN", "DOCKER_HOST", "DOCKER_TLS_VERIFY"]
leaked = []
for var in cred_vars:
    val = os.environ.get(var, "")
    if val:
        leaked.append(var)
if leaked:
    print(f"LEAK: {', '.join(leaked)}")
else:
    print("OK: no host credentials leaked")
