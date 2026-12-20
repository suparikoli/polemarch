# ADR-006: Polemarch owns the quote recipient rule
Status: proposed (G1).
- Decision: Quote Request builds its recipient list in polemarch. Flow Engine runs timing, waits and reminders; Convers8 sends and captures replies; Folio words messages. Apps talk through events and records only.
- Consequences: no Polemarch logic inside Flow Engine or Convers8.
