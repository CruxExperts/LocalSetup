---
status: ACTIVE
version: 4.96
owner_skill: ls-task-skill-matcher
---

# Skills And Rules (LocalSetup)

**Purpose:** How the master rule (or platform context loader) and skills interact; when to load which skill; cross-platform paths.

## Model

- **Context is client-owned:** LocalSetup ships optional platform context templates. The native installer installs selected packages and explicitly selected adapters; it does not adopt those templates or replace the user's context files. Check the current client registry and active workspace before assuming a template is loaded.
- **Capability skills and workflow packages:** Capability skills live in `ls/skills/`. Workflow packages live in `ls/workflows/` and also contain `SKILL.md`, so installs both package types into the managed package library.
- **When to load a skill or workflow:** Load an available package when the task matches its description (e.g. user says "decision tree" -> ls-wf-spec-clarify-reverse). Use current client discovery for installed availability, `ls-localsetup-project-context` for framework orientation, and generated catalogs for the complete source inventory. Read relevant entries on demand; catalog membership does not prove installation.

## Skills vs workflow packages

Names and discovery context follow the circumstances that should trigger a
package. Use three to five concrete task keywords after `ls-` for skills or
`ls-wf-` for workflows, such as sudo, merge conflict, failing tests, or dependency
advisory. A description supplies natural request phrases, symptoms, relevant
commands or file types, and scope exclusions. Avoid abstract outcome labels,
redundant type words, and filler. This is the default authoring and intentional
renaming policy; it improves discovery cues without guaranteeing host selection.
Preserve published selectors through the authored alias owners and regenerate
their catalog/provenance outputs. See the
[skill authoring owner](../skills/ls-create-agent-skills/SKILL.md) and
[workflow naming standard](WORKFLOW_STANDARD.md#naming).

Use [WORKFLOW_PACKAGES.md](WORKFLOW_PACKAGES.md) as the canonical definition of:

- capability skill vs workflow package semantics
- source metadata (`SKILL.md` and `workflow.yaml`)
- managed-library install shape and adapter behavior

## Task-to-skill matching flow

Load an explicitly named available skill directly. Proceed with a clear match
within existing authority. For several steps, choose a sequence once and honor
the user's preferred checkpoints. Use `ls-task-skill-matcher` when uncertain or
when asked for recommendations. It distinguishes advice from execution and
routes requested public suggestions to `ls-find-public-skills`. See
[task-to-skill matching](TASK_SKILL_MATCHING.md) for examples and limits.

The active client owns role, model and effort selection. The experimental
`ls-agent-capability-routing` package retains its static lane selector for
explicit requests. The normal preset includes compact-worker qualification
without requiring that selector. Existing installations retain their recorded
selections until updated through the usual installation workflow.

## Platform paths

**Canonical inventory:** [PLATFORM_REGISTRY.md](PLATFORM_REGISTRY.md) links the complete generated installer inventory and owning client metadata. The examples below are not the complete selector list. Fresh adapter creation requires selection; updates of a recorded target retain its validated ownership even when selectors are omitted. A fresh global-only install does not create repo adapter paths. Context paths identify template or user-owned guidance and do not describe installer output. Verify actual loading through the current client's registry entry and configuration.

| Platform | Context loader | Skills |
|----------|----------------|--------|
| Cursor | .cursor/rules/ls-context.mdc | .agents/skills -> managed library |
| Claude Code | .claude/CLAUDE.md | .claude/skills -> managed library |
| Codex | AGENTS.md (repo root) | .agents/skills -> managed library |
| OpenClaw | platform template | .agents/skills -> managed library |
| OpenCode | AGENTS.md (repo root) | .agents/skills -> managed library |
| Kilo CLI | AGENTS.md | .agents/skills -> managed library |

## Format

Independently owned skills can stay in a project's or user's `.agents/skills`
library and use the same selection and managed adapter lifecycle. Use explicit
`repo:`, `personal:`, or `framework:` selectors when names overlap. See
[custom skill integration and provenance](SKILL_INTEROPERABILITY.md#independently-owned-local-skills)
for the optional compatibility contract and source-preservation guarantees.

- Skills follow the [Agent Skills](https://agentskills.io/specification) specification: SKILL.md with required `name` and `description` frontmatter; optional `metadata.version` for skill document versioning; body = instructions. This shared format does not guarantee identical loading, tools, permissions, or behavior across hosts.
- Workflow packages also include a spec-compatible `SKILL.md`; their LocalSetup-only `workflow.yaml` is documented in [WORKFLOW_STANDARD.md](WORKFLOW_STANDARD.md).
- **Skill document versioning:** Each skill includes `metadata.version` (e.g. `"1.0"`). Skill versions are tracked separately from the framework release version; see [AGENT_SKILLS_COMPLIANCE.md](AGENT_SKILLS_COMPLIANCE.md).
- When adding a platform or registering a new skill, use [PLATFORM_REGISTRY.md](PLATFORM_REGISTRY.md) as the source of truth.
- **Interoperability:** Format compatibility is only the starting point. External skills (for example, [Anthropic's](https://github.com/anthropics/skills)) require vetting, normalization, and sandbox testing before canonical placement and registration. Exported skills require host-specific adaptation and a real target-host smoke scenario before claiming behavioral compatibility. Follow [SKILL_INTEROPERABILITY.md](SKILL_INTEROPERABILITY.md) for the import, export, and qualification procedures.

## Maintainer references

- [Workflow packages](WORKFLOW_PACKAGES.md)
- [Workflow package standard](WORKFLOW_STANDARD.md)
- [Workflow registry](WORKFLOW_REGISTRY.md)
- [Workflow quick reference](WORKFLOW_QUICK_REF.md)
