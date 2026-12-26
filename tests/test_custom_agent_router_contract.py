import re
import shutil
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
ROUTER = REPO_ROOT / "skills" / "custom-agent-router"
SKILL = ROUTER / "SKILL.md"
CODEX_PROFILE = ROUTER / "profiles" / "codex.md"
CLAUDE_PROFILE = ROUTER / "profiles" / "claude-code.md"
MODELS = ROUTER / "models"
CONF = MODELS / "models.conf"
READER = MODELS / "read-model-role.sh"

ROLES = [
    "LIGHT",
    "EXEC",
    "EXEC_HIGH",
    "INVESTIGATE",
    "INVESTIGATE_HIGH",
    "REVIEW",
    "REVIEW_HIGH",
]
FAMILIES = {"claude": "claude-", "codex": "gpt-"}
EFFORTS = ["low", "medium", "high", "xhigh", "max"]
# A bare "claude-" or "gpt-" prefix, as used by the reader, is not a model ID.
MODEL_ID_RE = re.compile(
    r"gpt-\d|claude-[a-z]+-\d|\b(?:Sol|Terra|Luna|Astra|Opus|Sonnet|Haiku|Fable)\b"
)
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")


def read_role(role: str, family: str, reader: Path = READER) -> tuple[str, str]:
    result = subprocess.run(
        ["bash", str(reader), role, family], capture_output=True, text=True
    )
    assert result.returncode == 0, (role, family, result.stderr)
    lines = result.stdout.splitlines()
    assert len(lines) == 2, (role, family, lines)
    model, effort = lines
    assert effort in EFFORTS, (role, family, effort)
    return model, effort


def conf_rows(section: str) -> dict[str, list[str]]:
    rows: dict[str, list[str]] = {}
    current = None
    for line in CONF.read_text(encoding="utf-8").splitlines():
        fields = line.split("#", 1)[0].split()
        if not fields:
            continue
        if fields[0].startswith("["):
            current = fields[0].strip("[]")
        elif current == section:
            rows[fields[0]] = fields[1:]
    return rows


def markdown_section(text: str, heading: str) -> str:
    match = re.search(
        rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL
    )
    assert match, heading
    return match.group(1)


def relative_links(path: Path) -> list[Path]:
    links = []
    for target in LINK_RE.findall(path.read_text(encoding="utf-8")):
        target = target.split("#", 1)[0]
        if target and "://" not in target:
            links.append((path.parent / target).resolve())
    return links


def test_skill_role_table_matches_model_table():
    table = markdown_section(SKILL.read_text(encoding="utf-8"), "角色")
    names = re.findall(r"^\| `([A-Z_]+)`", table, re.MULTILINE)

    assert sorted(names) == sorted(ROLES)
    assert sorted(conf_rows("own-vendor")) == sorted(ROLES)


@pytest.mark.parametrize("family", FAMILIES)
@pytest.mark.parametrize("role", ROLES)
def test_reader_returns_the_vendor_column_for_each_role(role, family):
    model, _ = read_role(role, family)

    assert model.startswith(FAMILIES[family])


def by_role_reader(directory: Path) -> Path:
    models = directory / "models"
    shutil.copytree(MODELS, models)
    conf, count = re.subn(
        r"^(DISPATCH_MODE\s+)\S+",
        r"\g<1>by-role",
        CONF.read_text(encoding="utf-8"),
        flags=re.MULTILINE,
    )
    assert count == 1
    (models / CONF.name).write_text(conf, encoding="utf-8")
    return models / READER.name


@pytest.mark.parametrize("mode", ["own-vendor", "by-role"])
@pytest.mark.parametrize("family", FAMILIES)
@pytest.mark.parametrize("base", ["EXEC", "REVIEW", "INVESTIGATE"])
def test_high_role_is_stronger_or_uses_another_model(base, family, mode, tmp_path):
    reader = READER if mode == "own-vendor" else by_role_reader(tmp_path)
    model, effort = read_role(base, family, reader)
    high_model, high_effort = read_role(f"{base}_HIGH", family, reader)

    assert high_model != model or EFFORTS.index(high_effort) > EFFORTS.index(effort)


