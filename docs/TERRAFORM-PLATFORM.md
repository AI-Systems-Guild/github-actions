# Terraform platform workflow

`terraform-platform.yaml` is called by the four dispatch workflows in ai-infra-lz and ai-infra-code. It accepts the stack key and an optional `apply` boolean, which defaults to false. Both jobs use Terraform 1.17.0 with read-only provider lockfiles and exact commits for the caller and private modules. It uses no dependency cache.

| Contract | Value |
| --- | --- |
| Caller | Foundation in ai-infra-lz, workloads/argocd/perimeter in ai-infra-code |
| Source | Caller commit and the module commit in `.terraform-modules-revision` |
| Plan environment | `<stack>-plan` |
| Apply environment | `<stack>-apply` with independent human reviewers |
| Environment variables | `TF_STATE_BUCKET`, `WIF_PROVIDER`, `TF_SERVICE_ACCOUNT` |
| Environment secret | `TF_MODULES_READ_TOKEN`, restricted to private module repository contents |
| Permissions | `contents: read`, `id-token: write` per Terraform job |
| Artifact | Private `tf-review` containing binary plan, reviewer copy, and bucket name for one day |

Only dispatch runs from private caller repositories on the first attempt can deploy. Plan validates with the backend disabled before authenticating and creating a saved plan. Apply downloads the same run's plan, verifies its digest and state bucket, and invokes that exact plan. The review takes place before the apply job starts, so the apply OIDC identity is unavailable until the environment gate opens. Separate pools and accounts scope both jobs, including the caller workflow and immutable reusable workflow SHA.

See ai-infra-lz's deployment runbook for preflight, WIF setup, plan review, private-repository GitHub plan requirements, and the local two-person fallback. Rehearse plan-only, pending approval, self-review rejection and WIF ref rejection with another Guild member before enabling paid slices.
