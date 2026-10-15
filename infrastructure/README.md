# Repository and Terraform

The project is stored in the private [4alvit/house-fiber-atlas](https://github.com/4alvit/house-fiber-atlas) repository.

The repository was created with Terraform 1.15.7 through the existing `terraform-github-4alvit` project, following its independent-stack pattern. The sole state owner is HCP Terraform `victron-venus/github-house-fiber-atlas-repository`. Execution is local; automatic apply is disabled.

The working configuration root is `/Users/vmedvedev/victron/terraform-github-4alvit/stacks/house-fiber-atlas-repository`.

The full saved plan contained exactly three creations: the private repository, vulnerability alerts and automatic Dependabot security updates. Apply: 3 added, 0 changed, 0 destroyed. The full post-apply plan showed no changes, with `-detailed-exitcode=0`. The GitHub API independently confirmed `private=true` and enabled security settings.

`main.tf.reference` and `provider-lock.hcl.reference` are configuration snapshots for audit. They deliberately do not use active Terraform extensions: do not create a second state or run them as a new stack. All subsequent work belongs in the original root above, with the same HCP workspace. The personal account's canonical state was not changed.

Machine-readable receipt: `provisioning-receipt.json`. It contains no tokens, saved plans or state. Such files are excluded from this repository.

Expected warning: GitHub provider 6.x marks the `organization` parameter as deprecated. It is retained alongside `owner`, as in the existing independent stacks, so that environment variables cannot redirect operations to another owner.

The configuration was saved in commit `e3369fd15fef5ed71955bcff03e26dc1f745bc0d` on branch `codex/house-fiber-atlas-repository`; [draft PR #72](https://github.com/4alvit/terraform-github-4alvit/pull/72). Direct push to `main` was rejected by required-check rules, so publication used a separate branch without bypassing those rules. The full local `bash scripts/ci.sh` passed.
