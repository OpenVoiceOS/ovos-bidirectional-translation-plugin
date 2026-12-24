#!/usr/bin/env python3
"""Compare the tables and JSON blocks of the pages with the source files.

Reads the sources as text and as an AST. Imports only the standard library.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
SOURCE = ast.parse((ROOT / "ovos_bidirectional_translation_plugin" / "__init__.py").read_text())
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
SECTIONS = {"opm.transformer.text": "utterance_transformers",
            "opm.transformer.dialog": "dialog_transformers"}
errors = []


def check(what, documented, code):
    print(f"compared {what}: {len(code)} item(s)")
    if documented != code:
        errors.append(f"{what}\n  docs: {documented}\n  code: {code}")


def rows(page, header):
    """Rows of the table of a page whose first header cells are `header`, or None."""
    lines = page.read_text().splitlines()
    for number, line in enumerate(lines):
        cells = [c.strip() for c in line.strip("|").split("|")]
        if line.startswith("|") and cells[:len(header)] == header:
            table = []
            for row in lines[number + 2:]:
                if not row.startswith("|"):
                    break
                table.append([c.strip().replace("`", "") for c in row.strip("|").split("|")])
            return table
    return None


def function(cls, name):
    node = next(n for n in SOURCE.body if isinstance(n, ast.ClassDef) and n.name == cls)
    return next(n for n in node.body if isinstance(n, ast.FunctionDef) and n.name == name)


def strings_on(node, target):
    """String keys that `node` subscripts or .get()s on the name or attribute `target`."""
    found = set()
    for child in ast.walk(node):
        if isinstance(child, ast.Subscript) and ast.unparse(child.value) == target:
            key = child.slice
        elif (isinstance(child, ast.Call) and isinstance(child.func, ast.Attribute)
              and child.func.attr == "get" and ast.unparse(child.func.value) == target):
            key = child.args[0]
        else:
            continue
        if isinstance(key, ast.Constant):
            found.add(key.value)
    return found


entry_points = {name: (SECTIONS[group], group, target.split(":")[1])
                for group, names in PROJECT["entry-points"].items()
                for name, target in names.items()}
table = rows(ROOT / "docs/configuration.md", ["Name in `mycroft.conf`"])
check("entry points", {r[0]: tuple(r[1:4]) for r in table or []}, entry_points)

options = {}
for call in ast.walk(function("UtteranceTranslator", "__init__")):
    if (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
            and ast.unparse(call.func) == "self.config.get"):
        options[call.args[0].value] = json.dumps(call.args[1].value)
for page in (ROOT / "README.md", ROOT / "docs/configuration.md"):
    table = rows(page, ["Key", "Default", "Effect"])
    check(f"options in {page.name}", {r[0]: r[1] for r in table or []}, options)

dialog_class = next(n for n in SOURCE.body
                    if isinstance(n, ast.ClassDef) and n.name == "DialogTranslator")
check("options of DialogTranslator", set(), strings_on(dialog_class, "self.config"))

topics = {}
for call in ast.walk(function("DialogTranslator", "bind")):
    if isinstance(call, ast.Call) and ast.unparse(call.func) == "self.bus.on":
        handler = function("DialogTranslator", call.args[1].attr)
        keys = strings_on(handler, "message.data")
        topics[call.args[0].value] = ", ".join(sorted(keys)) or "none"
table = rows(ROOT / "docs/replies.md", ["Message", "`data`"])
check("bus messages", {r[0]: r[1] for r in table or []}, topics)

for page, cls in (("utterances.md", "UtteranceTranslator"), ("replies.md", "DialogTranslator")):
    table = rows(ROOT / "docs" / page, ["Context key"])
    check(f"context keys in {page}", {r[0] for r in table or []},
          strings_on(function(cls, "transform"), "context"))

distance = next(n.value.value for n in SOURCE.body
                if isinstance(n, ast.Assign) and n.targets[0].id == "MAX_LANG_DISTANCE")
for page in ("utterances.md", "replies.md"):
    stated = re.findall(r"distance (?:is|of) (\d+) or less", (ROOT / "docs" / page).read_text())
    check(f"match distance in {page}", [int(d) for d in stated], [distance])

priorities = {ast.literal_eval(function(cls, "__init__").args.defaults[1])
              for cls in ("UtteranceTranslator", "DialogTranslator")}
stated = re.findall(r"have priority (\d+)", (ROOT / "docs/configuration.md").read_text())
check("priority", {int(p) for p in stated}, priorities)

matching = (ROOT / "docs/utterances.md").read_text()
matching = matching.split("## Language matching")[1].split("## Context keys")[0]
tags = set(re.findall(r"`([a-z]{2,3}(?:-[A-Z]{2})?)`", matching))
tests = (ROOT / "test/test_lang_matching.py").read_text()
check("tags of the matching examples", tags, {t for t in tags if f'"{t}"' in tests})

exchange = rows(ROOT / "README.md", ["Transformer"])
texts = {cell for row in exchange or [] for cell in row[2:4]}
tests = (ROOT / "test/test_plugin.py").read_text()
check("texts of the README example", texts,
      {t for t in texts if f'"{t}"' in tests} if len(texts) == 4 else set())

blocks = 0
for page in PAGES:
    for block in re.findall(r"^```json\n(.*?)^```", page.read_text(), re.S | re.M):
        blocks += 1
        try:
            config = json.loads(block)
        except json.JSONDecodeError as error:
            errors.append(f"{page.name}: JSON block does not parse: {error}")
            continue
        for section in SECTIONS.values():
            for name, settings in config.get(section, {}).items():
                if entry_points.get(name, ("",))[0] != section:
                    errors.append(f"{page.name}: {name} is not a plugin of {section}")
                unknown = set(settings) - set(options)
                if unknown:
                    errors.append(f"{page.name}: unknown option(s) {unknown} for {name}")
        if "type" in config and config["type"].startswith("ovos.language."):
            if config["type"] not in topics:
                errors.append(f"{page.name}: unknown message {config['type']}")
print(f"compared JSON blocks: {blocks}")

for error in errors:
    print("DIFFERENT:", error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
