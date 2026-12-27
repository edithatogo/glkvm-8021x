# Contributing to `glkvm-8021x`

Thank you for contributing.

## Local Validation

Run all checks before opening a pull request:

```sh
./test.sh
for f in agent-plane/kvm-mode-ctl agent-plane/install.sh agent-plane/rollback.sh; do
  sh -n "$f" && shellcheck -s sh "$f"
done
python3 -m py_compile agent-plane/agent-kvmd.py agent-plane/agent-kvm
python3 -m unittest discover -s agent-plane -v
cd ipkvm && cargo fmt --check && cargo clippy --all-targets -- -D warnings && cargo test
```

## Security & Privacy

- Do not commit credentials, tokens, private IPs, hostnames, or personal identifiers.
- Report vulnerabilities privately via GitHub Security Advisories (see [SECURITY.md](./SECURITY.md)).
