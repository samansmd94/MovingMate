# MoveMate development rules

Read README and docs/PROJECT_STATUS.md before changing the project. Treat docs/PROJECT_REQUIREMENTS.md as the approved baseline and record changes in docs/DECISION_LOG.md. Inspect the worktree and Git status, preserve owner changes, and implement only the expressly authorized phase. Update documentation and run applicable checks. Report exact results, including failed, skipped and blocked checks. Stop at the phase boundary. Never commit, push, tag, deploy, purchase, or activate live providers without authorization. Keep credentials and customer records out of Git and logs. Default integrations to offline fixtures or disabled states. If workspace access fails, report it before creating an alternative repository.

## Autonomous verification for every sprint

1. Confirm the actual repository, branch, baseline and worktree. Preserve existing changes.
2. Implement the authorized scope and run focused tests while developing it.
3. Exercise real infrastructure integrations and automate user-facing workflows in a browser. Use isolated fictional data, test accounts and local capture.
4. Diagnose defects, correct them and rerun the affected checks. Run one final integrated regression after corrections.
5. Update documentation, record evidence and verify the exact Git inventory. Prepare Git closure for owner authorization.

Codex owns unit, integration, database, infrastructure, browser, responsive, accessibility and security tests, including provider mocks, error recovery and retries. Codex also owns documentation consistency and Git inventory checks. Do not hand routine commands or functional checklists to the owner.

Reserve owner acceptance for subjective design, branding, business policy, language quality, real company information, customer media consent, spending, live provider activation and release authorization.

Use supported access and approval mechanisms first. Ask for the smallest necessary intervention only when access remains blocked, a business decision requires judgment, a financial or irreversible action needs authorization, or a physical device or human assessment is essential. Keep technical blockers separate from subjective decisions.

Reuse existing evidence for unchanged behavior. Avoid repeated full suites, unrelated rebuilds and repeated manual acceptance. Record recovery checkpoints during long work. Distinguish actual passes from failures, skips and blocked checks. Never report an unexecuted check as passed.
