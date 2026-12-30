"""Parse and lint the frontmatter of the knowledge base's markdown files.

The rules for each field come from standards/frontmatter.yml.
"""

import logging
import re
from datetime import UTC, date, datetime
from typing import TYPE_CHECKING, Any, Final
from urllib.parse import unquote

import yaml

if TYPE_CHECKING:
    from pathlib import Path

LOGGER: Final = logging.getLogger(__name__)
TYPES: Final[dict[str, type]] = {"string": str, "integer": int, "boolean": bool, "list": list, "object": dict}
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
CODE = re.compile(r"^```.*?^```|`[^`\n]*`", re.DOTALL | re.MULTILINE)


def split(text: str) -> tuple[dict[str, Any] | None, str]:
    """Split a markdown file into its frontmatter and body.

    Args:
        text: Full contents of the file.

    Returns:
        The frontmatter and the body. The frontmatter is None, and the body is
        the whole text, when the file has no frontmatter block.

    Raises:
        ValueError: If the frontmatter is not a YAML mapping.
        yaml.YAMLError: If the frontmatter is not valid YAML.
    """
    match = re.match(r"---\n(.*?)^---[ \t]*(?:\n|\Z)", text, re.DOTALL | re.MULTILINE)
    if not match:
        return None, text
    data = yaml.safe_load(match[1])
    if not isinstance(data, dict):
        # The file is malformed, and callers catch ValueError for that.
        raise ValueError("frontmatter is not a mapping")  # noqa: TRY004
    return data, text[match.end() :]


def parse_time(value: str, allow_date: bool = True) -> datetime:
    """Parse an OKF timestamp.

    Args:
        value: An RFC 3339 date-time with a UTC offset, or a date.
        allow_date: Whether to accept a date without a time.

    Returns:
        The time, with its offset. A date means midnight UTC.

    Raises:
        ValueError: If the value is malformed, has no UTC offset, or is only a
            date when `allow_date` is False.
    """
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        if not allow_date:
            raise ValueError("needs a time, not only a date")
        return datetime.combine(date.fromisoformat(value), datetime.min.time(), UTC)
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError("needs a UTC offset")
    return parsed


def check_value(name: str, value: Any, spec: dict[str, Any]) -> list[str]:
    """Check one frontmatter value against its field spec.

    Args:
        name: Field name to show in errors, such as `sources[0].id`.
        value: The value to check.
        spec: The field's rules from standards/frontmatter.yml.

    Returns:
        One message per problem. Empty when the value is valid.
    """
    kind = spec.get("type")
    if kind and (not isinstance(value, TYPES[kind]) or (kind == "integer" and isinstance(value, bool))):
        hint = " (quote it)" if isinstance(value, date) else ""
        return [f"{name}: expected {kind}, got {type(value).__name__}{hint}"]
    errors = []
    if "enum" in spec and value not in spec["enum"]:
        errors.append(f"{name}: {value!r} is not one of {', '.join(spec['enum'])}")
    if "pattern" in spec and not re.fullmatch(spec["pattern"], value):
        errors.append(f"{name}: {value!r} does not match {spec['pattern']}")
    if "format" in spec:
        try:
            parse_time(value, allow_date=spec["format"] == "date-or-date-time")
        except ValueError as exc:
            errors.append(f"{name}: {value!r} is not a valid {spec['format']}: {exc}")
    if kind == "list":
        item = {"type": spec.get("items"), "fields": spec.get("fields", {})}
        for i, entry in enumerate(value):
            errors += check_value(f"{name}[{i}]", entry, item)
    if kind == "object":
        errors += check_fields(value, spec.get("fields", {}), f"{name}.")
    return errors


def check_fields(data: dict[str, Any], fields: dict[str, Any], prefix: str = "") -> list[str]:
    """Check a mapping against the specs of its fields.

    Fields that are not in the specs are ignored here. `lint` warns about them.

    Args:
        data: The frontmatter, or an object nested inside it.
        fields: Field specs by field name.
        prefix: Text to put before field names in errors, such as `generated.`.

    Returns:
        One message per problem. Empty when every field is valid.
    """
    errors = []
    for key, spec in fields.items():
        if data.get(key) in (None, "", [], {}):
            if spec.get("required"):
                errors.append(f"{prefix}{key}: required")
        else:
            errors += check_value(prefix + key, data[key], spec)
    return errors


