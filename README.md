# .github

This repository holds a shared pull request template and a check that enforces it.

- [`PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md) is the default template for repositories of this
  account that do not have their own.
- [`pr-check.yml`](.github/workflows/pr-check.yml) is a reusable workflow. It fails if the PR title is not a
  [Conventional Commit](https://www.conventionalcommits.org), or if a template section is missing or empty.

## Use the check

Copy this file to `.github/workflows/pr-check.yml` in your repository:

```yaml
name: PR check

on:
  pull_request:
    types: [opened, edited, reopened, synchronize]

permissions:
  contents: read

# An edit makes the check of the old title and description out of date.
concurrency:
  group: pr-check-${{ github.event.pull_request.number }}
  cancel-in-progress: true

jobs:
  pr-check:
    uses: dlstadther/.github/.github/workflows/pr-check.yml@main
```

The check name is `pr-check / format`.

## Run the tests

```sh
python3 -m unittest discover -s tests
```
