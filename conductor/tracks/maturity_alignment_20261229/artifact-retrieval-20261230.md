# Existing artifact retrieval: caller input correction

Observation: 30 December 2026, Australia/Brisbane. Owner: the active maturity
alignment programme's Q02 maintenance follow-through. The completed historical
public-maintenance preview track retains its bounded acceptance scope.

The [original job](https://github.com/edithatogo/glkvm-8021x/actions/runs/52644397095/job/162913880203)
on tested PR79 checkout `e07a5de288ec80196b902a45d72a1025512555bb` succeeded
overall but recorded five artifact-list HTTP 401 responses and four failed
corpus downloads. Its read-only token permissions were present; the caller
omitted the action input that delivers that token to the containers.

At the pinned upstream revision `884713a6c30a92e5e8544c39945cd7cb630abcd1`,
the [run action](https://github.com/google/clusterfuzzlite/blob/884713a6c30a92e5e8544c39945cd7cb630abcd1/actions/run_fuzzers/action.yml)
declares `github-token` required, with no default. Both it and the
[build action](https://github.com/google/clusterfuzzlite/blob/884713a6c30a92e5e8544c39945cd7cb630abcd1/actions/build_fuzzers/action.yml)
map that input directly to their container's `GITHUB_TOKEN`. The build input
is optional, also without a default. These exact source descriptors and the
original log support a concrete missing-input defect. They do not establish
the identities of the inherited version-tagged container images.

The [caller](../../../.github/workflows/cflite.yml) now supplies the existing
ephemeral `${{ github.token }}` through both inputs. Static comparison and an
independent root review confirm exactly two added mappings, with unchanged
permissions, action pins, triggers, matrix, timeout and execution limits.
There is no token value in source or evidence. No fuzzer, container, application
binary, live authentication probe, workflow rerun or new campaign was executed
to prepare this correction.

Original diagnostics and upstream source bindings are retained in packet
`7531f93603182a5abde8841841b97d48cdace98640868e134eadeb6e91a45c54`.
The candidate workflow SHA256 is
`92c994c449b9bf2f63c264385b0beba8352315ebb5851c0ff548e25479dff7c4`.
At the preparation checkpoint, authenticated retrieval still required the
ordinary exact-candidate workflow and original step-log inspection. Subsequent
PR80 qualification and protected receiving passed: four original successful
corpus downloads were recorded, with no corresponding authentication or
failed-download diagnostic. See the [receiving record](client-transport-receiving-20261230.md).
The earlier five HTTP 401 responses and four failures remain historical.
Version-tagged container source equivalence, corpus archive byte identity and
broader testing effectiveness were not newly qualified. No runtime, release or
production-support approval follows.