def resolve(target: str, doc: Path, bundle: Path) -> Path:
    """Resolve a link to a file path by OKF rules.

    Args:
        target: The link target. A leading `/` means the bundle root. Anything
            else is relative to the doc. A `#fragment` is dropped.
        doc: The file that contains the link.
        bundle: The bundle root, which is domains/.

    Returns:
        The path the link points to, which may not exist.
    """
    target = unquote(target.split("#", maxsplit=1)[0])
    return bundle / target.lstrip("/") if target.startswith("/") else doc.parent / target


def check_concept(doc: Path, data: dict[str, Any], body: str, bundle: Path, now: datetime) -> tuple[list[str], list[str]]:
    """Run the checks on a knowledge doc that need more than one field.

    Call this only when the fields are already valid.

    Args:
        doc: Path to the doc.
        data: The doc's frontmatter.
        body: The doc's text after the frontmatter.
        bundle: The bundle root, which is domains/.
        now: The time to compare `stale_after` with.

    Returns:
        The errors and the warnings.
    """
    errors, warnings = [], []
    if replacement := data.get("superseded_by"):
        if data["status"] != "deprecated":
            errors.append("superseded_by: only valid with status: deprecated")
        if "://" not in replacement and not resolve(replacement, doc, bundle).is_file():
            errors.append(f"superseded_by: {replacement} does not exist")
    if data["status"] == "stable":
        written = parse_time(data["generated"]["at"]) if data.get("generated") else None
        reviews = [parse_time(v["at"]) for v in data.get("verified") or [] if v["by"].startswith("human:")]
        if not any(written is None or at >= written for at in reviews):
            errors.append("status: stable needs a human: entry in verified that is not older than generated.at")
    if data.get("stale_after") and parse_time(data["stale_after"]) <= now:
        warnings.append(f"stale since {data['stale_after']}: check it again")
    known = {s.get("id") for s in data.get("sources") or []}
    prose = CODE.sub("", body)
    unknown = sorted(set(re.findall(r"\[\^([^\]]+)\]", prose)) - known)
    errors.extend(f"footnote [^{label}] has no sources entry with that id" for label in unknown)
    local = [target for target in LINK.findall(prose) if not re.match(r"[a-z][a-z0-9+.-]*:|#", target)]
    warnings.extend(f"broken link: {target}" for target in local if not resolve(target, doc, bundle).exists())
    return errors, warnings


def matched(root: Path, schema: dict[str, Any]) -> set[Path]:
    """Find the files a schema covers.

    Args:
        root: The repo root, which the globs are relative to.
        schema: A schema entry from standards/frontmatter.yml.

    Returns:
        Files that fit `match` and don't fit `exclude`. `when` is not applied.
    """
    excluded = {p for glob in schema.get("exclude", []) for p in root.glob(glob)}
    return {p for glob in schema["match"] for p in root.glob(glob)} - excluded


def lint(root: Path, now: datetime | None = None) -> tuple[list[str], list[str]]:
    """Check every markdown file that a schema covers.

    Args:
        root: The repo root.
        now: The time to compare `stale_after` with. Defaults to the current time.

    Returns:
        The errors and the warnings, each starting with the file's path.
    """
    now = now or datetime.now(UTC)
    schemas = yaml.safe_load((root / "standards/frontmatter.yml").read_text())["schemas"]
    files = {s["id"]: matched(root, s) for s in schemas}
    # `when` schemas narrow a file family; they never pull in files on their own.
    base = set().union(*(files[s["id"]] for s in schemas if "when" not in s))
    errors, warnings = [], []
    for path in sorted(base):
        rel = path.relative_to(root)
        LOGGER.info("checking %s", rel)
        try:
            data, body = split(path.read_text())
        except (yaml.YAMLError, ValueError) as exc:
            errors.append(f"{rel}: invalid frontmatter: {exc}")
            continue
        if data is None:
            errors.append(f"{rel}: no frontmatter")
            continue
        active = [s for s in schemas if path in files[s["id"]] and all(data.get(k) == v for k, v in s.get("when", {}).items())]
        found = [e for s in active for e in check_fields(data, s["fields"])]
        known = {k for s in active for k in s["fields"]}
        notes = [f"{key}: not in the schema (typo?)" for key in data if key not in known]
        if not found and path in files["concept"]:
            more, extra = check_concept(path, data, body, root / "domains", now)
            found += more
            notes += extra
        errors += [f"{rel}: {e}" for e in dict.fromkeys(found)]
        warnings += [f"{rel}: {w}" for w in notes]
    return errors, warnings
