#!/usr/bin/env python3
"""Build the AI-facing files on portableweb.org from the public edition.

Run from the web repo root (sync-spec.sh runs it last):

    python3 scripts/build-ai.py

Reads (hand-maintained):
    docs/spec/AUTHORING.md, AUTHORING-ESSENTIALS.md, MANIFEST.md, CONTAINER.md
    docs/tools/pweb.py
    docs/ai/SKILL.md            the Agent Skill instructions (edit this one)

Writes (generated, never edit by hand):
    docs/llms-full.txt          the authoring guide + manifest + container, one fetch
    docs/ai/authoring.md        copy of the full authoring guide
    docs/ai/portableweb.zip     installable skill: portableweb/SKILL.md,
                                references/*.md, scripts/pweb.py

The zip is reproducible (fixed timestamps, sorted entries), so it only
changes in git when its content changes.
"""
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
SPEC = os.path.join(DOCS, "spec")
AI = os.path.join(DOCS, "ai")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def spec(name):
    return read(os.path.join(SPEC, name + ".md"))


def build_llms_full():
    parts = [
        ("AUTHORING.md", "https://portableweb.org/authoring.md",
         "Authoring guide (informative): how to build, edit and pack a .pweb."),
        ("MANIFEST.md", "https://portableweb.org/spec/MANIFEST.md",
         "Manifest specification (normative)."),
        ("CONTAINER.md", "https://portableweb.org/spec/CONTAINER.md",
         "Container specification (normative)."),
    ]
    out = [
        "# PortableWeb — full documentation for AI tools\n\n",
        "> Everything an AI tool needs to make a PortableWeb (`.pweb`) file, in "
        "one fetch: the authoring guide, then the manifest and container "
        "specifications (public edition, format version 0.2). New bundles "
        "declare `\"spec_version\": \"0.2\"`. Where the guide and the "
        "specification disagree, the specification wins. Index: "
        "https://portableweb.org/llms.txt . Short guide: "
        "https://portableweb.org/authoring-essentials.md . Agent Skill: "
        "https://portableweb.org/ai/SKILL.md (package: "
        "https://portableweb.org/ai/portableweb.zip). Pack and validate with "
        "https://raw.githubusercontent.com/portableweb/spec/main/scripts/pweb.py "
        "(copy: https://portableweb.org/tools/pweb.py). Users open .pweb files "
        "with a viewer from https://portableweb.org/viewers/ .\n\n",
        "Generated from the public edition by scripts/build-ai.py; do not edit.\n\n",
        "Contents:\n\n",
    ]
    out += [f"- {name} — {desc} ({url})\n" for name, url, desc in parts]
    for name, url, desc in parts:
        out.append("\n\n" + "=" * 72 + "\n")
        out.append(f"FILE: {name}\nSOURCE: {url}\n")
        out.append("=" * 72 + "\n\n")
        out.append(spec(name[:-3]).rstrip() + "\n")
    write(os.path.join(DOCS, "llms-full.txt"), "".join(out))


def build_skill_zip():
    entries = [
        ("portableweb/SKILL.md", os.path.join(AI, "SKILL.md")),
        ("portableweb/references/AUTHORING-ESSENTIALS.md", os.path.join(SPEC, "AUTHORING-ESSENTIALS.md")),
        ("portableweb/references/AUTHORING.md", os.path.join(SPEC, "AUTHORING.md")),
        ("portableweb/references/MANIFEST.md", os.path.join(SPEC, "MANIFEST.md")),
        ("portableweb/references/CONTAINER.md", os.path.join(SPEC, "CONTAINER.md")),
        ("portableweb/scripts/pweb.py", os.path.join(DOCS, "tools", "pweb.py")),
    ]
    out = os.path.join(AI, "portableweb.zip")
    tmp = out + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for arc, src in sorted(entries):
            info = zipfile.ZipInfo(arc, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o755 if arc.endswith(".py") else 0o644) << 16
            with open(src, "rb") as f:
                z.writestr(info, f.read())
    os.replace(tmp, out)


def main():
    os.makedirs(AI, exist_ok=True)
    if not os.path.exists(os.path.join(AI, "SKILL.md")):
        sys.exit("docs/ai/SKILL.md is missing (it is hand-maintained).")
    write(os.path.join(AI, "authoring.md"), spec("AUTHORING"))
    build_llms_full()
    build_skill_zip()
    print("Built docs/llms-full.txt, docs/ai/authoring.md, docs/ai/portableweb.zip.")


if __name__ == "__main__":
    main()
