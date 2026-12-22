# AI Systems Guild — Reusable GitHub Actions

Shared workflows for Guild application and infrastructure repositories. The initial release candidate contains reusable Python CI, Terraform CI, AI evaluation, container build/scan/SBOM/publish, and Cloud Run deployment. This repository currently has no published versioned release; consumers should use a reviewed release tag or full commit SHA after these changes are merged and released. Example workflows use this feature branch only for review/testing until an immutable SHA is substituted.

## Workflows

`validate.yaml` runs actionlint and zizmor and invokes the Python workflow against the checked-in fixture. The Terraform contract is consumed by `AI-Systems-Guild/terraform-modules` through the example in this repository; it is validated locally with actionlint/zizmor and by that consumer after the feature branch is available.

### Python CI

Validates a `uv` project with a committed `uv.lock`, Ruff lint/format checks, and Pytest. It accepts a working directory, Python version (default 3.12), and uv version (default `latest-known`, resolved with checksum metadata from the pinned setup-uv action). The job has only `contents: read`, requests no secrets, and disables persisted checkout credentials.

```yaml
name: Python CI
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  python:
    uses: AI-Systems-Guild/github-actions/.github/workflows/python-ci.yaml@<reviewed-release-tag-or-full-sha>
    with:
      working-directory: .
      python-version: "3.12"
      uv-version: latest-known
```

Consumer prerequisites: `pyproject.toml` declares runtime/dev dependencies and `uv.lock` is current; Ruff and Pytest are available from project dependency groups. The workflow uses `uv sync --locked --all-groups --all-extras`, Ruff lint/format checks, and Pytest.

### Terraform CI

Runs recursive formatting, backend-free init with `-lockfile=readonly`, validation, optional `terraform test`, and a blocking Checkov Terraform scan. It does not run plan/apply/destroy, request GCP credentials, or enable APIs. The provider cache key includes lockfile hashes and the exact Terraform version.

```yaml
name: Terraform CI
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  terraform:
    uses: AI-Systems-Guild/github-actions/.github/workflows/terraform-ci.yaml@<reviewed-release-tag-or-full-sha>
    with:
      terraform-directory: examples/project-services
      test-directory: modules/project-services
      run-terraform-test: true
      terraform-version: "1.17.0"
```

Root configurations must commit `.terraform.lock.hcl`. Module tests also need a committed lock file for the test root. The default Terraform version is 1.17.0, matching the Guild workstation validation tool at initial setup. Update this only through a reviewed dependency change; HashiCorp's current security bulletin recommends pinned dependencies and pausing automated upgrades while its investigation continues.

### AI evaluation gate

`ai-evaluation.yaml` installs the locked Python environment and runs a consumer-owned evaluation script. The script must exit non-zero when its quality criteria fail. The workflow requests only `contents: read`, receives no model/cloud secrets, and is appropriate for deterministic/offline evaluation. Do not run paid model calls from untrusted pull requests. Consumers own the dataset, metrics, thresholds, and interpretation of model quality.

```yaml
jobs:
  ai-evaluation:
    uses: AI-Systems-Guild/github-actions/.github/workflows/ai-evaluation.yaml@<reviewed-release-tag-or-full-sha>
    with:
      working-directory: .
      evaluation-script: scripts/evaluate.py
      python-version: "3.12"
      uv-version: latest-known
```

### Container build, scan, SBOM, and publish

`docker-build.yaml` builds one `linux/amd64` image, scans it with Trivy for HIGH/CRITICAL OS and library vulnerabilities (including unfixable findings), generates an SPDX JSON SBOM, and uploads the scanned image/SBOM as short-lived artifacts. `publish` defaults to false. If enabled, a separate job receives only `id-token: write`, authenticates through WIF, and pushes the exact scanned image to Artifact Registry after the scan succeeds. The workflow rejects the mutable `latest` tag and returns the registry digest. Configure Artifact Registry tag immutability and deploy by digest.

No service-account key is accepted. Publish requires a confirmed project ID, full WIF provider name, dedicated publisher service account, and full Artifact Registry image path. It will fail until WIF and registry permissions are bootstrapped. The build/scan job has no cloud credentials.

