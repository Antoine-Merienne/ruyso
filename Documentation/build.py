"""
Keep the documentation in step with the code.

    .venv/bin/python Documentation/build.py            # refresh the generated blocks, then check
    .venv/bin/python Documentation/build.py --check    # only check (what the test suite runs)
    .venv/bin/python Documentation/build.py --images   # redraw every picture (needs the [ui] extra)

The prose is written by hand. Generated are only the blocks between
``<!-- gen: ... -->`` and ``<!-- /gen -->``:

* ``node <type>``     a node's ports and its full settings table
* ``group <name>``    a settings group many nodes share (``[groups.*]``)
* ``index``           a page's table of contents, from its own headings
* ``all-nodes``       the A-Z list of every node

Names, defaults, choices and "shown when" come from each node's
``params_schema``; the sentence explaining a setting comes from
``settings.toml``. The check fails on an undocumented node or setting, on
text for a setting that no longer exists, on a stale block and on a dead link.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import tomllib
import typing
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent

import ruyso_app.nodes  # noqa: E402
from pydantic_core import PydanticUndefined  # noqa: E402
from ruyso_app.core import params as P  # noqa: E402
from ruyso_app.core.registry import NodeRegistry  # noqa: E402

PAGES = {  # category -> page, in the order the app lists them
    "loading": "nodes/loading.md",
    "transform": "nodes/transform.md",
    "model": "nodes/model.md",
    "statistics": "nodes/statistics.md",
    "grapher": "nodes/grapher.md",
    "export": "nodes/export.md",
}
MACRO = {
    "loading": "Data Loader", "transform": "Transformer", "model": "Model",
    "statistics": "Statistics", "grapher": "Grapher", "export": "Exporter",
}
PORT = {
    "dataframe": "table", "geodataframe": "map table", "figure": "chart",
    "model": "fitted model", "array": "single column", "optim": "search log",
}
BLOCK = re.compile(r"<!-- gen: (.+?) -->\n.*?<!-- /gen -->", re.S)


def load_nodes() -> dict[str, type]:
    NodeRegistry.discover_package(ruyso_app.nodes)
    found = NodeRegistry.all()
    classes = found.values() if isinstance(found, dict) else found
    return {c.node_type: c for c in classes}


class Settings:
    """``settings.toml``: node-specific text wins over category, then common."""

    def __init__(self) -> None:
        self.data = tomllib.loads((ROOT / "settings.toml").read_text(encoding="utf-8"))
        self.used: set[tuple[str, ...]] = set()

    def text(self, cls: type, name: str) -> str | None:
        for path in (
            ("nodes", cls.node_type, name), ("categories", cls.category, name), ("common", name)
        ):
            value: typing.Any = self.data
            for key in path:
                value = value.get(key) if isinstance(value, dict) else None
            if isinstance(value, str):
                self.used.add(path)
                return value
        return None

    def group_of(self, cls: type, name: str) -> str | None:
        for group, spec in self.data["groups"].items():
            if cls.category == spec["category"] and name in spec["fields"]:
                return group
        return None

    def stale(self) -> list[str]:
        every = {("common", k) for k in self.data.get("common", {})}
        for top in ("categories", "nodes"):
            for owner, entries in self.data.get(top, {}).items():
                every |= {(top, owner, k) for k in entries}
        return [".".join(p) for p in sorted(every - self.used)]


# -- rendering ---------------------------------------------------------------


def _value(value: object) -> str:
    return {"True": "on", "False": "off"}.get(str(value), f"`{value}`")


def _default(field) -> str:
    value = field.default
    if value is PydanticUndefined:
        return "*you choose*"
    if isinstance(value, bool):
        return "on" if value else "off"
    if value in (None, "", "{}"):
        return "*blank*"
    if isinstance(value, list):
        return ", ".join(f"`{v}`" for v in value)
    if isinstance(value, float):
        return f"`{value:g}`"
    return f"`{value}`"


def _choices(field) -> list[str]:
    args = [a for a in typing.get_args(field.annotation) if a is not type(None)]
    if typing.get_origin(field.annotation) is typing.Literal:
        return [str(a) for a in args if str(a)]
    ticks = P.checkbox_list_spec(field)
    if ticks and ticks.get("choices"):
        return [str(c) for c in ticks["choices"]]
    return []


def _shown_when(field) -> str:
    said = []
    if when := P.visible_when(field):
        said.append(f"`{when[0]}` is {_value(when[1])}")
    if when := P.visible_unless(field):
        said.append(f"`{when[0]}` is not {_value(when[1])}")
    if when := P.visible_when_in(field):
        said.append(f"`{when[0]}` is " + " or ".join(_value(v) for v in when[1]))
    if when := P.visible_when_set(field):
        said.append(f"`{when}` is filled in")
    if when := P.visible_when_unset(field):
        said.append(f"`{when}` is blank")
    if when := P.visible_when_kind(field):
        said.append(f"`{when[0]}` is a text or yes/no column")
    return f" *Shown when {' and '.join(said)}.*" if said else ""


def _row(name: str, field, text: str, default: str | None = None) -> str:
    missing = [c for c in _choices(field) if f"`{c}`" not in text]
    if missing:
        text += " Choices: " + ", ".join(f"`{c}`" for c in _choices(field)) + "."
    text = (text + _shown_when(field)).replace("|", "\\|")
    return f"| `{name}` | {default or _default(field)} | {text} |"


_HEAD = ["| Setting | Default | What it does |", "|---|---|---|"]


def _ports(ports) -> str:
    return ", ".join(
        f"`{p.name}` ({PORT.get(p.dtype, p.dtype)}{'' if p.required else ', optional'})" for p in ports
    ) or "nothing"


def render_node(cls: type, settings: Settings, problems: list[str]) -> str:
    rows, shared = [], {}
    for name, field in cls.params_schema.model_fields.items():
        if group := settings.group_of(cls, name):
            shared.setdefault(group, []).append((name, field))
            continue
        text = settings.text(cls, name)
        if text is None:
            problems.append(f"settings.toml: no text for {cls.node_type}.{name}")
            text = "TODO"
        rows.append(_row(name, field, text))
    out = [f"**Takes** {_ports(cls.inputs)} · **Gives** {_ports(cls.outputs)}"]
    if rows or shared:
        count = len(rows)
        label = f"All {count} settings" if count > 1 else "The only setting" if count else "Settings"
        out += ["", "<details>", f"<summary>{label}</summary>", ""]
        out += [*_HEAD, *rows] if rows else []
        for group, fields in shared.items():
            spec = settings.data["groups"][group]
            names = ", ".join(
                f"`{n}` ({_default(f)})" if n in spec.get("varies", []) else f"`{n}`"
                for n, f in fields
            )
            out += ["", f"Plus {len(fields)} [{spec['title']}]({spec['link']}): {names}."]
        out += ["", "</details>"]
    else:
        out += ["", "*No settings: wire it in and it works.*"]
    return "\n".join(out)


def render_group(name: str, nodes: dict[str, type], settings: Settings) -> str:
    spec = settings.data["groups"][name]
    rows = []
    for field_name, text in spec["fields"].items():
        owners = [
            c.params_schema.model_fields[field_name] for c in nodes.values()
            if c.category == spec["category"] and field_name in c.params_schema.model_fields
        ]
        if not owners:
            raise SystemExit(f"settings.toml: [groups.{name}] names {field_name}, which no node has")
        varies = len({_default(f) for f in owners}) > 1
        rows.append(_row(field_name, owners[0], text, "*varies*" if varies else None))
    return "\n".join([*_HEAD, *rows])


_HEADING = re.compile(r"^(#{2,3}) (.+)$", re.M)


def _slug(heading: str) -> str:
    """GitHub's heading anchor."""
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", heading).strip().lower()
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def summaries(page: str) -> list[tuple[str, str, str]]:
    """``(section, node_type, first sentence below its heading)`` in page order."""
    out, section = [], ""
    for match in _HEADING.finditer(page):
        if match[1] == "##":
            section = match[2]
        elif node := re.fullmatch(r"`(\w+)`", match[2]):
            first = page[match.end():].strip().split("\n\n")[0].replace("\n", " ")
            out.append((section, node[1], first))
    return out


