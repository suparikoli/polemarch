# polemarch: handoff

## e16 deploy 2026-12-10
- e16.mith.tech runs `178a819` (was `98ff37d`), with Frappe 16.65.0 and ERPNext 16.63.0. Older e16 lines below are history.
- Rollback: server branch `pre-20261210`, backup `~/backups-keep/e16-20261210-sw/`.
- Do not run `bench setup requirements` on that server: it cannot fetch `@mithtech-bengaluru` packages and drops `pulse` from `sites/apps.txt`.
