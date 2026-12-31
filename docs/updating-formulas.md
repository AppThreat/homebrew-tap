# Updating formulas

Each formula in this tap points at the pre-built binaries of one AppThreat project. The workflow
`.github/workflows/update-formulas.yml` keeps them at the latest release. It runs every six hours, and
can be started by hand or by a release workflow:

```bash
gh workflow run update-formulas.yml --repo AppThreat/homebrew-tap
```

A release workflow of another repository needs a token that may start workflows here, stored as
`HOMEBREW_TAP_TOKEN`. The scheduled run needs no token, so a project gets its updates without any
change to its own workflows.

## What an update does

`scripts/update_formulas.py` reads the project from the `homepage` of each formula and asks GitHub for
its latest release. It sets the `version` and the `sha256` of every `url`. The checksum is the one
GitHub computed when the file was uploaded, and when the release has a `.sha256` file for it, the two
have to agree. The workflow then installs and tests each changed formula on macOS (Apple Silicon) and
on Linux (x86_64 and arm64), and pushes one commit for each formula that passes on all three.

A formula stays as it is while a release is less than a day old and still lacks a file, and when the
latest release is older than the version in the formula. The run fails, after it has updated the other
formulas, when a formula needs a person:

- A release that is a day old lacks a file that the formula names. If the project no longer builds for
  that platform, remove its block from the formula and from the table in the README.
- A file was replaced after its release, so its checksum changed under the same version. Find out why
  before accepting the new checksum.
- The checksum in a `.sha256` file differs from that of the binary.

## Running it locally

```bash
python3 scripts/update_formulas.py --check    # say what would change
python3 scripts/update_formulas.py parsa      # update one formula
python3 -m unittest discover -s scripts
```

Set `GITHUB_TOKEN` if GitHub limits the requests.

## Adding a formula

Add `Formula/<name>.rb` with a `homepage` on GitHub, a `version` line, and for each platform a `url`
with its `sha256` in the next line. The url has to contain `#{version}` in place of the version. The
script fills in the checksums, so any 64 hexadecimal digits do for a version older than the latest
release. Then add the formula to the tables in the README.

`ruby-ast-gen` has `sha256 :no_check` until release 2.1.0 of ruby_ast_gen exists. The first update
after that release puts the real checksums in.
