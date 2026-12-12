from __future__ import annotations

from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

from .aliases import skill_aliases_for
from .dependency_ledger import required_skill_closure
from .manifests import load_pack_config
from .models import PackConfig
from .skills import SkillInfo, load_skill_catalog, validated_pack_names
from .workflows import WorkflowInfo, load_workflow_catalog, workflow_requirements, workflows_in_packs


PRESETS = {"core", "normal", "suggested", "all", "custom"}
PROFILE_PRESETS = {"normal"}


@dataclass(frozen=True)
class PackageSelection:
    preset: str
    packs: list[str]
    skills: list[str]
    workflows: list[str]
    selectors: dict[str, list[str] | str | None] = field(default_factory=dict)
    bindings: dict[str, dict] = field(default_factory=dict)

    @property
    def packages(self) -> list[str]:
        return sorted(set([*self.skills, *self.workflows]))


def has_container_project(target_root: Path) -> bool:
    """Recognize project files without selecting an engine or privilege mode."""
    patterns = (
        "Dockerfile", "Dockerfile.*", "*.Dockerfile",
        "Containerfile", "Containerfile.*", "*.Containerfile",
        "compose.yml", "compose.yaml", "compose.*.yml", "compose.*.yaml",
        "docker-compose.yml", "docker-compose.yaml",
        "docker-compose.*.yml", "docker-compose.*.yaml",
    )
    return any(path.is_file() for pattern in patterns for path in target_root.glob(pattern))


def project_signals(target_root: Path) -> dict[str, bool]:
    """Inspect project files once for both recommendations and their explanations."""
    signals = {
        "node": (target_root / "package.json").exists(),
        "python": (target_root / "pyproject.toml").exists() or (target_root / "uv.lock").exists(),
        "docker": has_container_project(target_root),
        "github_actions": (target_root / ".github" / "workflows").is_dir(),
        "ansible": any((target_root / name).exists() for name in ("ansible.cfg", "playbook.yml", "site.yml")),
        "terraform": any(path.is_file() for path in target_root.glob("*.tf")),
        "nginx": False,
        "systemd": False,
    }
    ignored = {".git", ".hg", ".svn", ".venv", "__pycache__", "node_modules"}
    for directory, children, files in target_root.walk():
        children[:] = [name for name in children if name not in ignored and not name.startswith(".venv-")]
        if directory == target_root / ".agents" and "state" in children:
            children.remove("state")
        for name in files:
            if name.endswith(".service") and (directory / name).is_file():
                signals["systemd"] = True
            elif name.startswith("nginx") and name.endswith(".conf") and (directory / name).is_file():
                signals["nginx"] = True
            if signals["nginx"] and signals["systemd"]:
                return signals
    return signals


def recommended_packs_for_target(target_root: Path) -> list[str]:
    return packs_for_signals(project_signals(target_root))


def packs_for_signals(signals: dict[str, bool]) -> list[str]:
    packs = ["core"]
    if signals["node"] or signals["python"]:
        packs.append("dev")
    if signals["docker"] or signals["ansible"] or signals["terraform"] or signals["nginx"] or signals["systemd"]:
        packs.append("ops")
    if signals["github_actions"]:
        packs.append("publishing")
    return sorted(set(packs))


def resolve_pack_names(
    repo_root: Path,
    requested_packs: list[str] | None,
    *,
    preset: str | None = None,
    target_root: Path | None = None,
) -> list[str]:
    return _pack_names(load_pack_config(repo_root), requested_packs, preset or "core", target_root or repo_root)


def _pack_names(pack: PackConfig, requested_packs: list[str] | None,
                selected_preset: str, target_root: Path) -> list[str]:
    if selected_preset not in PRESETS:
        raise ValueError(f"unknown preset: {selected_preset}")
    if requested_packs is not None:
        names = requested_packs
    elif selected_preset == "all":
        names = list(pack.packs)
    elif selected_preset in pack.selection_profiles:
        names = list(pack.selection_profiles[selected_preset].get("packs", []))
    elif selected_preset == "suggested":
        names = recommended_packs_for_target(target_root)
    elif selected_preset == "custom":
        names = []
    elif selected_preset in PROFILE_PRESETS:
        raise ValueError(f"preset is not configured: {selected_preset}")
    else:
        names = ["core"]
    return list(dict.fromkeys(validated_pack_names(pack, names)))


def _normalize_skill_selectors(aliases: dict[str, str], values: list[str] | None, field_name: str,
                               *, external=()) -> list[str]:
    if not values:
        return []
    out: list[str] = []
    unknown: list[str] = []
    for value in values:
        candidates = [row for row in external if value in {row.name, row.selector}]
        framework_value = value.removeprefix("framework:")
        canonical = aliases.get(framework_value)
        if value.startswith("framework:"):
            candidates = []
        if candidates:
            if len(candidates) != 1 or (canonical is not None and ":" not in value):
                choices = [row.selector for row in candidates]
                if canonical is not None:
                    choices.append(f"framework:{canonical}")
                raise ValueError(f"ambiguous skill selector {value}: {', '.join(choices)}")
            row = candidates[0]
            if row.compatibility == "alignment-required":
                raise ValueError(f"skill alignment required for {row.selector}: {row.reason}")
            if row.selector not in out:
                out.append(row.selector)
            continue
        if canonical is None:
            unknown.append(value)
        elif canonical not in out:
            out.append(canonical)
    if unknown:
        raise ValueError(f"unknown {field_name}: {', '.join(sorted(unknown))}")
    return out


