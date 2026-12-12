---
status: ACTIVE
version: 4.95
owner_skill: ls-task-skill-matcher
---

# Task-to-skill matching (LocalSetup)

Choose an available skill for the requested outcome. Use public discovery when requested or required by a creation or import workflow.

## Scope

- Applies to normal task execution when user does not name a specific skill.
- Complements (does not replace) [SKILLS_AND_RULES.md](SKILLS_AND_RULES.md).
- Detailed execution procedure lives in skill `ls-task-skill-matcher`.

## Core behavior

| Request | Response |
|---|---|
| The user names an available skill | Load it directly. Disclose an unavailable skill before suggesting a replacement. |
| A task has one clear match | Use it within the existing authorization. Skip selection prompts and unrelated public searches. |
| The user asks which skill to use | Recommend a match and explain why. Wait for an execution request before acting. |
| Options differ in outcome, access, cost or disclosure | Use `ls-task-skill-matcher` to narrow the choice. Ask only for a decision that still matters. |
| The task has several steps | Choose the sequence once and reuse applicable results. Honor requests to choose at each step or by phase. |
| No available skill fits | Explain any missing prerequisite. Continue independent work with authorized tools where possible. |

For example, a request to check a project and summarize its errors does not
require an extra skill-selection menu. If a repository skill and a personal
skill have the same name, resolve the intended origin before using either.

## Public index handling

- `ls-find-public-skills` owns [PUBLIC_SKILL_INDEX.yaml](PUBLIC_SKILL_INDEX.yaml) availability, freshness policy, prompts, and maintenance. Delegate the public discovery flow only when that skill is available to the current client; do not define another policy here. If unavailable, return no public recommendations without reading the index as a fallback or automatically installing a package.
- When discovery is in scope, present up to three complementary suggestions with a reason for each. Preserve returned last-refresh dates and ages, availability, freshness disclosures and any pending question.
- If discovery returns no recommendations, report that result and continue independent work. Import and installation require their own authority.

## Platform paths

Use the active client's exposed names, descriptions and paths. The
[platform registry](PLATFORM_REGISTRY.md) documents client-specific discovery.
Instructions in a context file may refer to packages the session cannot load.

Use `localsetup skill search git` to search framework names, descriptions,
classes and tags. An exact published alias such as `framework:ls-context`
also finds the current package. Results retain ownership, risk and permissions
where supplied. Confirm the package is available to the client before use.
Use `localsetup workflow search` to look up workflow IDs and aliases.

Each selection reads the source catalog for that operation. Global and
repository choices in one install plan share the same information. The next
plan reads changes from disk. Project recommendations skip version control,
dependency folders, standard virtual environments and private agent state when
looking for nested service and nginx configuration files.

## References

- [SKILLS_AND_RULES.md](SKILLS_AND_RULES.md)
- [PLATFORM_REGISTRY.md](PLATFORM_REGISTRY.md)
- Skill: `ls-task-skill-matcher`
