# Product Guidelines — `glkvm-8021x`

- **Safety first:** Every live network change must be reversible with a baseline backup and dead-man's switch when no wired fallback is present.
- **Secrets hygiene:** Never commit, echo, or log passwords, personal SSIDs, IPs, or hostnames.
- **POSIX portability:** Target BusyBox `sh` with zero external runtime dependencies beyond stock Buildroot tools.
- **Remote-safe defaults:** Never change default `INPUT` policy to `DROP` or disable SSH password authentication without verifying `/root/.ssh/authorized_keys` is non-empty.
