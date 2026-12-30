"""Generate domains/index.md, the list of docs that agents read first."""

from typing import TYPE_CHECKING

from candiedbrain.frontmatter import split

if TYPE_CHECKING:
    from pathlib import Path


def render_index(root: Path) -> str:
    """Build the contents of domains/index.md.

    Args:
        root: The repo root. Its domains/index.md must already exist, because the
            frontmatter in it is kept.

    Returns:
        The full text of the index, with docs grouped by folder.
    """
    bundle = root / "domains"
    current = (bundle / "index.md").read_text()
    head = current[: len(current) - len(split(current)[1])]
    groups: dict[str, list[str]] = {}
    for path in sorted(bundle.rglob("*.md")):
        if path.name in {"index.md", "log.md", "README.md"}:
            continue
        data = split(path.read_text())[0]
        if not data or not data.get("type"):
            continue
        rel = path.relative_to(bundle)
        label = data["type"] + ("" if data.get("status") == "stable" else f", {data.get('status')}")
        entry = f"* [{data.get('title', rel.stem)}]({rel.as_posix()}) - {data.get('description', '')} ({label})"
        groups.setdefault(rel.parent.as_posix(), []).append(entry)
    sections = [f"# {name}\n\n" + "\n".join(entries) + "\n" for name, entries in sorted(groups.items())]
    return head + "\n" + "\n".join(sections)
