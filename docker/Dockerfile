# Physics Playground - single build target.
#
# Every dependency of this project lives in this image. The host machine needs
# nothing but Docker itself.

FROM python:3.12-slim

# PYTHONDONTWRITEBYTECODE matters here: /app/src is bind-mounted from the host,
# and we never want the container writing root-owned __pycache__ dirs into the
# developer's working tree.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONPATH=/app/src

WORKDIR /app

# Dependencies first so that editing source never invalidates this layer.
# The build context is the repository root, so this path is docker/-relative to
# the repo, not to this file.
COPY docker/requirements.txt /app/requirements.txt
RUN pip install --requirement /app/requirements.txt

# Baked-in copy of the source. In development this is shadowed by the bind
# mount declared in docker/compose.yaml; the copy keeps the image runnable on
# its own (e.g. `docker run physics-playground:dev`).
COPY src/ /app/src/
COPY tests/ /app/tests/

EXPOSE 8000

# --reload watches the bind-mounted source, so editing src/ on the host
# restarts the server without a rebuild.
CMD ["uvicorn", "playground.app:app", \
     "--host", "0.0.0.0", "--port", "8000", \
     "--reload", "--reload-dir", "/app/src"]
