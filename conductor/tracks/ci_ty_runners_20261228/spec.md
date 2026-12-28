# Spec: CI Astral `ty` Typing & `ubuntu-26.04` Runner Upgrade

## Linked GitHub Items
- Issue [#6](https://github.com/edithatogo/glkvm-8021x/issues/6) — evaluate upgrading CI runners from `ubuntu-24.04` to `ubuntu-26.04`
- Issue [#20](https://github.com/edithatogo/glkvm-8021x/issues/20) — add static type checking with Astral `ty` for `agent-plane/` and `bench/`
- PR [#24](https://github.com/edithatogo/glkvm-8021x/pull/24) (`chore/ci-ty-and-ubuntu26`)

## Scope & Acceptance Criteria
- Install a SHA-256-verified pinned release of Astral `ty` in `.github/workflows/lint.yml` alongside `ruff` and `shfmt`.
- Run `ty check` across `agent-plane/agent-kvmd.py`, `agent-plane/agent-kvm`, `agent-plane/test_agent_plane.py`, and `bench/` matching `py312` target with zero type errors.
- Verify `ubuntu-26.04` compatibility across `cflite.yml`, `lint.yml`, `privacy-secrets.yml`, and `rust.yml` (or document pinning rationale).
