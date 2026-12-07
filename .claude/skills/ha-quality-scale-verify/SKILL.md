---
name: ha-quality-scale-verify
description: Verifies that the Series Picker custom integration follows a Home Assistant quality scale rule, checking whether it implements the required patterns, configurations, or code structures. Use when asked to check a rule (e.g. "check if we follow the config-flow rule"), to verify a quality tier (Bronze, Silver, Gold, Platinum), or to update quality_scale.yaml.
---

<!--
Adapted for this repository from the `ha-quality-scale-verify` skill in
home-assistant/core (https://github.com/home-assistant/core/blob/dev/.claude/skills/ha-quality-scale-verify/SKILL.md),
Copyright Home Assistant contributors, licensed under the Apache License 2.0
(https://www.apache.org/licenses/LICENSE-2.0). Changes: paths and commands
adapted to a custom integration (custom_components/, pytest-homeassistant-custom-component,
hassfest via GitHub Actions), docs sources adapted to this repository.
-->

# Verify Quality Scale Rule

You are verifying whether the Series Picker integration follows a quality scale rule. Verify one rule at a time; to check a full tier, verify each of that tier's rules (parallel subagents when possible).

Reading the code is not enough. Many rules have an objective threshold or a validator that CI enforces: run the tool and read its result instead of inferring from the source. Report the measured number or the tool's verdict; when a rule is a judgment from reading code, say so; when you could not check it, mark it **unverified** rather than implying a pass.

## 1. Understand the rule
Fetch the rule doc from `https://raw.githubusercontent.com/home-assistant/developers.home-assistant/refs/heads/master/docs/core/integration-quality-scale/rules/{rule_name}.md` and read the exact requirement; the wording matters (e.g. test-coverage is "Above 95% test coverage for all integration modules": per module, strictly above 95%). Note the tier the rule belongs to, its required patterns, and its exemption criteria. The list of rules per tier is in `https://raw.githubusercontent.com/home-assistant/developers.home-assistant/refs/heads/master/docs/core/integration-quality-scale/_includes/tiers.json`.

## 2. Inspect the integration
Verify the code as it currently is (local working tree, or a checked-out PR head), not `main`. In `custom_components/series_picker`, read `manifest.json`, `quality_scale.yaml` (each rule's `done`/`todo`/`exempt`), and the modules and `tests/` relevant to the rule.

This is a custom integration: `manifest.json` declares no `quality_scale` tier. The target tier is the one the maintainer asks about; without one, check every rule in `quality_scale.yaml`.

Docs sources, in this order: the docs change under review, then `README.md`, `docs/installation.md` (setup, all settings, troubleshooting, removal) and `ROADMAP.en.md` on the branch. German files (`README.de.md`, `docs/installation.de.md`, `ROADMAP.de.md`) must say the same; a mismatch is a finding.

## 3. Which rules to verify
- **Tier check** (the maintainer asks whether a tier is reached): verify every rule from Bronze up to the target tier, from scratch; do not trust the existing `done`/`exempt` marks.
- **Rule status changes** (flips in `quality_scale.yaml`): verify every rule whose status the diff changes, in any direction.
- **Code change only** (no `quality_scale.yaml` change): verify the changed code still satisfies the rules marked `done`. Map the diff to the rules it implicates and check those; the bar is no regression.
- **A single requested rule**: verify just that rule.

## 4. How to prove each rule
Run checks in the project's virtual environment (`.venv`, see `requirements_test.txt`). A missing dependency (ModuleNotFoundError) is a build-environment gap to fix, not a rule violation.

- **hassfest**: there is no local `script.hassfest` (it lives in home-assistant/core). It runs in CI (`.github/workflows/tests.yml`, job `hassfest`, action `home-assistant/actions/hassfest`). Read the result of that job on the pull request. It validates `manifest.json`, `strings.json` and `quality_scale.yaml`; a rule's validator runs only when that rule is `done`, and for custom integrations some validators may not run at all, so a clean run does not prove a rule; check the code too.
- **strict-typing** (platinum): run mypy in strict mode on `custom_components/series_picker` (install mypy into `.venv` if missing). Report the error count; no config means it is not done.
- **test-coverage** (silver+): run `.venv/Scripts/python -m pytest --cov=custom_components.series_picker --cov-report=term-missing` (Windows path; on Linux `.venv/bin/python`). The rule is strictly above 95% **per module**; report every module not above 95% by exact covered/total (a rounded "95%" can be 94.7%), with missing lines. Live tests (`-m live`) are skipped without a server; that is fine for coverage.
- **config-flow-test-coverage** (bronze): `config_flow.py` fully covered (100% lines), and every supported flow tested through error recovery to its correct terminal result: `CREATE_ENTRY` for user setup, `ABORT` + `reauth_successful`/`reconfigure_successful` for reauth/reconfigure, plus proof that a duplicate entry is rejected (the test asserts the flow aborts, e.g. `already_configured`). Options flows count and live in `config_flow.py`. 100% line coverage without these scenarios still fails.
- **docs-***: confirm the required sections exist in the docs (resolved as in §2). A section absent from the docs is a finding.
- **brands** (bronze): since Home Assistant 2026.3 custom integrations ship their icons in their own `brand/` folder; the `custom_integrations` folder of the `home-assistant/brands` repository is legacy (see its README). Check that `custom_components/series_picker/brand/` has `icon.png` (256x256) and `icon@2x.png` (512x512), plus the `dark_` variants if used, and that they meet the image requirements in that README.
- **Everything else**: verify by reading the code against the rule doc.

Rules are cumulative and enforced at or above their own tier (e.g. `test-coverage` is Silver; it does not fail a Bronze claim). A `done` rule whose check fails is a finding; so is an `exempt` reason that masks an implementation gap rather than genuine non-applicability.

## 5. Report findings
Talk to the maintainer in German (see CLAUDE.md); file contents stay English.

Report the rules with issues and the rules you could not check. For each issue: the rule and the problem (non-compliance, over-claimed `done`, or invalid `exempt`), the evidence (measured result / tool output / file location), and the fix. For each unchecked rule: mark it unverified and say what is needed. State which checks you ran. If every rule you could check passes and nothing is left unverified, say so in one line.

When asked to update `quality_scale.yaml`, change only statuses you verified, and keep the comment with the measured number or reason.
