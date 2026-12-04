# obelaiquality.github.io

The portfolio hub for my games and game tooling, served at <https://obelaiquality.github.io/>.

It shows six projects: Scrap Bastion, Clearance, Borrowed Trouble, the Unreal studio tooling, arena-ops and concept-forge. Each project page gives its numbers with an evidence class, a date and the source file in that project's repo. Most of those repos are private, so the hub links only to pages a visitor can open.

## Layout

```text
src/data/projects.mjs   all project text and numbers: edit here
src/assets/work/<id>/   pictures, copied from each project repo
src/pages/              start page and one page per project at /work/<id>/
tools/public_scan.py    blocks secrets, personal paths, e-mail addresses and blocked names
```

Project sites such as `/concept-forge/` live on the same domain, so pages here use `/work/<id>/`, never a repo name at the root.

## Run it

Node 22.23.4 or later.

```bash
npm ci
npm run dev
```

## Checks

```bash
make ci
```

`make ci` checks the data, builds the site, and runs the public scan on the source and on `dist/`. The scan rules hold hashes of blocked names, so they are not in this repo: `make ci RULES=<path>` points at a private copy. The "Deploy site" workflow builds with `withastro/action` and publishes with `actions/deploy-pages`. It runs by hand only. Set Settings > Pages > Source to "GitHub Actions" first.

## Rules for a number

1. It comes from a file in the project's repo, named in `source`.
2. It has an evidence class: verified, measured, ci, documented or planned.
3. A failed target stays in, and planned work is never shown as built.
