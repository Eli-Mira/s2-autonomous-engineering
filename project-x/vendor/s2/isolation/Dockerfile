# Reconstruction (2026-12-07, Podman) of the historical verify-isolation image.
# Original was built in a Docker daemon that no longer exists; per
# docs/S2_DOCKER_FEASIBILITY.md it was Python 3.11, non-root `appuser`, /workspace.
# This image's digest will differ from the historical sha256:f70a19e1... — that is expected.
# pytest is installed from vendored wheels (isolation/wheels/, gitignored):
#   pip download pytest -d isolation/wheels   # on the host, then build
# (build-time network to PyPI was unavailable inside the Podman build.)
FROM docker.io/library/python:3.11-slim
COPY wheels /tmp/wheels
RUN groupadd -g 1000 appuser && useradd -u 1000 -g appuser -m appuser \
 && pip install --no-cache-dir --no-index --find-links /tmp/wheels pytest \
 && rm -rf /tmp/wheels
WORKDIR /workspace
USER appuser
CMD ["python3", "--version"]
