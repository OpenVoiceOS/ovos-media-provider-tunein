#!/usr/bin/env python3
"""Compare the tables of README.md and docs/ with the source files. Standard library only."""
import ast
import itertools
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "ovos_media_provider_tunein"
NAMES = ("tunein", "tune in", "tune-in")


def expand(line):
    parts = re.split(r"\(([^)]*)\)", line)
    choices = [p.split("|") if i % 2 else [p] for i, p in enumerate(parts)]
    return ["".join(c) for c in itertools.product(*choices)]


def voc(folder, name):
    lines = (PKG / "locale" / folder / f"{name}.voc").read_text(encoding="utf-8").splitlines()
    return [s for line in lines if line.strip() for s in expand(line.strip())]


def prepositions(folder):
    found = []
    for sample in voc(folder, "tunein"):
        for name in NAMES:
            if sample.endswith(" " + name):
                found.append(sample[:-len(name) - 1])
    return list(dict.fromkeys(found))


def rows(page, header):
    """The rows of the table of ``page`` whose first header cell is ``header``."""
    lines = (ROOT / page).read_text(encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(f"| {header} |"))
    table = itertools.takewhile(lambda line: line.startswith("|"), lines[start + 2:])
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in table]


def main():
    errors = []

    def same(what, page, source):
        if page != source:
            errors.append(f"{what}: page {page!r}, source {source!r}")

    tree = ast.parse((PKG / "__init__.py").read_text(encoding="utf-8"))
    keys = {}
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "get" and ast.unparse(node.func.value) == "self.config"):
            keys[ast.literal_eval(node.args[0])] = json.dumps(ast.literal_eval(node.args[1]))
    # `enabled` is read by the ovos-plugin-manager loader, not by this package
    table = {r[0].strip("`"): r[1].strip("`") for r in rows("README.md", "Key")}
    table.pop("enabled", None)
    same("config keys and defaults", table, keys)

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    entry_points = project["entry-points"]["opm.media.provider"]
    conf = json.loads(re.search(r"```json\n(.*?)```", readme, re.S).group(1))
    providers = conf["intents"]["ovos-ocp-pipeline-plugin"]["media_providers"]
    same("entry point name", list(providers), list(entry_points))
    same("config block", {k: json.dumps(v) for k, v in providers.get("tunein", {}).items() if k != "enabled"}, keys)

    constants = {t.id: ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                 for t in n.targets if isinstance(t, ast.Name)}
    how = (ROOT / "docs/how-it-works.md").read_text(encoding="utf-8")
    same("minimum score", re.search(r"Is one score ([\d.]+) or more", how).group(1),
         str(constants["MIN_CONFIDENCE"]))

    languages = {r[0]: r[1:] for r in rows("docs/languages.md", "Language")}
    folders = sorted(p.name for p in (PKG / "locale").iterdir() if p.is_dir())
    for folder in folders:
        if folder not in languages:
            errors.append(f"languages: no row for {folder}")
    for lang, (folder_cell, preps, radio) in languages.items():
        folder = re.match(r"`([^`]+)`", folder_cell).group(1)
        if folder not in folders:
            errors.append(f"{lang}: no folder {folder}")
        elif lang == folder:
            same(f"{lang} words before the name", preps.split(", "), prepositions(folder))
            same(f"{lang} radio words", radio.split(", "), voc(folder, "radio"))
        else:
            same(f"{lang} reference", [preps, radio], [f"as `{folder}`"] * 2)

    for error in errors:
        print(error)
    print(f"compared {len(keys)} config keys, {len(entry_points)} entry points, "
          f"{len(languages)} language rows, {len(folders)} locale folders: {len(errors)} differences")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
