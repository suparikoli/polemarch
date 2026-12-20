# ADR-005: Analytics read posted data live
Status: proposed (G1 rev 3): number cards and charts are rebuilt on Security Sale and Purchase; the old ones count Sales Invoices and show zero on e16.
- Decision: script reports and cards query Security Sale, Security Purchase and Customer Holding through trading_party. No snapshot table.
- Consequences: one source of truth; volumes are small (about 100 trades).
