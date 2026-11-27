# SDO / DevOps Lab Manual (15 practicals)

Practicals from `docs/SDO-INDEX.pdf`. Printable manual: **`SDO-Lab-Manual.pdf`** (63 pages, A4) and the
editable `SDO-Lab-Manual.docx`.

- **Real output** (transcripts in `outputs/`, screenshots in `screenshots/`): P1-P3 on this PC; P4, P5 (steps 1-2),
  P6-P9 on a GitHub Codespace (Docker could not run here: WSL 2 / Virtual Machine Platform would not install on
  this Windows Insider build).
- **Written** ("Expected Output", marked as not executed in the manual): P5 steps 3-5, P11-P15.
- **P10** Cloud VM: theory and AWS EC2 steps, blank boxes for screenshots.

Fill in by hand: subject name and code (cover), student details, certificate, footer "Enrolment No.", index DATE/SIGN.

| # | Folder | What runs |
|---|--------|-----------|
| 1 | `p01-git` | git init, add, commit, diff, log |
| 2 | `p02-branching` | branches, fast-forward and 3-way merge, merge conflict |
| 3 | `p03-github` | `gh repo create`, push, pull request, issue, clone/pull (repo: github.com/vandit-cloud/sdo-devops-lab) |
| 4 | `p04-jenkins` | Jenkins in Docker, freestyle job building the repo |
| 5 | `p05-ci-pipeline` | Jenkins pipeline from the repo's `Jenkinsfile` |
| 6 | `app/Dockerfile` | docker build / images / history |
| 7 | - | docker run, ps, logs, exec, restart policy |
| 8 | `p08-compose` | Nginx + 2 app replicas + Redis |
| 9 | `p09-kubernetes` + `app/k8s` | kind cluster, Deployment, Service, scale, rolling update |
| 10 | - | Cloud VM: written steps only (not run yet) |
| 11 | `p11-ansible` | controller + 2 Ubuntu servers over SSH |
| 12 | `p12-terraform` | Docker provider: network, Redis, N app containers |
| 13 | `p13-prometheus` | app + Node Exporter + Prometheus + alert rules |
| 14 | `p14-grafana` | provisioned data source + dashboard |
| 15 | `app/.github/workflows` | GitHub Actions: test -> build -> deploy to kind -> smoke test |

`app/` is the demo app (Express, `/metrics`), the same code that is in the GitHub repo.
Each `pNN-*/run.sh` writes its transcript to `outputs/`. P1-P3 run locally (`bash p01-git/run.sh`); the Docker
ones run on the codespace with `bash scripts/cs.sh p06-docker-images` (the codespace `sdo-lab-...` is stopped; start
it with `gh codespace ssh`, and run `sudo iptables-legacy -I FORWARD 1 -i br+ -j ACCEPT; sudo iptables-legacy -I FORWARD 1 -o br+ -j ACCEPT`
once after it starts, or containers cannot reach each other). Screenshots: `gh codespace ports forward 8080:18080`
then `node scripts/shot.mjs <name> http://localhost:18080/`.

Rebuild the manual: `python scripts/build_manual.py` then `powershell -File scripts/finish_in_word.ps1` (needs Word).
`p03-github/run.sh` creates the GitHub repo, so it can only run once.
