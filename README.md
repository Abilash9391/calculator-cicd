# calculator-cicd

A tiny Python calculator for practicing CI/CD with CircleCI.

```bash
python3 -m calculator add 2 3        # 5
python3 -m calculator divide 10 4    # 2.5
python3 -m calculator divide 1 0     # Error: Cannot divide by zero (exit code 1)
```

Operations: `add`, `subtract`, `multiply`, `divide`, `power`.

There is also a web UI: a React (Vite + TypeScript) frontend in `frontend/` that calls a
FastAPI backend (`calculator/web.py`). Start it with `python3 -m calculator serve`.

| Endpoint | Description |
|----------|-------------|
| `GET /api/operations` | List of operation names |
| `POST /api/calculate` | `{"operation": "add", "a": 2, "b": 3}` → `{"result": 5}`; divide by zero → 400 |
| `GET /docs` | Interactive API docs |

## Run locally

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/flake8 calculator tests
.venv/bin/pytest --cov=calculator --cov-fail-under=90

cd frontend
npm ci
npm run lint
npm test
npm run build
cd ..

docker build -t calculator .
docker run --rm calculator multiply 6 7     # CLI
docker run --rm -p 8000:8000 calculator     # web UI at http://localhost:8000
```

### Developing the web UI

Run the API and the Vite dev server in two terminals. Vite reloads on save and forwards
`/api` requests to the API on port 8000.

```bash
.venv/bin/python -m calculator serve        # API on http://localhost:8000
cd frontend && npm run dev                  # UI on http://localhost:5173
```

To serve the production build from FastAPI without Docker, run `npm run build`, then
`STATIC_DIR=frontend/dist .venv/bin/python -m calculator serve`.

## The pipeline (`.circleci/config.yml`)

```
lint ─────┐
test ─────┼─> build-image ─┬─> publish-main                    (main branch only)
frontend ─┘                └─> hold-release ─> publish-release (v* tags only, manual approval)
```

| Job | What it does |
|-----|--------------|
| lint | `flake8` |
| test | `pytest` with coverage; fails below 90%; test results + HTML coverage uploaded |
| frontend | `eslint`, `vitest` (test results uploaded), and a production build (`tsc` + `vite build`) |
| build-image | builds the Docker image (frontend included), checks that `add 2 3` prints `5` and that the web server answers `/api/calculate` and `/`, passes the image on through a workspace |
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