def test_by_role_mode_reads_every_role(tmp_path):
    reader = by_role_reader(tmp_path)
    rows = conf_rows("by-role")

    for role in ROLES:
        for family in FAMILIES:
            assert list(read_role(role, family, reader)) == rows[role], (role, family)


def test_reader_avoids_bash_4_syntax():
    bash_4 = re.compile(
        r"\b(?:declare|local|typeset)\s+-[a-zA-Z]*A"
        r"|\b(?:mapfile|readarray)\b"
        r"|\$\{[^}]*(?:,,|\^\^)[^}]*\}"
    )

    assert bash_4.findall(READER.read_text(encoding="utf-8")) == []


def test_model_ids_appear_only_in_model_table():
    offenders = []
    for path in sorted(ROUTER.rglob("*")):
        if not path.is_file() or path == CONF:
            continue
        text = path.read_text(encoding="utf-8")
        for line_number, line in enumerate(text.splitlines(), 1):
            if MODEL_ID_RE.search(line):
                offenders.append(f"{path.relative_to(REPO_ROOT)}:{line_number}: {line}")

    assert offenders == []


def test_skill_links_profiles_and_prefers_the_project_table():
    skill = SKILL.read_text(encoding="utf-8")

    links = relative_links(SKILL)
    assert CODEX_PROFILE in links
    assert CLAUDE_PROFILE in links

    section = markdown_section(skill, "模型表")
    assert "依序找，找到就停" in section
    items = dict(re.findall(r"^(\d+)\. (.*)$", section, re.MULTILINE))
    assert "專案有 `docs/agents/models.conf`" in items["1"]
    assert "<本 skill 目錄>/models/read-model-role.sh" in items["2"]

    old_roles = re.findall(r"light_worker|standard_builder|reanalyst|expert", skill)
    assert old_roles == []
    assert "Beads" not in skill


def test_production_changes_are_always_critical():
    risk = markdown_section(SKILL.read_text(encoding="utf-8"), "派工")

    assert "改正式環境或正式資料一律是 `critical`" in risk


def test_codex_exec_review_command_is_read_only_and_does_not_wait():
    profile = CODEX_PROFILE.read_text(encoding="utf-8")
    commands = re.findall(r"^codex exec .*$", profile, re.MULTILINE)

    assert len(commands) == 1
    for part in ("--sandbox read-only", "--effort ", "</dev/null"):
        assert part in commands[0], part


def test_claude_code_reviewer_template_is_read_only():
    profile = CLAUDE_PROFILE.read_text(encoding="utf-8")
    examples = re.findall(r"^```markdown\n(.*?)^```", profile, re.MULTILINE | re.DOTALL)

    assert len(examples) == 1
    assert examples[0].startswith("---\n")
    frontmatter, body = examples[0][4:].split("\n---\n", 1)
    fields = dict(line.split(": ", 1) for line in frontmatter.splitlines())

    assert fields["name"] == "reviewer"
    assert fields["description"]
    assert body.strip()
    assert fields["tools"] == "Read, Grep, Glob"
    assert "model" not in fields
    assert "effort" not in fields


def test_router_links_resolve_and_no_file_is_orphaned():
    documents = sorted(ROUTER.rglob("*.md"))
    broken = [
        (str(document.relative_to(ROUTER)), str(target))
        for document in documents
        for target in relative_links(document)
        if not target.exists()
    ]
    assert broken == []

    sources = [SKILL, *sorted((ROUTER / "profiles").glob("*.md"))]
    referenced = {
        target
        for source in sources
        for target in relative_links(source)
        if target != source
    }
    orphans = [
        str(path.relative_to(ROUTER))
        for path in sorted(ROUTER.rglob("*"))
        if path.is_file()
        and path not in {SKILL, CONF, READER}
        and path not in referenced
    ]
    assert orphans == []
