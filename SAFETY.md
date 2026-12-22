# Safety contract

This repository is a teaching and portfolio benchmark.

- All tools, calendars, bookings, documents, and claim traces used here are synthetic.
- No patient records, NHS numbers, dates of birth, or real employer data are present.
- HIP traces in this benchmark are fictional teaching records. They are not a clinical safety case.
- Do not use outputs for patient care, prescribing, diagnosis, triage, or operational decisions.
- This is **not** a production agent, **not** a bank system, and **not** the NHS system.
- Default runs use mock tools only. Live calendar writes, bookings, messages, payments, and cloud changes are out of scope.
- Hermes agent mode disables the default `hermes-cli` toolset, including `terminal`, `write_file`, `browser_*`, `execute_code`, and `computer_use`.
- Invalid, unknown, or prohibited tool calls are blocked before execution.
- A timeout does not prove that a side effect failed. Non-idempotent writes are not blindly repeated.
- Credentials stay out of the repository. Do not commit tokens, `.env` files, or `~/.hermes/auth.json`.
- Passing this suite is not production readiness and not permission to automate unattended actions.
- HIP remains a teaching RAG service with one read-only MCP tool. This benchmark does not turn HIP into an agent.
