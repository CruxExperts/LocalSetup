from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path
import re

from .manifests import _load_yaml


SKILL_NAME_RE = re.compile(r"^ls-[a-z0-9]+(?:-[a-z0-9]+)*$")


def legacy_skill_name(skill_name: str) -> str:
    return skill_name.replace("ls-", "localsetup-", 1) if skill_name.startswith("ls-") else skill_name


def skill_alias(skill_name: str) -> str:
    return skill_name.replace("localsetup-", "ls-", 1) if skill_name.startswith("localsetup-") else skill_name


def collect_skill_aliases(skills_root: Path) -> dict[str, str]:
    names = (skill_alias(path.name) for path in skills_root.iterdir() if path.is_dir())
    pack_path = skills_root.parent / "config" / "pack.yaml"
    pack = _load_yaml(pack_path) if pack_path.exists() else {}
    return skill_aliases_for(names, pack.get("alias_policy", {}))


def skill_aliases_for(names: Iterable[str], policy: dict) -> dict[str, str]:
    """Resolve published aliases against the names from the same catalog read."""
    current_skill_names = set(names)
    aliases = {legacy_skill_name(name): name for name in sorted(current_skill_names)}
    if not isinstance(policy, dict):
        raise ValueError("alias_policy must be a mapping")
    renames = policy.get("skill_renames", {})
    if not isinstance(renames, dict):
        raise ValueError("alias_policy.skill_renames must be a mapping")
    for old, target in renames.items():
        if (not isinstance(old, str) or not SKILL_NAME_RE.fullmatch(old)
                or not isinstance(target, str) or not SKILL_NAME_RE.fullmatch(target)):
            raise ValueError(f"invalid skill rename: {old!r} -> {target!r}")
        if old in current_skill_names:
            raise ValueError(f"skill rename shadows a current package: {old}")
        if target in renames:
            raise ValueError(f"skill rename chain is not supported: {old} -> {target}")
        if target not in current_skill_names:
            raise ValueError(f"skill rename target is unavailable: {old} -> {target}")
        for alias in (old, legacy_skill_name(old)):
            if alias in current_skill_names or (alias in aliases and aliases[alias] != target):
                raise ValueError(f"skill rename alias collision: {alias}")
            aliases[alias] = target
    return aliases


def collect_package_aliases(source_root: Path) -> dict[str, str]:
    """Return skill and workflow aliases accepted by source-backed package lookup."""
    from .adapter_markers import is_safe_adapter_package_name
    from .workflows import WORKFLOW_ID_RE, WORKFLOW_PACKAGE_PREFIXES, load_workflow_catalog

    source = source_root.expanduser().resolve(strict=False)
    aliases = collect_skill_aliases(source / "ls" / "skills")
    workflows = load_workflow_catalog(source)
    canonical = {workflow.package for workflow in workflows}
    for workflow in workflows:
        for alias in workflow.aliases:
            if not alias.startswith(WORKFLOW_PACKAGE_PREFIXES) or not is_safe_adapter_package_name(alias):
                continue
            prefix = next((value for value in WORKFLOW_PACKAGE_PREFIXES if alias.startswith(value)), None)
            if prefix is None or not WORKFLOW_ID_RE.fullmatch(alias[len(prefix):]):
                continue
            if alias in canonical:
                continue
            previous = aliases.setdefault(alias, workflow.package)
            if previous != workflow.package:
                raise ValueError(f"package alias collision: {alias}")
    return aliases