```yaml
jobs:
  container:
    uses: AI-Systems-Guild/github-actions/.github/workflows/docker-build.yaml@<reviewed-release-tag-or-full-sha>
    with:
      context: .
      dockerfile: Dockerfile
      image-name: guild-api
      image-tag: ${{ github.sha }}
      publish: false
```

Set `publish: true` only after the protected release path and WIF identity are reviewed. The generated SBOM is retained as an artifact for seven days; durable SBOM retention, signatures, provenance, multi-platform publishing, and registry policy are future release-engineering work.

### Cloud Run deployment

`deploy-cloud-run.yaml` requires a preconfigured protected GitHub environment, full WIF provider resource name, dedicated deployer service account, and runtime service account. It accepts only an Artifact Registry image pinned by a full SHA-256 digest, deploys with unauthenticated access disabled, checks the Cloud Run Ready condition, and performs an authenticated `/healthz` request. The deployer identity must already have only the required deployment permissions and `run.invoker` on the service for the private smoke test; the workflow does not modify IAM.

```yaml
jobs:
  deploy:
    uses: AI-Systems-Guild/github-actions/.github/workflows/deploy-cloud-run.yaml@<reviewed-release-tag-or-full-sha>
    with:
      environment-name: gcp-dev
      project-id: ${{ vars.GCP_PROJECT_ID }}
      region: ${{ vars.GCP_REGION }}
      service: guild-api
      image: ${{ vars.ARTIFACT_IMAGE_DIGEST }}
      runtime-service-account: ${{ vars.GCP_RUNTIME_SERVICE_ACCOUNT }}
      workload-identity-provider: ${{ vars.GCP_WIF_PROVIDER }}
      deployer-service-account: ${{ vars.GCP_DEPLOYER_SERVICE_ACCOUNT }}
      smoke-test-path: /healthz
```

The organization must configure `gcp-dev` as a protected GitHub environment before calling this workflow. Inputs are identifiers, not secrets. GitHub cannot authenticate through WIF until the initial GCP provider and service-account trust have been bootstrapped by an authenticated local principal. No live-GCP workflow execution has been performed.

## Pinned actions and dependency choices

External actions are pinned to full commit SHAs and annotated with their release tags: `actions/checkout` v7.0.1, `actions/setup-python` v7.1.0, `actions/setup-go` v7.1.0, `astral-sh/setup-uv` v10.4.2, `hashicorp/setup-terraform` v4.0.1, `actions/cache` v6.1.0, `bridgecrewio/checkov-action` v12.1347.0, `docker/setup-buildx-action` v4.4.1, `docker/build-push-action` v7.4.0, `aquasecurity/trivy-action` v0.36.0, `actions/upload-artifact` v7.0.2, `actions/download-artifact` v8.0.2, `google-github-actions/auth` v3, and `google-github-actions/setup-gcloud` v3.0.1. Release/source references were checked on 2026-12-13. Review upstream source, release integrity, security advisories, and runner compatibility before updating. Workflows use Ubuntu 24.04 hosted runners for Node 24-compatible actions. The workflow lint job pins Go 1.27.4 and actionlint v1.7.12; zizmor is pinned to 1.33.1.

Terraform validation uses the exact CLI version 1.17.0, performs no cloud operations, and requires a provider lock file. At discovery, Terraform Google provider 8.12.0 was the latest release listed by the official Registry (published before the December 2026 HashiCorp CI incident); the module example pins that exact provider version. HashiCorp's [HCSEC-2026-64 bulletin](https://discuss.hashicorp.com/t/hcsec-2026-64-security-update-regarding-hashicorp-ci-systems-updated-december-11-2026/78844) recommends lock files, official provider sources, and avoiding automated upgrades while its investigation continues. The provider's releases were reported by HashiCorp as verified at the bulletin update; the Guild still locks exact versions and checksums.

## Validation

From this repository:

```sh
actionlint .github/workflows/*.yaml examples/*.yaml
uv sync --locked --all-groups --all-extras --directory examples/python-service
uv run --directory examples/python-service ruff check .
uv run --directory examples/python-service ruff format --check .
uv run --directory examples/python-service pytest
```

Workflow syntax/security checks and local fixture results are recorded in the PR. Workflow release tags and release automation are not part of this initial slice.

## AI platform Terraform deployments

The [platform workflow](docs/TERRAFORM-PLATFORM.md) uses a saved GCS-backed Terraform plan and an independently reviewed apply job with Google Cloud WIF.
