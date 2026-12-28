# Owner-requested maintenance

Keep the existing privacy check and conflict observer read-only. Use the
[shared maintenance workflow](https://github.com/edithatogo/repository-standards/blob/06cbb4d763719f0ef00ea22b519c9f496482b8de/docs/local-agentic-maintenance-standard.md)
on a standard Linux CPU. Allow only manual runs by the owner on the
public default branch. Use public or synthetic instructions.

Preview by default. The owner may turn off `dry_run` and explicitly enable
`allow_write_branch` to propose a new branch after validation. Review the
actual candidate before merging. A fresh run can differ from the preview.
No automatic review, PR approval, device access, network configuration or
release is delegated. Removing the caller retires this option.
