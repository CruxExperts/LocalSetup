---
name: ls-task-skill-matcher
description: "Use when a task could fit several available skills, the user requests a recommendation, or a batch needs a skill sequence. Resolve choices from the active client and keep optional public discovery separate."
metadata:
  version: "1.2"
---

# Task-to-skill matcher

**Purpose:** Provide one consistent flow for choosing the best installed skill for a user task. Use this when the user asks "what skill should I use?", asks to "pick the best", or when skill choice is unclear.

## When to use this skill

- User asks for skill recommendation or best-skill selection.
- Task-to-skill match is uncertain.
- User asks to auto-pick skills for a multi-step or batch run.

## Do not use this skill

- Load an explicitly named available skill directly. If it is unavailable, say so and explain any alternative before substituting it.

## Sources and scope

- Start with skill names, descriptions and paths exposed by the active client. Load only the relevant instructions and references. Check the client registry for its discovery mechanism when needed.
- Workspace guidance such as `AGENTS.md`, Claude instructions or a Cursor index can describe capabilities that are absent from this session. Confirm availability before offering execution.
- For source discovery, use `localsetup skill search <term>` or `localsetup workflow search <term>`. A published skill alias can identify its current framework package. A qualified selector such as `framework:ls-context` distinguishes its origin from a custom skill.
- For the full framework inventory, resolve `localsetup path doc SKILLS.md` or `localsetup path doc WORKFLOW_REGISTRY.md`. The skill catalog and generated taxonomy list class, tags and packs in priority and ID order. Catalog order is a stable tie-breaker, never a grant of authority.

## Rule ownership

This skill owns task-to-skill selection behavior. `TASK_SKILL_MATCHING.md` and `SKILLS_AND_RULES.md` are public references, while this skill carries the runtime matching flow.

- Do not add always-loaded platform rules for every skill; keep platform context compact and route users to generated catalogs or this matcher.
- If a user names a skill directly, load that skill and skip matching.
- For batch work, choose a skill sequence once at the beginning unless the user asks for parcel-by-parcel prompts.

## Mode detection

- Treat as **batch** when user request includes multiple distinct subtasks, or says "batch", "multiple steps", or "run the whole thing".
- Otherwise treat as **single task**.

## Workflow

1. **Collect intent**
   - Extract user intent and any task constraints.
   - Distinguish a request to recommend from a request to act. Check scope, permissions and the active client's tool restrictions before execution.

2. **Rank installed skills**
   - Match the requested outcome, inputs and environment to the descriptions. Check the leading candidate's triggers, exclusions and prerequisites.
   - Prefer the owner of the requested operation. Keep a workflow's required checks, even when individual steps look familiar.
   - If two origins share a name, identify the intended source. Never silently switch between a custom skill and a framework package.

3. **Single-task flow**
   - For one clear match, name the skill briefly and proceed with the authorized work. For a recommendation, explain the fit and stop there.
   - For equivalent choices, pick the closest fit. If the choice changes the outcome, cost, disclosure or authority, ask one focused question with up to three alternatives and a short reason for each.
   - For example, a request to review a pull request can use an available review skill. A request for advice on which review skill to use calls for a recommendation. Neither request by itself authorizes posting a review.

4. **Batch / long-running flow**
   - Choose the smallest sequence that covers the task, state it briefly, and reuse applicable evidence. Revisit a choice if requirements or available capabilities change.
   - Honor requests for step-by-step selection or automatic selection within each phase. If the user asks to choose by phase and gives no boundaries, propose the whole task as one phase.
   - For example, a documentation update and its validation can use the authoring and alignment skills in sequence without a separate selection prompt for each.

5. **No installed fit**
   - If no available skill fits, identify the gap and continue directly when the task permits. If a required capability is missing, explain what remains blocked.
   - For a reusable gap, suggest creating a skill with `ls-create-agent-skills` when appropriate.

## Public index rules

- Use `ls-find-public-skills` when the user requests public suggestions or an active creation or import workflow calls for it. Skip this step for routine installed-skill selection.
- If requested discovery is unavailable, report that there are no public recommendations and continue independent work. Never read the public index as a fallback, transmit private task details or install packages automatically.
- Do not implement a separate stale-index policy in this matcher. `ls-find-public-skills` owns the public index, the standard last-refresh reminder, stale detection, user prompt, refresh, and scrub behavior.
- Preserve discovery's returned last-refresh status (date and age when available), availability and freshness disclosures, and any pending user question. Do not calculate a separate freshness decision, reconstruct its prompts, or perform its maintenance sequence in this matcher.
- For complementary suggestions: return up to 3 public skills from the discovery result, each with one-line fit reason.
- To import suggestions, point user to `ls-import-external-skills` (or run it if user asks).

## Output style

- Keep outputs short, actionable, and consistently structured.
- For an explicit comparison, show up to three relevant available candidates with a one-line reason for each. Identify any meaningful tradeoff and recommend one.
- If asked to pick the best, state the choice. Preserve any separate approval needed for the action.
- For public complementary suggestions, use available enriched fields from the public index entries returned by `ls-find-public-skills`:
  - Prefer `summary_short` over raw description.
  - Include notable `requirements` or `risk_flags` in one short line.
- Rendering fallback:
  - Rich/basic markdown: numbered list with labeled fields.
  - Plain text/ascii: numbered list with `Skill:`, `Why:`, `Risks:`.

## References

- [TASK_SKILL_MATCHING.md](../../docs/TASK_SKILL_MATCHING.md) - Framework task-skill matching guidance.
- [SKILLS_AND_RULES.md](../../docs/SKILLS_AND_RULES.md) - Framework skills and rules documentation.
- [PLATFORM_REGISTRY.md](../../docs/PLATFORM_REGISTRY.md) - Framework platform registry documentation.
- [SKILL_DISCOVERY.md](../../docs/SKILL_DISCOVERY.md) - Public skill index and discovery workflow managed by `ls-find-public-skills`.
- [ls-find-public-skills](../ls-find-public-skills/SKILL.md) - Complementary public-skill recommendations.
- [ls-import-external-skills](../ls-import-external-skills/SKILL.md) - Import selected public or local skills.
- [ls-create-agent-skills](../ls-create-agent-skills/SKILL.md) - Create a new skill when no installed or public skill fits.
