# DeployFlow

DeployFlow is a small FastAPI application that will become an end-to-end CI/CD
and Kubernetes deployment platform.

## Local development

Install the dependencies:

```powershell
python -m pip install -r requirements-dev.txt
```

Run the application:

```powershell
uvicorn app.main:app --reload
```

The application version defaults to `0.1.0` and can be overridden with the
`DEPLOYFLOW_VERSION` environment variable.

## Docker

Build the baseline image:

```powershell
docker build -f Dockerfile.naive -t deployflow:naive .
```

Run it on port 8000:

```powershell
docker run --rm -p 8000:8000 deployflow:naive
```

Build the optimized image:

```powershell
docker build -t deployflow:optimized .
```

Run it on port 8000:

```powershell
docker run --rm -p 8000:8000 deployflow:optimized
```

Test either running container:

```powershell
Invoke-RestMethod http://localhost:8000/
Invoke-RestMethod http://localhost:8000/health
Invoke-RestMethod http://localhost:8000/version
```

Measured image comparison:

```text
Baseline size: pending Docker build
Optimized size: pending Docker build
Reduction: pending Docker build
```

The optimized image uses `python:3.13-slim`, installs only runtime dependencies,
copies only the application, and omits build caches and local project files.
It also runs as the unprivileged `appuser`, reducing the impact of a process
escape or application vulnerability compared with running as root.

## Continuous integration

The GitHub Actions CI workflow runs for pushes to `main` and pull requests
targeting `main`. It installs the development dependencies, checks Ruff
linting, checks Ruff formatting, and runs the unit tests. A green workflow means
all checks passed; a red workflow means at least one check needs attention.

After those checks pass, the workflow builds the production image from
`Dockerfile`, scans it with Trivy, and publishes it only after the scan passes.
Pull requests build and scan the image without publishing it. A push to `main`
publishes the scanned image to GHCR as
`ghcr.io/akshaydwivedi07/deployflow:<FULL_COMMIT_SHA>`, tagged only with the
full commit SHA. HIGH and CRITICAL vulnerabilities are included in the report;
CRITICAL vulnerabilities with an available fix block publication, while
unfixed vulnerabilities are ignored.
The workflow uses the repository's `GITHUB_TOKEN` and limits package write
permission to the container job.

### Trivy package metadata note

The production image was rebuilt with `--no-cache --pull`. Its merged
filesystem contains only `msgpack 1.2.2`, `setuptools 84.0.0`, and OpenSSL
`3.5.7-1~deb13u2`; the base image contains neither the old msgpack nor
setuptools package. Direct package inspection and filesystem searches confirm
that no old dist-info directories remain. However, local Trivy 0.69 and 0.74
both report the old msgpack `1.1.2` and setuptools `70.3.0` versions, with no
package path and the same pip-install layer digest. This indicates stale
layer/SBOM package detection rather than stale files in the final image. The
CI Trivy gate remains enabled and is not bypassed or weakened.

The pipeline order is: quality checks, local Docker build, Trivy scan, GHCR
authentication, and GHCR push. To reproduce the scan locally, install Trivy,
set a commit SHA tag, build the image, and scan it:

```powershell
$CommitSha = git rev-parse HEAD
$Image = "ghcr.io/akshaydwivedi07/deployflow:$CommitSha"
docker build -t $Image .
trivy image --format table --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 $Image
```

## Checks

```powershell
python -m pytest
ruff check .
ruff format --check .
```