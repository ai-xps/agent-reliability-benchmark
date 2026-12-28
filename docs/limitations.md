# Limitations

- Offline scores measure harness wiring. They are not evidence that Hermes or HIP would make the same tool choices.
- HIP is a teaching RAG service with one read-only MCP tool. It is not a tool-calling agent.
- HIP currently ignores extra properties. The adapter rejects extras before `handle_mcp`; that is adapter policy, not a HIP source change.
- Hermes native argument coercion is intercepted by benchmark pre-validation of original arguments. Without that check, a numeric string could reach execution after coercion.
- The benchmark interpreter is Python 3.12. Hermes currently runs from its own 3.11 virtualenv. Agent runs use that interpreter when in-process import fails.
- If Hermes import, credentials, or the configured free model fail, agent mode is recorded as blocked. The offline double is never substituted.
- The 22 December 2026 Hermes run was blocked with `No access token found for Nous Portal login.` No Hermes pass rate is published from that run.
- All tools are synthetic mocks. Passing the suite is not production readiness.
- HIP MCP evaluation uses synthetic claim traces. It is not a clinical safety case and is not clinically validated.
- EvidenceOps HTTP evaluation scores auth, schema, and gateway cases. Public `main` `ac882f7` records a 133-case held-out suite. Many of those cases are combinatorial gateway denials, not independent multi-agent tasks. Historical public run `10f905e0437d` remains the earlier 21-case slice. Neither result is clinical.
- No dashboards, live external actions, or Hermes/HIP source edits are in scope.
- A passing offline suite does not imply an 85 percent Hermes ordinary pass rate. Hermes scores are published only from a real isolated run.
