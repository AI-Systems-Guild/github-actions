# GitHub Actions Repository Guidance

- Keep shared capabilities in reusable workflows and document inputs, outputs, permissions, secrets, caching, and consumer examples.
- Use `workflow_call`; grant minimum permissions at job scope and disable persisted checkout credentials unless a later step demonstrably needs them.
- Pin third-party Actions to reviewed full commit SHAs and include release tags as comments. Re-review the source, release integrity, runner requirements, and security advisories before updates.
- Do not add GCP credentials to CI. Deployment workflows must use GitHub OIDC and GCP Workload Identity Federation after the trusted GCP bootstrap exists.
- Validation workflows must never run Terraform apply/destroy or access cloud credentials.
- Consumer examples may use a feature branch only while testing an open PR. Published consumers must pin a reviewed immutable release reference.
- Preserve member learning: include runnable examples and ask a Guild member to exercise and review the workflow contract.
- Run actionlint, zizmor, relevant workflow fixtures, and security checks before requesting review. Record limitations accurately.
