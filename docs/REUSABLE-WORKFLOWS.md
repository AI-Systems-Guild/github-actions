# Reusable Workflow Contracts

The initial contracts are defined in `.github/workflows/python-ci.yaml` and `terraform-ci.yaml`. These workflows have no deployment permissions or cloud secrets. Their public interfaces and consumer examples are documented in the repository README and `examples/`.

## Release discipline

After review and merge, cut a semantic version tag for a coherent workflow contract. Consumers should pin to a full commit SHA; a release tag may be used only under the Guild's reviewed tag policy. Do not retarget published tags. Update examples and changelog for breaking input changes. Release automation, signatures, and provenance remain future work.

## Planned workflow sequence

Next slices: container build/security/SBOM, AI evaluation interface, Cloud Run deployment through OIDC/WIF, then GKE only when a concrete workload requires it. A deployment workflow must use protected GitHub environments, least-privilege permissions, and short-lived WIF credentials after GCP bootstrap. Never add a service-account key secret.
