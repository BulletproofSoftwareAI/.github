#!/usr/bin/env python3
"""Release notes from CHANGELOG.md. Standard library and the gh CLI only.

  fill --tag TAG       a release was published: give it notes when its body is empty
  backfill             make the release page of every version tag that has none
  check                a pull request: a new version, or a change, needs a changelog entry

The notes of a version are its section of CHANGELOG.md. A version without a section gets the list
of merged pull requests that GitHub generates.
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys

VERSION = r"\d+\.\d+\.\d+(?:-[0-9A-Za-z][0-9A-Za-z.-]*|(?:a|b|rc)\d+(?:\.dev\d+)?|\.dev\d+)?"
TAG = re.compile(r"^(?:[a-z0-9-]+--)?v(" + VERSION + r")$")
DATE = re.compile(r"\b20\d\d-[01]\d-[0-3]\d\b")
BODY_LIMIT = 120_000  # GitHub refuses a release body over 125,000 characters


def lines_outside_code(text):
    """(line, is_outside_a_code_block) for every line."""
    fence = None
    for line in text.splitlines():
        mark = re.match(r"\s{0,3}(`{3,}|~{3,})", line)
        if fence:
            if mark and mark.group(1)[0] == fence[0] and len(mark.group(1)) >= len(fence):
                fence = None
            yield line, False
        elif mark:
            fence = mark.group(1)
            yield line, False
        else:
            yield line, True


def sections(text):
    """[(version or None, date or None, heading, body)] for every second-level heading."""
    out, current = [], None
    for line, outside in lines_outside_code(text):
        if outside and re.match(r"##\s+\S", line):
            heading = line[2:].strip()
            version = re.match(r"\[?v?(" + VERSION + r")\]?(?=[\s:,(]|$)", heading)
            date = DATE.search(heading)
            current = [version and version.group(1), date and date.group(0), heading, []]
            out.append(current)
        elif current is not None:
            current[3].append(line)
    return [(v, d, h, "\n".join(b).strip("\n")) for v, d, h, b in out]


def section(text, version):
    for found, date, heading, body in sections(text):
        if found == version:
            return date, heading, body
    return None


def order(version):
    """Sort key: numbers first; a pre-release sorts before its release."""
    base = tuple(int(n) for n in re.match(r"(\d+)\.(\d+)\.(\d+)", version).groups())
    rest = re.sub(r"^\d+\.\d+\.\d+", "", version)
    parts = tuple((0, int(p), "") if p.isdigit() else (1, 0, p)
                  for p in re.findall(r"\d+|[A-Za-z]+", rest))
    return base, not rest, parts


def absolute_links(text, repo, tag):
    """A relative link works in the file, not on the release page: point it at the tagged file."""
    def one(match):
        target = match.group(2)
        if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:|//", target):
            return match.group(0)
        if target.startswith("#"):
            target = "CHANGELOG.md" + target
        target = re.sub(r"^(\./|/)+", "", target)
        return f"{match.group(1)}https://github.com/{repo}/blob/{tag}/{target}{match.group(3)}"
    out = []
    for line, outside in lines_outside_code(text):
        out.append(re.sub(r"(\]\()([^)\s]+)((?:\s+\"[^\"]*\")?\))", one, line) if outside else line)
    return "\n".join(out)


def notes(changelog, repo, tag, tagged_on, late, generated):
    """(date, body) of the release page of a tag."""
    version = TAG.match(tag).group(1)
    found = section(changelog, version)
    date = (found and found[0]) or tagged_on
    head = f"Released {date}."
    if late:
        head += (f" This page was added on {late} for the existing tag;"
                 " it carries no image, signature or other file.")
    if found and found[2].strip():
        summary = re.sub(r"^\[?v?" + re.escape(version) + r"\]?\s*", "", found[1])
        summary = DATE.sub("", summary, count=1).strip(" \t—–-:")
        text = (f"**{summary}**\n\n" if summary else "") + absolute_links(found[2], repo, tag)
    else:
        text = generated() or "No changes were recorded for this version."
    body = head + "\n\n" + text.strip() + "\n"
    if len(body) > BODY_LIMIT:
        body = body[:BODY_LIMIT].rsplit("\n", 1)[0] + (
            f"\n\nThe rest is in [CHANGELOG.md](https://github.com/{repo}/blob/{tag}/CHANGELOG.md).\n")
    return date, body


def gh(*args, data=None):
    run = subprocess.run(["gh", "api", *args] + (["--input", "-"] if data is not None else []),
                         input=json.dumps(data) if data is not None else None,
                         capture_output=True, text=True)
    if run.returncode:
        raise SystemExit(f"gh api {' '.join(args)} failed: {run.stderr.strip()}")
    return json.loads(run.stdout) if run.stdout.strip() else None


def pages(path):
    out = []
    for chunk in gh("--paginate", "--slurp", path):
        out.extend(chunk)
    return out


def git(*args, ok=False):
    run = subprocess.run(["git", *args], capture_output=True, text=True)
    if run.returncode:
        if ok:
            return None
        raise SystemExit(f"git {' '.join(args)} failed: {run.stderr.strip()}")
    return run.stdout


def generated(repo, tag):
    return lambda: (gh("--method", "POST", f"repos/{repo}/releases/generate-notes",
                       data={"tag_name": tag}) or {}).get("body", "").strip()


def tag_dates():
    """{tag: its date}: the tagger's date, or the commit's for a lightweight tag."""
    out = git("for-each-ref", "--format=%(refname:strip=2)\t%(creatordate:unix)", "refs/tags")
    rows = (line.split("\t") for line in out.splitlines() if line)
    return {name: dt.datetime.fromtimestamp(int(when), dt.timezone.utc) for name, when in rows}


def builds_on_release():
    """The workflow of the checked-out branch that starts when a release is published, if any."""
    folder = ".github/workflows"
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        with open(os.path.join(folder, name), encoding="utf-8") as handle:
            text = handle.read()
        if "actions/release-notes@" not in text and re.search(r"^  release:\s*(#.*)?$", text, re.M):
            return name
    return None


def read_changelog():
    try:
        with open("CHANGELOG.md", encoding="utf-8") as handle:
            return handle.read()
    except FileNotFoundError:
        return ""


def fill(repo, tag):
    if not TAG.match(tag):
        print(f"{tag}: not a version tag, nothing to do")
        return 0
    release = gh(f"repos/{repo}/releases/tags/{tag}")
    if (release.get("body") or "").strip():
        print(f"{tag}: the release already has notes")
        return 0
    when = tag_dates().get(tag)
    day = when.date().isoformat() if when else release["published_at"][:10]
    _, body = notes(read_changelog(), repo, tag, day, None, generated(repo, tag))
    gh("--method", "PATCH", f"repos/{repo}/releases/{release['id']}", data={"body": body})
    print(f"{tag}: notes added ({len(body)} characters)")
    return 0


def backfill(repo, min_age_hours, only, dry_run, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    releases = pages(f"repos/{repo}/releases?per_page=100")
    have = {r["tag_name"] for r in releases}  # a draft counts: its release is under way
    published = [TAG.match(r["tag_name"]) for r in releases if not r["draft"]]
    newest = max((order(m.group(1)) for m in published if m), default=None)
    changelog, builder, unpublished = read_changelog(), builds_on_release(), []
    made = 0
    for tag, when in sorted(tag_dates().items(), key=lambda row: row[1]):
        match = TAG.match(tag)
        if not match or tag in have or (only and tag != only):
            continue
        if now - when < dt.timedelta(hours=min_age_hours):
            print(f"{tag}: tagged less than {min_age_hours} hours ago, left alone")
            continue
        version = match.group(1)
        is_newest = newest is None or order(version) > newest
        if is_newest and builder:
            # Its image is built when a person publishes the release. A page made here starts no
            # workflow, so it would stand for a version without an image.
            unpublished.append(tag)
            continue
        date, body = notes(changelog, repo, tag, when.date().isoformat(),
                           now.date().isoformat(), generated(repo, tag))
        data = {"tag_name": tag, "name": f"{tag} ({date})", "body": body, "draft": False,
                "prerelease": not re.fullmatch(r"\d+\.\d+\.\d+", version),
                "make_latest": "legacy" if is_newest else "false"}
        if dry_run:
            print(f"--- would add {data['name']}\n{body}")
        else:
            gh("--method", "POST", f"repos/{repo}/releases", data=data)
            print(f"{tag}: page added, dated {date}")
        made += 1
    print(f"{made} release page(s) {'would be ' if dry_run else ''}added")
    for tag in unpublished:
        print(f"::error::{tag} has no release. Publish it, so that {builder} builds its image.")
    return 1 if unpublished else 0


def version_in(text):
    match = re.search(r"(?<![A-Za-z])version(?:__)?[\"']?\s*[:=]\s*[\"']?v?(" + VERSION + r")", text or "", re.I)
    return match and match.group(1)


def problems(version_file, before, after, changelog, changed):
    """What a pull request still owes the changelog."""
    if version_file:
        version = version_in(after)
        if not version:
            return [f"no version found in {version_file}"]
        if version == version_in(before):
            return []
        found = section(changelog, version)
        if not found:
            return [f"{version_file} is now {version}, and CHANGELOG.md has no"
                    f" '## {version} — YYYY-MM-DD' section"]
        out = [] if found[0] else [f"the CHANGELOG.md section of {version} has no date (YYYY-MM-DD)"]
        return out if found[2].strip() else out + [f"the CHANGELOG.md section of {version} is empty"]
    if changed and "CHANGELOG.md" not in changed:
        return ["this repository has no versions, so every change needs a dated line in CHANGELOG.md"]
    return []


def check(version_file, base):
    fork = git("merge-base", base, "HEAD").strip()
    changed = [p for p in git("diff", "--name-only", fork, "HEAD").splitlines() if p]
    before = after = None
    if version_file:
        before = git("show", f"{fork}:{version_file}", ok=True)
        try:
            with open(version_file, encoding="utf-8") as handle:
                after = handle.read()
        except FileNotFoundError:
            after = ""
    found = problems(version_file, before, after, read_changelog(), changed)
    for problem in found:
        print(f"::error file=CHANGELOG.md::{problem}")
    if not found:
        print("the changelog is up to date")
    return 1 if found else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("fill")
    one.add_argument("--tag", required=True)
    two = sub.add_parser("backfill")
    two.add_argument("--min-age-hours", type=int, default=24)
    two.add_argument("--only", default="")
    two.add_argument("--dry-run", action="store_true")
    three = sub.add_parser("check")
    three.add_argument("--version-file", default="")
    three.add_argument("--base", required=True)
    args = parser.parse_args(argv)
    if args.command == "check":
        return check(args.version_file, args.base)
    repo = os.environ["GITHUB_REPOSITORY"]
    if args.command == "fill":
        return fill(repo, args.tag)
    return backfill(repo, args.min_age_hours, args.only, args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
