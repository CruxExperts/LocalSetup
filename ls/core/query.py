from __future__ import annotations

from pathlib import Path
from typing import Any

from .aliases import skill_aliases_for
from .manifests import load_pack_config
from .selection import packs_for_signals, project_signals
from .skills import load_skill_entries
from .workflows import load_workflow_catalog


def skill_payload(repo_root: Path, query: str | None = None, *,
                  target_root: Path | None = None, home: Path | None = None) -> dict[str, Any]:
    rows = []
    pack = load_pack_config(repo_root)
    entries = load_skill_entries(repo_root, pack)
    needle = (query or "").casefold()
    aliases = skill_aliases_for((skill.name for skill, _ in entries), pack.alias_policy)
    alias_target = aliases.get(needle.removeprefix("framework:"))
    for skill, frontmatter in entries:
        searchable = f"framework:{skill.name} {skill.description} {skill.taxonomy_class} {' '.join(skill.tags)}"
        if needle and skill.name != alias_target and needle not in searchable.casefold():
            continue
        rows.append(
            {
                "name": skill.name,
                "selector": f"framework:{skill.name}",
                "ownership": "framework",
                "description": skill.description,
                "class": skill.taxonomy_class,
                "sort_priority": skill.sort_priority,
                "tags": skill.tags,
                "owner_scope": skill.owner_scope,
                "packs": skill.packs,
                "path": str(skill.path.relative_to(repo_root)),
                "risk": frontmatter.get("risk", "low"),
                "permissions": frontmatter.get("permissions", []),
            }
        )
    findings = []
    if target_root is not None and home is not None:
        from .skills_external import discover_external_skills
        external, findings = discover_external_skills(target_root, home)
        for skill in external:
            if needle and needle not in f"{skill.selector} {skill.description}".casefold():
                continue
            rows.append({**skill.receipt(), "description": skill.description,
                         "path": str(skill.path), "packs": [],
                         "compatibility": skill.compatibility, "reason": skill.reason})
    return {"count": len(rows), "skills": rows, "findings": findings}


def workflow_payload(repo_root: Path, query: str | None = None) -> dict[str, Any]:
    rows = []
    for workflow in load_workflow_catalog(repo_root):
        haystack = f"{workflow.package} {workflow.workflow_id} {workflow.display_name} {workflow.description} {' '.join(workflow.aliases)}"
        if query and query.lower() not in haystack.lower():
            continue
        rows.append(
            {
                "package": workflow.package,
                "workflow_id": workflow.workflow_id,
                "display_name": workflow.display_name,
                "description": workflow.description,
                "aliases": workflow.aliases,
                "required_skills": workflow.required_skills,
                "packs": workflow.packs,
                "path": str(workflow.path.relative_to(repo_root)),
            }
        )
    return {"count": len(rows), "workflows": rows}


def pack_reasoning(repo_root: Path, packs: list[str] | None = None) -> dict[str, Any]:
    pack = load_pack_config(repo_root)
    selected = packs or ["core"]
    return {
        "packs": [
            {
                "pack": name,
                "skills": pack.packs.get(name, []),
                "workflows": pack.workflow_packs.get(name, []),
                "reason": "selected explicitly" if packs else "default pack",
            }
            for name in selected
        ]
    }


def graph_payload(repo_root: Path) -> dict[str, Any]:
    pack = load_pack_config(repo_root)
    edges = []
    for pack_name, skills in pack.packs.items():
        edges.extend({"from": pack_name, "to": skill, "type": "pack_skill"} for skill in skills)
    for pack_name, workflows in pack.workflow_packs.items():
        edges.extend({"from": pack_name, "to": workflow, "type": "pack_workflow"} for workflow in workflows)
    for workflow in load_workflow_catalog(repo_root, pack=pack):
        edges.extend({"from": workflow.package, "to": skill, "type": "workflow_requires_skill"} for skill in workflow.required_skills)
    return {"edges": edges}


def adopt_recommendations(target_root: Path) -> dict[str, Any]:
    signals = project_signals(target_root)
    return {"target_root": str(target_root), "signals": signals, "recommended_packs": packs_for_signals(signals)}
