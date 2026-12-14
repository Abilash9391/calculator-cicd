# calculator-cicd

A tiny Python calculator for practicing CI/CD with CircleCI.

```bash
python3 -m calculator add 2 3        # 5
python3 -m calculator divide 10 4    # 2.5
python3 -m calculator divide 1 0     # Error: Cannot divide by zero (exit code 1)
```

Operations: `add`, `subtract`, `multiply`, `divide`, `power`.

## Run locally

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/flake8 calculator tests
.venv/bin/pytest --cov=calculator --cov-fail-under=90

docker build -t calculator .
docker run --rm calculator multiply 6 7
```

## The pipeline (`.circleci/config.yml`)

```
lint ─┐
      ├─> build-image ─┬─> publish-main                    (main branch only)
test ─┘                └─> hold-release ─> publish-release (v* tags only, manual approval)
```

| Job | What it does |
|-----|--------------|
| lint | `flake8` |
| test | `pytest` with coverage; fails below 90%; test results + HTML coverage uploaded |
| build-image | builds the Docker image, checks that `add 2 3` prints `5`, passes the image on through a workspace |
| publish-main | pushes `<user>/calculator:<sha>` and `:latest` |
| hold-release | waits for you to click **Approve** in the CircleCI UI |
| publish-release | pushes `<user>/calculator:<sha>` and `:<tag>` (e.g. `:v1.0.0`) |

## One-time setup

1. **GitHub:** create an empty repo and push this project to it.
2. **CircleCI:** sign in with GitHub → *Projects* → *Set Up Project* next to the repo →
   choose "use the existing `.circleci/config.yml`" on branch `main`.
3. **Docker Hub:** *Account Settings → Personal access tokens* → create a token with Read & Write access.
4. **CircleCI context:** *Organization Settings → Contexts → Create Context* named `dockerhub`, then add
   two environment variables:
   - `DOCKERHUB_USERNAME`: your Docker Hub username
   - `DOCKERHUB_TOKEN`: the token from step 3

   Never put these in the repo.
5. Optional: `brew install circleci` then `circleci config validate` to check the config locally.

## Practice exercises

1. **Red build:** on a branch, change `add` to return `a - b`, push, and watch `test` fail.
   Revert it and push again to watch it go green.
2. **Lint gate:** add an unused import and watch `lint` block `build-image`.
3. **Coverage gate:** add a new function with no tests and see if coverage drops below 90%.
4. **Continuous deployment:** merge to `main` and check Docker Hub for the new `:latest` tag.
5. **Release with approval:** `git tag v1.0.0 && git push origin v1.0.0`, then approve
   `hold-release` in the UI and look for the `:v1.0.0` tag.
6. **Branch protection:** in GitHub, require the CircleCI checks to pass before a PR can merge.
