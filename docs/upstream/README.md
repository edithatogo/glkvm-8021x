# Upstream coordination and distribution

The [upstream strategy](STRATEGY.md) is the current planning authority for
external contributions and package distribution. Reviewed on 29 December 2026.
It contains concrete proposal outlines and evidence gates. This review created
no external issues, comments, PRs or package publications.

## Existing submissions

| Target | Existing submission | Observed status | Evidence boundary |
| --- | --- | --- | --- |
| `gl-inet/glkvm` | [#184: reversible 802.1X toolkit](https://github.com/gl-inet/glkvm/pull/184), related [#183](https://github.com/gl-inet/glkvm/issues/183) | Open, unmerged; mergeable when checked | PR body reports one firmware/hardware deployment and explicitly lists untested cold-boot/recovery paths |
| `gl-inet/glkvm` | [#186: DNS cleanup](https://github.com/gl-inet/glkvm/pull/186), related [#185](https://github.com/gl-inet/glkvm/issues/185) | Open, unmerged; mergeable when checked | PR body reports local checks and a hardware observation; not independently repeated in this review |
| `gl-inet/glkvm` | [#188: optional agent plane](https://github.com/gl-inet/glkvm/pull/188), related [#187](https://github.com/gl-inet/glkvm/issues/187) | Open, unmerged; mergeable when checked | PR body reports tests and hardware observations at that submission's revision; current qualification remains separately tracked |

The previously referenced
[GLiNet Community Scripts issue #2](https://github.com/GLiNet-Community-Scripts/Issues/issues/2)
is retained as a historical coordination link; its current disposition was not
rechecked here. Mergeability is a transient GitHub property, not maintainer
acceptance or a completed qualification.

## Candidate contribution targets

| Platform | Correct code target | Proposed ordinary contribution | Current evidence boundary |
| --- | --- | --- | --- |
| GLKVM | [gl-inet/glkvm](https://github.com/gl-inet/glkvm) | Follow existing submissions with precise compatibility/recovery evidence when available | Preserve existing PRs; do not open duplicates |
| PiKVM | [pikvm/kvmd](https://github.com/pikvm/kvmd) | Small documented status/capture fixture and client interoperability test | Confirm a current upstream need before proposing code changes |
| JetKVM | [jetkvm/kvm](https://github.com/jetkvm/kvm) | Qualify existing native MCP/API capability behaviour and document host-service distinctions | Release 0.5.12 already includes MCP; avoid duplicating it |
| NanoKVM | [sipeed/NanoKVM](https://github.com/sipeed/NanoKVM) | Model/image/app compatibility fixture and RISC-V build/run metadata | Current source has MCP; release and hardware coverage must be verified separately |
| TinyPilot | [tiny-pilot/tinypilot](https://github.com/tiny-pilot/tinypilot) | Small status/capture documentation or fixture contribution | Local simulation does not establish behaviour of a physical TinyPilot |
| BliKVM | [blikvm/blikvm-web-server](https://github.com/blikvm/blikvm-web-server) | Native API fixture and documentation of supported capabilities | This is the source target used by the repository's upstream testbed |

The older per-vendor drafts remain available for provenance:
[GLKVM](glkvm.md), [PiKVM](pikvm.md), [JetKVM](jetkvm.md),
[NanoKVM](nanokvm.md), [TinyPilot](tinypilot.md), [BliKVM](blikvm.md).
Their proposed wording and verification claims require fresh review; they are
not established upstream findings. The strategy supersedes the former
one-issue-plus-one-PR quota and broad hardware-verification claims.

## Submission gates

1. Establish a specific current need against an exact upstream revision and
   search for an existing issue or PR. Fix this repository's adapter first when
   that is the appropriate owner.
2. Follow the target's contribution policy. A small docs/test PR may be enough;
   do not create an issue solely to accompany it.
3. Attach relevant upstream tests and explicitly label simulated, source-only,
   emulated, native and physical evidence.
4. Keep each proposal narrow, preserve attribution/licensing, and use fictional
   data without device hostnames, private addresses or credentials.
5. Prepare a concrete reviewable candidate before obtaining authorization for
   an external post or package publication. No new external post is authorized
   by this planning document.
