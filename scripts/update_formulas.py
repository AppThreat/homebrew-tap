#!/usr/bin/env python3
"""Brings the formulas of this tap to the latest release of each project.

    python3 scripts/update_formulas.py [--check] [name ...]

The project is the GitHub repository in the formula's homepage, and the platforms are those the
formula has a url for. Each sha256 is the digest that GitHub computed when the file was uploaded,
and has to match the .sha256 file of the release where there is one. A formula is changed as a
whole or not at all. With --check nothing is written.

It ends with 1 when a formula needs a person: a file is missing from a release that is a day old,
or a file was replaced after its release. The other formulas are updated all the same.
"""

import argparse
import datetime
import json
import os
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
# The jobs of a release upload its files one after the other, some of them long after it appears.
UPLOAD_TIME = datetime.timedelta(days=1)

VERSION = re.compile(r'^(  version ")([^"]+)(")$', re.MULTILINE)
HOMEPAGE = re.compile(r'^  homepage "https://github\.com/([\w.-]+/[\w.-]+)"$', re.MULTILINE)
# A url and the sha256 in the line below it.
DOWNLOAD = re.compile(r'(url "([^"]+)"\n\s*sha256 )("([0-9a-f]{64})"|:no_check[^\n]*)')


class Problem(Exception):
    """A formula that a person has to look at."""


class NotYet(Exception):
    """A formula that stays as it is for now."""


def fetch(url):
    headers = {"User-Agent": "homebrew-tap", "Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as answer:
        return answer.read().decode("utf-8")


def numbers(version):
    if not re.fullmatch(r"\d+(\.\d+)*", version):
        raise Problem(f"{version!r} is not a version of numbers")
    return tuple(int(part) for part in version.split("."))


def digest(asset, assets, fetch):
    """The sha256 of a release file, checked against the .sha256 file beside it."""
    found = re.fullmatch(r"sha256:([0-9a-f]{64})", asset.get("digest") or "")
    if not found:
        raise Problem(f"GitHub gives no sha256 for {asset['name']}")
    sidecar = assets.get(f"{asset['name']}.sha256")
    if sidecar:
        words = fetch(sidecar["browser_download_url"]).split()
        if not words or words[0].lower() != found[1]:
            raise Problem(f"{sidecar['name']} does not match the file {asset['name']}")
    return found[1]


def updated(text, release, now, fetch=fetch):
    """The formula `text` at `release`, and the version."""
    old = VERSION.search(text)
    if not old or not DOWNLOAD.search(text):
        raise Problem("the formula has no version, or no url with a sha256 below it")
    if text.count("sha256 ") != len(DOWNLOAD.findall(text)):
        raise Problem("a sha256 is not in the line below its url")
    version = release["tag_name"].removeprefix("v")
    if numbers(version) < numbers(old[2]):
        raise NotYet(f"the latest release is {version}, older than {old[2]}")
    same = version == old[2]
    assets = {asset["name"]: asset for asset in release["assets"]}
    by_url = {asset["browser_download_url"].lower(): asset for asset in release["assets"]}

    def replace(match):
        url = match[2].replace("#{version}", version)
        asset = by_url.get(url.lower())
        if not asset:
            age = now - datetime.datetime.fromisoformat(release["published_at"].replace("Z", "+00:00"))
            missing = f"release {version} has no {url.rsplit('/', 1)[-1]}"
            raise NotYet(missing) if age < UPLOAD_TIME else Problem(missing)
        sha256 = digest(asset, assets, fetch)
        if same and match[4] and match[4] != sha256:
            raise Problem(f"{asset['name']} was replaced after release {version}")
        return f'{match[1]}"{sha256}"'

    text = DOWNLOAD.sub(replace, text)
    return VERSION.sub(lambda match: f"{match[1]}{version}{match[3]}", text, count=1), version


def main(words=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="write nothing")
    parser.add_argument("names", nargs="*", help="formulas, else all of them")
    args = parser.parse_args(words)
    names = args.names or sorted(file.stem for file in (ROOT / "Formula").glob("*.rb"))
    now = datetime.datetime.now(datetime.timezone.utc)
    changed, problems = [], 0
    for name in names:
        file = ROOT / "Formula" / f"{name}.rb"
        try:
            text = file.read_text(encoding="utf-8")
            project = HOMEPAGE.search(text)
            if not project:
                raise Problem("the homepage is not a GitHub repository")
            release = json.loads(fetch(f"https://api.github.com/repos/{project[1]}/releases/latest"))
            new, version = updated(text, release, now)
        except NotYet as why:
            print(f"{name}: left as it is, {why}")
            continue
        except (Problem, OSError, ValueError) as why:
            print(f"::error title={name}::{why}" if os.environ.get("CI") else f"{name}: {why}", file=sys.stderr)
            problems += 1
            continue
        if new == text:
            print(f"{name}: {version} is the latest")
            continue
        if not args.check:
            file.write_text(new, encoding="utf-8")
        changed.append(name)
        print(f"{name}: {VERSION.search(text)[2]} -> {version}")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
            out.write(f"changed={' '.join(changed)}\nproblems={problems}\n")
        return 0
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