def render_index(page: str) -> str:
    lines, last = [], None
    for section, node, text in summaries(page):
        if section != last:
            lines += ["", f"**[{section}](#{_slug(section)})**", "", "| Node | In one line |", "|---|---|"]
            last = section
        lines.append(f"| [`{node}`](#{node}) | {text} |")
    return "\n".join(lines).strip()


def render_all_nodes(nodes: dict[str, type]) -> str:
    lines = [f"Ruyso has **{len(nodes)} nodes**.", "", "| Node | Found under | In one line |", "|---|---|---|"]
    text = {
        node: first for page in PAGES.values()
        for _, node, first in summaries((ROOT / page).read_text(encoding="utf-8"))
    }
    for name in sorted(nodes):
        cls = nodes[name]
        page = PAGES[cls.category].removeprefix("nodes/")
        lines.append(f"| [`{name}`]({page}#{name}) | {MACRO[cls.category]} | {text.get(name, '')} |")
    return "\n".join(lines)


# -- build and check ---------------------------------------------------------


def build(write: bool) -> list[str]:
    """Render every page. Returns the problems found."""
    nodes, settings, problems = load_nodes(), Settings(), []
    placed: set[str] = set()
    for path in sorted(ROOT.rglob("*.md")):
        page = path.read_text(encoding="utf-8")
        where = path.relative_to(ROOT).as_posix()

        def fill(match: re.Match) -> str:
            kind, _, arg = match[1].partition(" ")
            if kind == "node":
                if arg not in nodes:
                    problems.append(f"{where}: documents {arg}, which is not a node any more")
                    return match[0]
                placed.add(arg)
                if PAGES.get(nodes[arg].category) != where:
                    problems.append(f"{where}: {arg} belongs in {PAGES.get(nodes[arg].category)}")
                body = render_node(nodes[arg], settings, problems)
            elif kind == "group":
                body = render_group(arg, nodes, settings)
            elif kind == "index":
                body = render_index(page)
            elif kind == "all-nodes":
                body = render_all_nodes(nodes)
            else:
                problems.append(f"{where}: unknown block {match[1]!r}")
                return match[0]
            return f"<!-- gen: {match[1]} -->\n{body}\n<!-- /gen -->"

        fresh = BLOCK.sub(fill, page)
        if fresh != page:
            if write:
                path.write_text(fresh, encoding="utf-8")
            else:
                problems.append(f"{where}: out of date, run Documentation/build.py")
        for _, node, first in summaries(fresh):
            if f"<!-- gen: node {node} -->" not in fresh:
                problems.append(f"{where}: ### `{node}` has no settings block")
            if first.startswith(("<!--", "#")):
                problems.append(f"{where}: {node} has no description")
    problems += [
        f"{PAGES.get(nodes[n].category)}: {n} is not documented" for n in sorted(set(nodes) - placed)
    ]
    problems += [f"settings.toml: {key} matches no setting" for key in settings.stale()]
    for name, cls in nodes.items():
        if cls.category == "grapher" and not (ROOT / f"images/nodes/{name}.png").exists():
            problems.append(f"images/nodes/{name}.png is missing, run build.py --images")
    return problems + check_links()


_LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")


def _anchors(path: Path) -> set[str]:
    text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
    return {_slug(m) for m in re.findall(r"^#{1,6} (.+)$", text, re.M)}


def check_links() -> list[str]:
    """Every relative link and picture must exist, down to the heading."""
    problems, linked = [], set()
    for path in [*sorted(ROOT.rglob("*.md")), REPO / "README.md"]:
        text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
        for link in _LINK.findall(text):
            link = link.removeprefix("https://github.com/Antoine-Merienne/ruyso/blob/main/")
            if "://" in link or link.startswith("mailto:"):
                continue
            target, _, anchor = link.partition("#")
            base = REPO if path.name == "README.md" and path.parent == REPO else path.parent
            file = (base / target).resolve() if target else path
            linked.add(file)
            name = path.relative_to(REPO).as_posix()
            if not file.exists():
                problems.append(f"{name}: dead link {link}")
            elif anchor and file.suffix == ".md" and anchor not in _anchors(file):
                problems.append(f"{name}: no heading for {link}")
    for picture in (ROOT / "images").rglob("*.png"):
        if picture.resolve() not in linked:
            problems.append(f"{picture.relative_to(REPO)}: not used by any page")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true", help="report problems, change nothing")
    parser.add_argument("--images", action="store_true", help="redraw the pictures first")
    args = parser.parse_args()
    if args.images:
        os.chdir(REPO)
        from pictures import draw_all  # beside this file

        draw_all(ROOT / "images")
    if not args.check:
        build(write=True)  # twice: the A-Z list quotes pages refreshed in this pass
    problems = build(write=not args.check)
    print("\n".join(problems) or "Documentation is up to date.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
