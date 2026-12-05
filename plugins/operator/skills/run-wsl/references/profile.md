# Profile

Machine values for local runs. Replace the values for your own VM; `SKILL.md` holds none.

- **VM memory:** TOTAL_RAM for the VM, HOST_RAM on the host, SWAP_POOL of swap. The ceiling kills the whole VM.
- **Cap (`CAP`):** a value safely under the VM total, for example 75% of it.
- **Per-job swap (`SWAP`):** a small share of the swap pool, for example 2G.
- **Log location:** `dump/logs/NAME.log` in the project, unless `LOG=` overrides it.
