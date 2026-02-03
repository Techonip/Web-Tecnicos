CI / Tokens quick guide

1) What the workflow does ✅
- File: `.github/workflows/backend-ci.yml`
- Runs on push and pull_request that modify `backend/**`.
- Sets up Python 3.10, installs `backend/requirements.txt`, runs `pytest -q tests` in `backend`.

2) Generate a Personal Access Token (PAT) for Git pushes (if you need to push from CLI)
- Go to GitHub → **Settings** → **Developer settings** → **Personal access tokens** → **Generate new token** (choose classic or fine-grained) 📌
- Scopes if using classic: **repo** (for full repo access); for minimal use choose 
  - repo:status, repo_deployment, public_repo, repo:invite as needed.
- For fine-grained tokens: grant access only to this repo and select the operations required (Contents -> Read & Write to push branches, Pull requests -> Read & Write to open PRs).
- Copy the token (store it safely) — you won't see it again.

3) Use token locally to push branches (two options)
- Using GitHub CLI (recommended):
  - Install `gh` and run `gh auth login` and follow the interactive instructions.
  - This stores credentials securely for git pushes.
- Using PAT in HTTPS URL (not recommended to paste in shells):
  - git remote set-url origin https://<TOKEN>@github.com/<owner>/<repo>.git
  - Then push normally: `git push --set-upstream origin fix/jira-connector-tests`
  - Remove the token from the URL after push: `git remote set-url origin https://github.com/<owner>/<repo>.git`

4) Storing token as a repository secret (for workflows that need to interact with GitHub API)
- Go to repo → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**
- Add the PAT as `GH_PAT` or `REPO_WRITE_TOKEN`.
- In workflows you can reference it with `${{ secrets.GH_PAT }}`. Prefer using the built-in `GITHUB_TOKEN` for standard repo actions when possible — it avoids needing a PAT and is created automatically for each workflow run.

5) Notes & best practices ✨
- Use `GITHUB_TOKEN` for CI tasks where possible (it is safer and auto-provisioned).
- Use fine-grained tokens instead of classic PATs when available.
- Never commit tokens to the repository or paste them in public channels.

If you want, I can also:
- Add an Action step that **pushes branches** or **opens PRs** using a stored secret PAT (I will add example steps to the workflow and instructions for adding the secret), or
- Configure a GitHub Action that runs on PRs and posts test results as comments.

Deployment workflows:
- I added two example workflows and scripts:
  - `.github/workflows/deploy-staging.yml` (runs tests and then deploys to `staging` environment, requires repo secrets: `DEPLOY_SSH_USER`, `DEPLOY_SSH_HOST`, `DEPLOY_SSH_KEY` for SSH deploy flows)
  - `.github/workflows/promote-production.yml` (manual dispatch to promote to `production` environment; jobs require `production` environment approval if you enable required reviewers in the repo settings)
- Helper scripts: `scripts/deploy_staging.sh` and `scripts/deploy_production.sh` (placeholders - they use SSH and docker compose by default; customize for your infra).

How to configure environments and secrets:
- Go to repo → Settings → Environments → create `staging` and `production` environments.
- For `production`, enable required reviewers (this forces manual approval by the reviewers before the deploy job runs).
- Go to repo → Settings → Secrets and variables → Actions → add secrets:
  - `DEPLOY_SSH_USER` — your deploy user
  - `DEPLOY_SSH_HOST` — target host
  - `DEPLOY_SSH_KEY` — private key (careful, keep secure)
  - Optional: `DOCKERHUB_USER` / `DOCKERHUB_TOKEN` if you push images

Note: the scripts are intentionally conservative. They are designed as a safe, auditable starting point; please adapt them to your production process.
