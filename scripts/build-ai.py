#!/usr/bin/env python3
"""Build — or check — every copy of the AI-facing material.

Run from the web repo root (sync-spec.sh runs the build last):

    python3 scripts/build-ai.py [path-to-public-spec-worktree]           # build
    python3 scripts/build-ai.py --check [path-to-public-spec-worktree]   # check only

Sources (hand-maintained, edit only these):
    docs/spec/AUTHORING.md, AUTHORING-ESSENTIALS.md, MANIFEST.md, CONTAINER.md
                                the public edition (curated from the private spec)
    docs/ai/SKILL.md            the Agent Skill instructions
    <spec-public>/scripts/pweb.py   the pack/validate tool (public repo, MIT;
                                its only source since 2026-12-13)

Generated (never edit by hand):
    docs/tools/pweb.py          copy of <spec-public>/scripts/pweb.py
    docs/authoring.md, docs/authoring-essentials.md   copies of the guides
    docs/llms-full.txt          the authoring guide + manifest + container, one fetch
    docs/ai/authoring.md        copy of the full authoring guide
    docs/ai/portableweb.zip     installable skill: portableweb/SKILL.md,
                                references/*.md, scripts/pweb.py
  and, when the public spec worktree exists (default ../spec-public):
    <spec-public>/spec/{CONTAINER,MANIFEST,AUTHORING,AUTHORING-ESSENTIALS}.md
    <spec-public>/skills/portableweb/   the same skill as a folder

--check builds everything in memory and compares it with what is on disk.
It changes nothing and exits 1 if any copy differs or is missing, so it can
run before every commit or release. The zip is reproducible (fixed
timestamps, sorted entries), so it only differs when its content does.
"""
import io
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
SPEC = os.path.join(DOCS, "spec")
AI = os.path.join(DOCS, "ai")
GUIDES = ["CONTAINER", "MANIFEST", "AUTHORING", "AUTHORING-ESSENTIALS"]


def read(path):
    with open(path, "rb") as f:
        return f.read()


PWEB_PY = os.path.join(DOCS, "tools", "pweb.py")   # replaced by the public repo's copy in main()


def spec(name):
    return read(os.path.join(SPEC, name + ".md"))


def llms_full():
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
        out.append(spec(name[:-3]).decode("utf-8").rstrip() + "\n")
    return "".join(out).encode("utf-8")


def skill_entries():
    return [
        ("portableweb/SKILL.md", read(os.path.join(AI, "SKILL.md"))),
        ("portableweb/references/AUTHORING-ESSENTIALS.md", spec("AUTHORING-ESSENTIALS")),
        ("portableweb/references/AUTHORING.md", spec("AUTHORING")),
        ("portableweb/references/MANIFEST.md", spec("MANIFEST")),
        ("portableweb/references/CONTAINER.md", spec("CONTAINER")),
        ("portableweb/scripts/pweb.py", read(PWEB_PY)),
    ]


def skill_zip():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for arc, data in sorted(skill_entries()):
            info = zipfile.ZipInfo(arc, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o755 if arc.endswith(".py") else 0o644) << 16
            z.writestr(info, data)
    return buf.getvalue()


def outputs(pub):
    """Every generated file: {absolute path: bytes}."""
    out = {
        os.path.join(DOCS, "authoring.md"): spec("AUTHORING"),
        os.path.join(DOCS, "authoring-essentials.md"): spec("AUTHORING-ESSENTIALS"),
        os.path.join(DOCS, "llms-full.txt"): llms_full(),
        os.path.join(AI, "authoring.md"): spec("AUTHORING"),
        os.path.join(AI, "portableweb.zip"): skill_zip(),
    }
    if PWEB_PY != os.path.join(DOCS, "tools", "pweb.py"):
        out[os.path.join(DOCS, "tools", "pweb.py")] = read(PWEB_PY)
    if pub:
        for name in GUIDES:
            out[os.path.join(pub, "spec", name + ".md")] = spec(name)
        for arc, data in skill_entries():
            out[os.path.join(pub, "skills", arc)] = data
    return out


def main():
    args = sys.argv[1:]
    check = "--check" in args
    args = [a for a in args if a != "--check"]
    if not os.path.exists(os.path.join(AI, "SKILL.md")):
        sys.exit("docs/ai/SKILL.md is missing (it is hand-maintained).")
    pub = args[0] if args else os.path.join(ROOT, "..", "spec-public")
    if not os.path.isdir(os.path.join(pub, "spec")):
        print(f"note: no public spec worktree at {os.path.normpath(pub)}; checking the website only.")
        pub = None
    global PWEB_PY
    if pub:
        PWEB_PY = os.path.join(pub, "scripts", "pweb.py")
    files = outputs(pub)
    if check:
        stale = []
        for path, data in sorted(files.items()):
            if not os.path.exists(path):
                stale.append(("missing", path))
            elif read(path) != data:
                stale.append(("differs", path))
        for what, path in stale:
            print(f"{what}: {os.path.relpath(path, ROOT)}")
        if stale:
            sys.exit(f"{len(stale)} copies out of step — run: sh scripts/sync-spec.sh")
        print(f"ok: all {len(files)} copies match their sources.")
        return
    changed = 0
    for path, data in files.items():
        if os.path.exists(path) and read(path) == data:
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
        if path.endswith(".py"):
            os.chmod(path, 0o755)
        changed += 1
        print("wrote " + os.path.relpath(path, ROOT))
    print(f"{changed} of {len(files)} generated files updated.")


if __name__ == "__main__":
    main()
