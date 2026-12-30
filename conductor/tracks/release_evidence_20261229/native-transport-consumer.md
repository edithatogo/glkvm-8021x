# Inert native archive transport consumer

Observation: 30 December 2026, Australia/Brisbane. Owner: Q08, with existing
Repository Standards F05 / SEC-21 and [issue 761](https://github.com/edithatogo/repository-standards/issues/761).
Status: the upstream prerequisite and this inert consumer integration are
independently reviewed, hosted-tested and received. See the
[PR80 original evidence and receiving record](../maturity_alignment_20261229/client-transport-receiving-20261230.md).
Actual native release/profile acceptance remains separate and held.

## Received upstream prerequisite

[PR #799](https://github.com/edithatogo/repository-standards/pull/799) was normally
received at `4350153a8f0fb264da1c17a428c4b3610b6d1ec4`. Candidate
`1cf3148fc142b97d4b97fbf65c3049c8d10936a2`, tested checkout
`beb95477d234c3515508e2b48ba6f34d24b22e8f` and receiving share tree
`cf7655a70ef93f408036f5be770a57da5d2a7506`.
The [original canary](https://github.com/edithatogo/repository-standards/actions/runs/52644509772)
verified the unique numeric producer artifact and independent opaque payload
digest/size. Its native fixture archive is 146 bytes and has SHA256
`13b9b193cc3be7314fbd451183819f013e1e232bf31e58a91dd9175f0e05103c`.
Root independently checked four original native/wheel archives, both original
transport receipts and the wheel inventory bindings. The original native
receipt is held, with no native member, inventory completeness, authenticated
attestation, publication or support qualification. The reusable native transport
has nineteen passing hosted regression tests. The default wheel route remains
separate and unchanged.

The upstream draft packet has SHA256
`b9095bf0c839ea28921b0109c0b99e2f2db66f29e6386e31642071b618778a51`;
the receiving packet has SHA256
`5694fe9bc68e7710e711338c42b84bdff48e39e462264b142b3e5c8cf6c105c1`.
Main's two Starter monitor job failures and nine unreviewed advisories remain
separate from successful transport qualification. Three candidate startup
failures, including two after readiness/body editing, retain unclassified causes.
The upstream canary has no push trigger; receiving-tree applicability comes
from identical source, not a receiving-push canary.

## Thin consumer and acceptance

The [consumer workflow](../../../.github/workflows/native-evidence-transport.yml)
uses the received producer revision both for the reusable workflow and its
standards checkout. It reuses the upstream canary's known inert tar/gzip payload
construction. One job creates a single text-only fixture archive, computes its
digest and size, then uploads with a unique run/attempt filename. The separate
central verifier receives the upload's numeric artifact ID and digest, plus the
independently computed opaque payload identity. Both jobs have read-only
repository permissions; only verification also has Actions read access.
There is no application executable, device connection, signing or publisher.

The workflow is triggered by changes to its own file or this record on PRs and
main. It retains the uploaded fixture for thirty days; the inherited central
receipt upload retains seven days. Original receipts therefore need collection
before expiry. Actual hosted acceptance must verify run/attempt/head,
repository, producer artifact metadata and bytes, the exact payload identity,
the central receipt and its held flags. A workflow success or metadata response
alone does not substitute for those byte checks. This configuration does not
duplicate the central evidence parser or its tests.

## Remaining release requirements

The existing tag workflow remains held and stages its existing two-target
format. This inert contract does not silently wire actual native production,
promote additional targets or complete the native profile/aggregate adapter.
The eight-target build register is not a supported release set. Complete built
dependency and licence inventory, artifact-bound vulnerability dispositions,
actual authenticated provenance, independent clean builds, exact target-set
reconciliation, minimum runtimes and package lifecycle remain required.
Source-lock inventory is not a complete built-artifact SBOM. No SLSA level,
publication authorization or production support is claimed.

## Received inert consumer observation — 30 December 2026

Corrected candidate 7b23d57f8306d9ad099b06218190395c069f3d1b was tested at
9baa0b945d777aee894e8cd1a95a60c4f330604b and received at
db144555d8190355ac8ca208b9368f654e0227f2, sharing tree
2d526b5c2b811e93d0a87efe7cf9d65c5b464d7e. Original run
[52652704070](https://github.com/edithatogo/glkvm-8021x/actions/runs/52652704070)
passed. Producer artifact 18198869361 is a 310-byte provider ZIP; receipt
artifact 18198399496 is a separately verified 726-byte ZIP. The opaque payload
is 146 bytes, SHA256 2d2861ffb9315affe357789415bee90bb9e9729d5277a7b80b4288efc560c851.
Independent in-memory inspection identified one 53-byte inert text member.

Eleven conditional wheel/profile steps were skipped. The generic F05 job title
does not establish native-profile execution: its offline contract steps were
skipped on this route. The receipt retains every false qualification/authority
flag and SLSA claim none. No executable, full built inventory, attestation,
independent build, publication or supported target was introduced.