def _normalize_workflow_selectors(catalog: list[WorkflowInfo], values: list[str] | None, field_name: str) -> list[str]:
    if not values:
        return []
    aliases: dict[str, str] = {}
    for workflow in catalog:
        for alias in (workflow.package, workflow.workflow_id, *workflow.aliases):
            if not alias:
                continue
            previous = aliases.setdefault(alias, workflow.package)
            if previous != workflow.package:
                raise ValueError(f"ambiguous workflow selector {alias}: {previous}, {workflow.package}")
    out: list[str] = []
    unknown: list[str] = []
    for value in values:
        canonical = aliases.get(value)
        if canonical is None:
            unknown.append(value)
        elif canonical not in out:
            out.append(canonical)
    if unknown:
        raise ValueError(f"unknown {field_name}: {', '.join(sorted(unknown))}")
    return out


def _skills_for_classes(catalog: list[SkillInfo], classes: list[str] | None) -> list[str]:
    if not classes:
        return []
    wanted = set(classes)
    known = {skill.taxonomy_class for skill in catalog}
    unknown = sorted(wanted - known)
    if unknown:
        raise ValueError(f"unknown skill class(es): {', '.join(unknown)}")
    return [skill.name for skill in catalog if skill.taxonomy_class in wanted]


def _skills_for_tags(catalog: list[SkillInfo], tags: list[str] | None) -> list[str]:
    if not tags:
        return []
    wanted = set(tags)
    known = {tag for skill in catalog for tag in skill.tags}
    unknown = sorted(wanted - known)
    if unknown:
        raise ValueError(f"unknown skill tag(s): {', '.join(unknown)}")
    return [skill.name for skill in catalog if wanted.intersection(skill.tags)]


@dataclass(frozen=True)
class PackageSelector:
    """One catalog per operation, shared by global and repository selections."""

    repo_root: Path
    target_root: Path | None = None
    home: Path | None = None

    @cached_property
    def pack(self) -> PackConfig:
        return load_pack_config(self.repo_root)

    @cached_property
    def skills(self) -> list[SkillInfo]:
        return load_skill_catalog(self.repo_root, pack=self.pack)

    @cached_property
    def workflows(self) -> list[WorkflowInfo]:
        return load_workflow_catalog(self.repo_root, pack=self.pack)

    @cached_property
    def sort_order(self) -> dict[str, tuple[int, str]]:
        return {item.name: (item.sort_priority, item.name) for item in self.skills}

    @cached_property
    def legacy_aliases(self) -> dict[str, str]:
        return skill_aliases_for(self.sort_order, self.pack.alias_policy)

    @cached_property
    def external(self):
        if self.target_root is None or self.home is None:
            return []
        from .skills_external import discover_external_skills

        return discover_external_skills(self.target_root, self.home)[0]

    def resolve(
        self, *, packs: list[str] | None = None, preset: str | None = None,
        skills: list[str] | None = None, skill_classes: list[str] | None = None,
        skill_tags: list[str] | None = None, exclude_skills: list[str] | None = None,
        workflows: list[str] | None = None,
    ) -> PackageSelection:
        selected_preset = preset or "core"
        pack_names = _pack_names(self.pack, packs, selected_preset, self.target_root or self.repo_root)
        selected_workflows = workflows_in_packs(self.pack, pack_names)
        if workflows:
            explicit = _normalize_workflow_selectors(self.workflows, workflows, "workflow selector")
            selected_workflows = list(dict.fromkeys([*selected_workflows, *explicit]))

        selected = {name for key in pack_names for name in self.pack.packs[key]}
        external = []
        aliases = {}
        if skills or exclude_skills:
            external = self.external
            aliases = {name: name for name in self.sort_order} | self.legacy_aliases
        selected.update(_normalize_skill_selectors(aliases, skills, "skill selector", external=external))
        selected.update(_skills_for_classes(self.skills, skill_classes))
        selected.update(_skills_for_tags(self.skills, skill_tags))
        excluded = _normalize_skill_selectors(aliases, exclude_skills, "excluded skill", external=external)
        selected.difference_update(excluded)
        if selected_workflows:
            selected.update(workflow_requirements(self.workflows, selected_workflows))

        external_selected = [row for row in external if row.selector in selected]
        selected.difference_update(row.selector for row in external_selected)
        selected = set(required_skill_closure(self.repo_root, selected))
        bindings = {}
        for row in external_selected:
            if row.name in selected or row.name in selected_workflows:
                raise ValueError(f"selected skills conflict at visible name {row.name}; select one origin")
            bindings[row.name] = row.receipt()
            selected.add(row.name)

        return PackageSelection(
            bindings=bindings,
            preset=selected_preset,
            packs=pack_names,
            skills=sorted(selected, key=lambda name: self.sort_order.get(name, (1_000_000, name))),
            workflows=selected_workflows,
            selectors={
                "preset": selected_preset,
                "packs": pack_names,
                "skills": skills or [],
                "workflows": workflows or [],
                "skill_classes": skill_classes or [],
                "skill_tags": skill_tags or [],
                "exclude_skills": exclude_skills or [],
            },
        )


def resolve_package_selection(
    repo_root: Path,
    *,
    packs: list[str] | None = None,
    preset: str | None = None,
    skills: list[str] | None = None,
    skill_classes: list[str] | None = None,
    skill_tags: list[str] | None = None,
    exclude_skills: list[str] | None = None,
    workflows: list[str] | None = None,
    target_root: Path | None = None,
    home: Path | None = None,
) -> PackageSelection:
    return PackageSelector(repo_root, target_root, home).resolve(
        packs=packs, preset=preset, skills=skills, skill_classes=skill_classes,
        skill_tags=skill_tags, exclude_skills=exclude_skills, workflows=workflows,
    )
