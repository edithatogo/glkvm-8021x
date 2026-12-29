# Q02: Conductor source coherence correction

Reviewed 29 December 2026, consumer base `2f240f0a5632e7ff84ad66d0aae8486571e841dd`.

## Observed mismatch (source inspection)

The consumer's `.repo-tools/conductor` gitlink is
`6e8f9a860bcdd6a2c423473c12e745200688c633`. The upstream Git API resolves it
to a skills-catalogue tree, not the released Conductor extension. Its root
does not contain `gemini-extension.json`, and none of the six expected
`commands/conductor/*.toml` files are present. The consumer also lacks
`tooling/conductor-lock.json`. This is a concrete coherence failure, not an
observed failure of an executed local-agent preview.

The latest published stable release listed by the upstream releases API is
[conductor-v0.4.1](https://github.com/gemini-cli-extensions/conductor/releases/tag/conductor-v0.4.1).
Its tag resolves to `7a5c560a4fdf5297be58594cc37527eb12790272`, the commit already selected in the reviewed
central lock. The Git tree has all six expected command TOML files and the
extension descriptor declares name `conductor` and version `0.4.1`.
Descriptor blob: `5ce66b524b24f29e3aa77d9a09cb363a53e8c662`.

## Correction candidate

Restore the consumer gitlink to the exact stable release and adopt the central
lock fields (refresh the observation date). Do not install or invoke Gemini
CLI, prompt agents, change maintenance inputs, or enable any writer.
The existing submodule URL remains unchanged. This is a deliberate return to
the maintained release profile rather than following upstream main.

The added read-only coherence workflow checks out the pinned producer
`2507ec6f847e2bcc9f5dc44159b15a47c08c90c5`, verifies the exact central
`scripts/conductor_runtime.py` Git blob
`39cb523e1cd14288620fa763e70d6b70266a72c9`, and calls only its audit
function against the consumer checkout and six current track directories.
The audit reads the lock, Git metadata, descriptor, command files and durable
context; it does not execute any Conductor command or grant write authority.
No new required branch-protection context is requested.

## Acceptance boundary

Source identities verified using the GitHub API. The candidate is not a
locally installed or hosted-verified runtime. The actual read-only check,
independent review and protected receiving remain pending.
The separate owner-only maintenance preview is unexecuted and does not become
qualified by a passing context check. Existing owner, dry-run and publication
controls remain unchanged. No device, release or package operation.
