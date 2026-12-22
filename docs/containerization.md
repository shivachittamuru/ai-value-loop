---
title: Run AI Value Loop in Docker
description: Build and run the local React and FastAPI demo as a single container.
ms.topic: how-to
---

## Hosting architecture

The image uses a multi-stage build. Node.js builds the React interface from the
committed npm lockfile. A Python 3.12 runtime serves that static build and the
FastAPI routes from one Uvicorn process on port 8000. The Python environment is
installed from `uv.lock` without development dependencies. The container runs as
UID 10001.

The image includes synthetic evidence, the Microsoft capability catalog and
locally served architecture icons. It has no database, credentials, or live
Microsoft service connections. The catalog remains optional at runtime.

## Prerequisites

* Docker Desktop or another Docker Engine with a running daemon
* Network access while building, to pull the base images and install locked
  dependencies
* Windows PowerShell for the commands below

No local Python or Node.js installation is needed to run the image.

## Build and start

Run these commands from the repository root:

```powershell
docker build -t ai-value-loop:local .
docker run --rm --name ai-value-loop -p 8080:8000 ai-value-loop:local
```

Open <http://localhost:8080>. The API and frontend share the same origin. The
container listens on port 8000; the host mapping publishes it on port 8080.

## Validate health and API

In a second PowerShell window:

```powershell
Invoke-RestMethod http://localhost:8080/health/live
Invoke-RestMethod http://localhost:8080/health/ready
Invoke-RestMethod http://localhost:8080/api/bootstrap
Invoke-RestMethod http://localhost:8080/api/microsoft-capabilities
```

`/health/live` confirms the HTTP process responds. `/health/ready` checks the
compiled frontend assets and loads the synthetic portfolio so malformed or
missing evidence is detected. The optional Microsoft capability catalog is not
a readiness dependency.

## Stop and rebuild

Press `Ctrl+C` in the terminal running the container. `--rm` removes that
container when it exits. To stop it from another window:

```powershell
docker stop ai-value-loop
```

Rebuild after source changes, then run the new image:

```powershell
docker build -t ai-value-loop:local .
docker run --rm --name ai-value-loop -p 8080:8000 ai-value-loop:local
```

To force every build stage to run again, add `--no-cache` to `docker build`.

## Troubleshooting

* **Docker daemon unavailable:** Start Docker Desktop and wait for its engine
  to become ready, then retry the build.
* **Port 8080 is occupied:** Change the left side of the port mapping, for
  example `-p 8081:8000`, and open <http://localhost:8081>.
* **Health check is unhealthy:** Inspect `docker ps` and
  `docker logs ai-value-loop`. Readiness requires the frontend build and valid
  synthetic data; missing or invalid data returns a generic 503 response.
* **Old frontend is shown:** Rebuild the image after frontend changes. Use
  `docker build --no-cache -t ai-value-loop:local .` if the build cache is stale.
* **Unknown API route returns 404:** Only the documented `/api` endpoints are
  implemented. Unknown API paths do not fall through to the React app.

## Offline event-demo fallback

Prepare the image before the event while network access is available:

```powershell
docker build -t ai-value-loop:local .
docker save -o ai-value-loop-local.tar ai-value-loop:local
```

Transfer the archive using the event team's approved method. On an offline demo
machine with Docker installed, load and run it:

```powershell
docker load -i ai-value-loop-local.tar
docker run --rm --name ai-value-loop -p 8080:8000 ai-value-loop:local
```

The saved image contains the fictional portfolio, UI and API, so the demo does
not require external services once loaded. This is a local presentation
fallback, not a deployment or production security configuration. Rehearse on
the target device and verify both health endpoints before the event.
