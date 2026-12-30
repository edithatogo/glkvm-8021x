# Static inspection of the PR82 native artifacts

The [assessment](static-metadata-assessment.md),
[structured observations](static-metadata-observations.json),
[original capture receipt](receipt.json) and
[independent interpretation review](interpretation-review.json) preserve the
eight-target static inspection of
[native run 52751408792](https://github.com/edithatogo/glkvm-8021x/actions/runs/52751408792).
Original archives and raw LLVM logs are retained in the evidence packet; the
receipt records their exact identities. Executor paths identify those original
files and are not installation prerequisites or public download locations.

The original audit's unreceived state is historical. PR82 was subsequently
received through normal protections at
`d185b43dbba751baf6511e104b785e568455c3a6`, with the same tree
`ea2f31a08c76d061f5d38bb59374da46d22a6f5a` as its reviewed and tested source.
The [later direct Git identity check](direct-git-identity-followthrough.json)
materialized the exact original head and tested commits and verified their raw
Git identities and tree equality with the receiving commit. The reviewer's
initial unavailable-object lookups remain preserved; this later observation
does not rewrite the original audit or capture record.

These are static dependency and header facts, not tested minimum runtimes,
a complete built-artifact SBOM, lifecycle, signing or production-support
acceptance. The platform registry's supported-state and minimum-runtime
fields remain unchanged. No experimental target is activated.
