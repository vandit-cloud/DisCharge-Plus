"""Builds SDO-Lab-Manual.docx (15 DevOps practicals) from the college template in docs/.

Keeps the template's cover page (subject name and code turned into blanks) and certificate, adds the
index page from docs/SDO-INDEX.pdf, then one section per practical: Aim, Objective, Theory, Procedure,
Code / configuration, Output, Conclusion.

Practicals with real output use the transcripts in outputs/ and the screenshots in screenshots/.
The others (see WRITTEN below) carry an "Expected Output" written by hand and say so in the manual.

Run:  python scripts/build_manual.py      then  powershell -File scripts/finish_in_word.ps1  (PDF)
"""
import json
import re
import shutil
import struct
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT.parent / "docs" / "format for LAB Manual (1).docx"
OUT = ROOT / "SDO-Lab-Manual.docx"
SHOTS = ROOT / "screenshots"
OUTPUTS = ROOT / "outputs"

BODY_FONT = "Times New Roman"
CODE_FONT = "Consolas"
TEXT_WIDTH_EMU = int(6.2 * 914400)
MAX_IMG_HEIGHT_EMU = int(8.0 * 914400)

WIN = "Windows 11, Git 2.50, GitHub CLI 2.89 (Git Bash)"
LINUX = "Ubuntu 22.04 Linux (GitHub Codespace, 4 CPU), Docker 29.8, Docker Compose 5.5"

EXPECTED_NOTE = ("These commands were not executed while this manual was prepared. The output below shows what "
                 "they print; container IDs, commit hashes, times and counts will be different on your machine. "
                 "Run the practical in the lab and attach screenshots of your own run.")

# ---------------------------------------------------------------- practical content

P = [
    # 1 ------------------------------------------------------------------
    {
        "title": "Installation of Git and Repository Creation",
        "objective": "Understand version control basics",
        "env": WIN,
        "theory": [
            "A Version Control System (VCS) records every change made to a set of files so that any earlier version "
            "can be brought back, changes can be compared, and several people can work on the same project. Git is a "
            "distributed VCS: every developer has a full copy of the repository, including its complete history.",
            "A Git project has three areas. The working directory holds the files being edited, the staging area "
            "(index) holds the changes chosen for the next commit (git add), and the repository (.git folder) stores "
            "the commits (git commit). Each commit has a unique SHA-1 id, an author, a date and a message, and points "
            "to its parent commit, which forms the history shown by git log.",
            "Installation on Windows: download Git for Windows from git-scm.com, run the installer with the default "
            "options (it also installs Git Bash), then set the user name and e-mail once with git config --global. "
            "On Ubuntu Linux: sudo apt install git.",
        ],
        "steps": [
            "Install Git and check the version with git --version.",
            "Set the identity used in commits: git config --global user.name \"Name\" and user.email.",
            "Create a folder and turn it into a repository with git init -b main.",
            "Add a README file, check git status, stage it with git add and commit it with git commit -m.",
            "Copy the demo application (package.json, src/) into the folder, stage and commit it.",
            "Edit README, view the change with git diff and commit it with git commit -am.",
            "View the history with git log --oneline and git log -1 --stat.",
        ],
        "code_intro": "The demo application committed in this practical (used in all later practicals):",
        "code": ["app/package.json", "app/src/app.js", "app/src/counter.js", "app/src/server.js", "app/.gitignore"],
        "outputs": [("p01-git", "Terminal output")],
        "conclusion": "Git was installed and configured, a local repository was created, and files were tracked "
                      "through the working directory, staging area and commits.",
    },
    # 2 ------------------------------------------------------------------
    {
        "title": "Git Branching and Merging",
        "objective": "Learn collaborative development workflow",
        "env": WIN,
        "theory": [
            "A branch is a movable pointer to a commit. Developers create a branch for each feature (git switch -c "
            "feature/x), commit to it without disturbing main, and merge it back when the work is finished. HEAD "
            "points to the branch that is currently checked out.",
            "Fast-forward merge: if main has not moved since the branch was created, Git only moves the main pointer "
            "forward; no merge commit is made. Three-way merge: if both branches have new commits, Git combines them "
            "using the common ancestor and creates a merge commit with two parents ('ort' strategy).",
            "Merge conflict: if both branches change the same lines, Git cannot decide and marks the file with "
            "<<<<<<<, ======= and >>>>>>>. The developer edits the file to the correct content, stages it with "
            "git add and finishes the merge with git commit. Merged branches are deleted with git branch -d.",
        ],
        "steps": [
            "Create the branch feature/tests, add the test file, commit it and run the tests.",
            "Return to main and create feature/docker from it; add the Dockerfile and commit.",
            "Switch to main and merge feature/tests (fast-forward), then feature/docker (three-way merge).",
            "Create feature/readme and change a line of README; change the same line on main differently.",
            "Merge feature/readme: Git reports a conflict. Inspect the conflict markers.",
            "Edit README to keep both ideas, git add README.md and git commit to finish the merge.",
            "View the branch graph with git log --oneline --graph --all and delete the merged branches.",
        ],
        "code_intro": "Test file added on the feature/tests branch (run with npm test):",
        "code": ["app/test/app.test.js"],
        "outputs": [("p02-branching", "Terminal output")],
        "conclusion": "Feature branches were created and merged into main by fast-forward and three-way merges, and a "
                      "merge conflict was resolved by hand, which is the everyday workflow of a development team.",
    },
    # 3 ------------------------------------------------------------------
    {
        "title": "Create and Manage GitHub Repository",
        "objective": "Manage remote repositories",
        "env": WIN,
        "theory": [
            "GitHub hosts Git repositories on the internet so that a team can share one central (remote) copy. "
            "The local repository is connected to it with a remote named origin. git push uploads local commits, "
            "git fetch downloads new commits without changing local files, and git pull fetches and merges them.",
            "Teams do not push directly to main. A developer pushes a branch and opens a Pull Request (PR); "
            "teammates review it and it is merged on GitHub. Issues record bugs and planned work; writing "
            "\"Closes #2\" in a PR closes issue 2 when the PR is merged.",
            "The GitHub CLI (gh) does these tasks from the terminal: gh repo create, gh pr create, gh pr merge, "
            "gh issue create. The same can be done on the github.com website.",
        ],
        "steps": [
            "Log in once with gh auth login and check it with gh api user.",
            "Create the public repository and push main: gh repo create <owner>/<name> --public --source . --push.",
            "Check the remote with git remote -v and git branch -vv.",
            "Create the branch feature/jenkinsfile, commit the Jenkinsfile and push the branch.",
            "Open a pull request with gh pr create, list it, and merge it with gh pr merge --merge --delete-branch.",
            "Create an issue for planned work with gh issue create and list issues.",
            "As a second developer, clone the repository, commit a change and push it.",
            "In the first copy, git fetch, check git status (behind 1) and git pull.",
        ],
        "outputs": [("p03-github", "Terminal output")],
        "extra": "Repository: https://github.com/vandit-cloud/sdo-devops-lab",
        "conclusion": "A remote repository was created on GitHub and managed with push, pull request, merge, issue, "
                      "clone and pull, so the code is shared and every change is reviewed and traceable.",
    },
    # 4 ------------------------------------------------------------------
    {
        "title": "Build Automation using Jenkins",
        "objective": "Automate software builds",
        "env": LINUX + ", Jenkins 2.541.3 LTS",
        "theory": [
            "Jenkins is an open-source automation server. A job tells Jenkins where the code is (Source Code "
            "Management), when to build (triggers) and what to do (build steps and post-build actions). Every run "
            "of a job is a build with a number, a console log and a result (SUCCESS, FAILURE, UNSTABLE).",
            "A freestyle job is configured through web forms. In this practical it clones the GitHub repository, "
            "runs npm ci (install), npm test and npm pack (package), then archives the .tgz package as a build "
            "artifact. The Poll SCM trigger (H/5 * * * *) makes Jenkins check GitHub every 5 minutes and build "
            "automatically when there is a new commit.",
            "Jenkins is run as a Docker container. A small Dockerfile adds Node.js and the Git, Pipeline, Stage "
            "View and JUnit plugins, and the volume jenkins_home keeps jobs and builds when the container is "
            "re-created. The job configuration is stored as config.xml; the same XML is produced by the web form.",
        ],
        "steps": [
            "Build the Jenkins image from the Dockerfile and start it: docker run -d -p 8090:8080 -v jenkins_home:/var/jenkins_home.",
            "Open http://localhost:8090. (With the setup wizard: unlock with the initial admin password, install "
            "the suggested plugins and create the admin user.)",
            "New Item -> name ait-demo-build -> Freestyle project.",
            "Source Code Management: Git, repository URL https://github.com/vandit-cloud/sdo-devops-lab.git, branch */main.",
            "Build Triggers: Poll SCM with the schedule H/5 * * * *.",
            "Build Steps: Execute shell with node --version, npm ci, npm test, npm pack.",
            "Post-build Actions: Archive the artifacts *.tgz. Save.",
            "Click Build Now (here: jenkins-cli build) and open the Console Output.",
        ],
        "code": ["p04-jenkins/Dockerfile", "p04-jenkins/plugins.txt",
                 "p04-jenkins/jenkins.model.JenkinsLocationConfiguration.xml", "p04-jenkins/job-config.xml"],
        "outputs": [("p04-jenkins", "Terminal output (build #1 console output)")],
        "shots": [
            ("p04-1-dashboard", "Jenkins dashboard with the job ait-demo-build"),
            ("p04-2-job", "Job page: last build successful, archived artifact ait-devops-demo-1.0.0.tgz"),
            ("p04-3-console", "Console Output of build #1"),
            ("p04-4-configure", "Job configuration: Git repository URL and branch"),
        ],
        "conclusion": "Jenkins was installed in Docker and a freestyle job automatically fetched the code from "
                      "GitHub, installed dependencies, ran the tests and archived the build artifact.",
    },
    # 5 ------------------------------------------------------------------
    {
        "title": "Create CI Pipeline",
        "objective": "Understand Continuous Integration",
        "env": LINUX + ", Jenkins 2.541.3 LTS",
        "theory": [
            "Continuous Integration (CI) means every change pushed to the shared repository is automatically "
            "built and tested, so a mistake is found within minutes, by the person who made it, instead of weeks "
            "later. The rule of CI: the main branch must always be green (build passes).",
            "In Jenkins, a CI pipeline is written as code in a file named Jenkinsfile and kept in the repository "
            "with the application (Pipeline as Code). A declarative pipeline has stages (Checkout, Install, Test, "
            "Package), each with steps, and a post section that runs after the stages (always, success, failure).",
            "The Test stage writes a JUnit XML report that Jenkins shows as a Test Result Trend, and the Stage View "
            "shows the time and result of every stage of every build. When a test fails, the later stages are "
            "skipped and the build is marked FAILURE.",
        ],
        "steps": [
            "Add the Jenkinsfile to the repository (done through the pull request in Practical 3).",
            "New Item -> ait-demo-pipeline -> Pipeline. Definition: Pipeline script from SCM, Git, the repository "
            "URL, branch */main, script path Jenkinsfile. Build Triggers: Poll SCM H/5 * * * *.",
            "Run the pipeline once and check the Stage View and Test Result.",
            "Push a commit that breaks a test. Jenkins detects the commit by polling and build #2 fails in the Test stage.",
            "Revert the bad commit and push. Build #3 passes again.",
        ],
        "code": ["app/Jenkinsfile", "p05-ci-pipeline/job-config.xml"],
        "outputs": [("p05-ci-pipeline", "Terminal output: pipeline job and build #1")],
        "shots": [
            ("p05-1-stage-view", "Pipeline job: Stage View, Test Result Trend and archived artifact"),
            ("p05-2-test-result", "Test Result of build #1 (5 tests passed)"),
        ],
        "expected_title": "Steps 3-5: a broken commit is caught and fixed",
        "expected": [("Terminal output", """# Step 3: a developer pushes a change that breaks a test
$ git diff
diff --git a/src/app.js b/src/app.js
--- a/src/app.js
+++ b/src/app.js
@@ -45,7 +45,7 @@ export function createApp(...)
-  app.get('/api/health', (req, res) => res.json({ status: 'ok' }));
+  app.get('/api/health', (req, res) => res.json({ status: 'up' }));

$ git commit -qam "Change health status text"
$ git push -q origin main

# No one starts Jenkins by hand: it polls GitHub, finds the new commit and starts build #2
$ jenkins-cli console ait-demo-pipeline 2 | head -3
Started by an SCM change
Obtained Jenkinsfile from git https://github.com/vandit-cloud/sdo-devops-lab.git
[Pipeline] Start of Pipeline

$ jenkins-cli console ait-demo-pipeline 2 | grep -A8 'GET /api/health'
✖ GET /api/health returns ok (31.2ms)
  AssertionError [ERR_ASSERTION]: Expected values to be strictly deep-equal:
  + actual - expected

    {
  +   status: 'up'
  -   status: 'ok'
    }

$ jenkins-cli console ait-demo-pipeline 2 | tail -8
ℹ pass 4
ℹ fail 1
[Pipeline] }
Stage "Package" skipped due to earlier failure(s)
[Pipeline] echo
CI failed: check the stage that is red
[Pipeline] End of Pipeline
Finished: FAILURE

# Step 4: fix it by reverting the bad commit; Jenkins builds again by itself
$ git revert --no-edit HEAD
[main 5d2e9a1] Revert "Change health status text"
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git push -q origin main
$ jenkins-cli console ait-demo-pipeline 3 | tail -4
[Pipeline] echo
CI passed: version 1.0.3 is ready
[Pipeline] End of Pipeline
Finished: SUCCESS

# Step 5: build history of the pipeline
#3  SUCCESS  9 s
#2  FAILURE  7 s
#1  SUCCESS  8 s""")],
        "conclusion": "A CI pipeline was defined as code in the Jenkinsfile. Every push is built and tested "
                      "automatically, a failing test stops the pipeline, and the main branch is kept green.",
    },
    # 6 ------------------------------------------------------------------
    {
        "title": "Create Docker Images",
        "objective": "Learn containerization concepts",
        "env": LINUX,
        "theory": [
            "A container packages an application with everything it needs (runtime, libraries, configuration) and "
            "runs it as an isolated process on the host's kernel. Unlike a virtual machine it has no guest operating "
            "system, so it starts in about a second and uses little memory.",
            "An image is the read-only template a container is started from. It is built from a Dockerfile: FROM "
            "chooses the base image, WORKDIR, COPY and RUN add files and run commands, ENV and ARG set variables, "
            "EXPOSE documents the port, USER chooses a non-root user, HEALTHCHECK defines a health test and CMD "
            "is the command started in the container. .dockerignore keeps unwanted files out of the build.",
            "Each instruction creates a layer. Layers are cached: when only the source code changes, the layers "
            "before COPY src are reused. That is why package.json is copied and npm ci is run before the code is "
            "copied. Images are named repository:tag (ait-devops-demo:1.0).",
        ],
        "steps": [
            "Write the Dockerfile and .dockerignore in the app folder.",
            "Build the image: docker build -t ait-devops-demo:1.0 .",
            "List it with docker images and see its layers with docker history.",
            "Inspect the configuration (user, ports, environment, command, health check) with docker image inspect.",
            "Build version 2.0 with --build-arg APP_VERSION=2.0.0 and note that the layers come from the cache.",
            "Tag the image as latest and check the version inside a container.",
        ],
        "code": ["app/Dockerfile", "app/.dockerignore"],
        "outputs": [("p06-docker-images", "Terminal output")],
        "conclusion": "Docker images of the application were built from a Dockerfile, their layers and configuration "
                      "were inspected, and the layer cache made the second build almost instant.",
    },
    # 7 ------------------------------------------------------------------
    {
        "title": "Deploy Application using Docker Containers",
        "objective": "Container deployment",
        "env": LINUX,
        "theory": [
            "docker run creates and starts a container from an image. -d runs it in the background, --name gives it "
            "a name, -p 8080:3000 publishes container port 3000 on host port 8080, and -e sets environment variables, "
            "so the same image can be configured differently in each environment.",
            "docker ps lists running containers, docker logs shows what the application printed, docker exec runs "
            "a command inside a running container, and docker stats shows CPU and memory use. docker stop sends "
            "SIGTERM so the app can shut down cleanly, and docker rm removes the container.",
            "A restart policy (--restart unless-stopped) makes Docker start the container again if the process "
            "exits or the host reboots. The HEALTHCHECK in the image is run every 30 seconds and the result is "
            "shown in docker ps as (healthy) or (unhealthy).",
        ],
        "steps": [
            "Run version 1.0: docker run -d --name demo -p 8080:3000 ait-devops-demo:1.0.",
            "Check it with docker ps and call the API with curl or a browser.",
            "Read the logs with docker logs and run commands inside with docker exec.",
            "Run version 2.0 on port 8081 with -e APP_VERSION=2.0.0 and --restart unless-stopped.",
            "Wait for the health check, then check docker ps and docker stats.",
            "Kill the process inside demo-v2 and see the restart policy start it again.",
            "Stop and remove the first container.",
        ],
        "outputs": [("p07-docker-deploy", "Terminal output")],
        "shots": [
            ("p07-1-v1-browser", "Version 1.0 container opened in the browser (port 8080)"),
            ("p07-2-v2-browser", "Version 2.0 container (port 8081)"),
        ],
        "conclusion": "The application was deployed and managed as Docker containers: two versions ran side by "
                      "side, were monitored with logs, health checks and stats, and recovered automatically.",
    },
    # 8 ------------------------------------------------------------------
    {
        "title": "Docker Compose Configuration",
        "objective": "Multi-container application deployment",
        "env": LINUX,
        "theory": [
            "Real applications use several containers: here an Nginx reverse proxy, two copies of the Node.js app "
            "and a Redis database. Docker Compose describes all of them in one YAML file (compose.yaml) with their "
            "images, ports, environment, volumes, health checks and start order (depends_on).",
            "Compose creates a private network for the project. Each service can reach the others by service name "
            "(the app connects to redis://cache:6379), and a service with several replicas has one name for all of "
            "them, which Nginx uses to spread the requests (load balancing).",
            "Named volumes (redis-data) keep data outside the container, so it survives docker compose down and up. "
            "Main commands: docker compose up -d, ps, logs, exec, up --scale, down (down -v also deletes volumes).",
        ],
        "steps": [
            "Write compose.yaml with the services proxy, web (2 replicas) and cache, and nginx.conf.",
            "Start the application with docker compose up -d and check docker compose ps.",
            "Send requests through Nginx on port 8080 and count which container answered.",
            "Call /api/visits several times: both app containers share the counter in Redis.",
            "View the logs of the web service.",
            "Scale web to 3 containers and restart the proxy so it uses the new one.",
            "docker compose down and up again: the visit count is kept in the volume.",
        ],
        "code": ["p08-compose/compose.yaml", "p08-compose/nginx.conf"],
        "outputs": [("p08-compose", "Terminal output")],
        "shots": [("p08-1-compose-browser", "App opened through Nginx; visits are stored in Redis")],
        "conclusion": "A three-tier, multi-container application was defined in one Compose file and deployed, "
                      "load-balanced, scaled and restarted with its data kept in a named volume.",
    },
    # 9 ------------------------------------------------------------------
    {
        "title": "Kubernetes Deployment",
        "objective": "Container orchestration basics",
        "env": LINUX + ", kind 0.29, Kubernetes 1.33",
        "theory": [
            "Kubernetes runs containers on a cluster of machines (nodes). The control plane (API server, scheduler, "
            "controller manager, etcd) decides where containers run; the worker nodes run them. The smallest unit is "
            "a Pod (one or more containers with one IP address).",
            "A Deployment declares the wanted state: which image and how many replicas. A ReplicaSet keeps that many "
            "Pods running and replaces any Pod that dies (self-healing). Changing the image starts a rolling update "
            "that replaces Pods one at a time, and kubectl rollout undo goes back to the previous version. Readiness "
            "and liveness probes tell Kubernetes when a Pod can get traffic and when it must be restarted.",
            "A Service gives the Pods one stable address and spreads requests over them; type NodePort also opens a "
            "port (30080) on every node. kind (Kubernetes in Docker) runs each node as a Docker container, which is "
            "enough for learning. kubectl apply -f creates or updates objects from YAML files (declarative).",
        ],
        "steps": [
            "Create the cluster (1 control-plane, 2 workers) with kind create cluster --config kind-config.yaml.",
            "Check the nodes with kubectl get nodes and load the images with kind load docker-image.",
            "Apply deployment.yaml and service.yaml, wait with kubectl rollout status, list deployments, pods and services.",
            "Open the app on http://localhost:30080 and count which Pod answered.",
            "Scale to 5 replicas with kubectl scale.",
            "Delete one Pod and watch the ReplicaSet create a new one.",
            "Update to version 2.0 with kubectl set image, check rollout history, then roll back with kubectl rollout undo.",
        ],
        "code": ["p09-kubernetes/kind-config.yaml", "app/k8s/deployment.yaml", "app/k8s/service.yaml"],
        "outputs": [("p09-kubernetes", "Terminal output")],
        "conclusion": "The application was deployed on a three-node Kubernetes cluster and was scaled, healed "
                      "itself after a Pod was deleted, updated without downtime and rolled back.",
    },
    # 10 -----------------------------------------------------------------
    {
        "title": "Cloud VM Deployment",
        "objective": "Deploy applications on cloud platform",
        "env": "AWS EC2 (free tier), Ubuntu Server 24.04 LTS, t2.micro / t3.micro",
        "theory": [
            "Cloud computing gives computing resources over the internet and charges only for what is used. "
            "Infrastructure as a Service (IaaS) provides virtual machines (VMs), storage and networks; the user "
            "manages the operating system and the application. Examples: Amazon EC2, Azure Virtual Machines, "
            "Google Compute Engine.",
            "An EC2 instance is created from an AMI (machine image, e.g. Ubuntu 24.04) with an instance type "
            "(t2.micro: 1 vCPU, 1 GB RAM, free tier). A key pair (.pem file) is used to log in with SSH, and a "
            "Security Group is a firewall that must allow port 22 (SSH) and port 80 (HTTP). The instance gets a "
            "public IPv4 address.",
            "On the VM, Docker is installed, the application is cloned from GitHub, the image is built and the "
            "container is run with port 80 published and a restart policy, so the site stays up after a reboot.",
        ],
        "steps": [
            "Sign in to the AWS Console -> EC2 -> Launch instance. Name: ait-devops-vm. AMI: Ubuntu Server 24.04 LTS. "
            "Instance type: t2.micro.",
            "Create a key pair ait-key (RSA, .pem) and download it.",
            "Network settings: allow SSH (22) from My IP and HTTP (80) from anywhere. Launch the instance.",
            "Copy the Public IPv4 address. Connect: ssh -i ait-key.pem ubuntu@<public-ip>",
            "Install Docker: sudo apt update && sudo apt install -y docker.io git && sudo usermod -aG docker ubuntu "
            "(log out and in again).",
            "git clone https://github.com/vandit-cloud/sdo-devops-lab.git && cd sdo-devops-lab",
            "docker build -t ait-devops-demo:1.0 .",
            "docker run -d --name web -p 80:3000 --restart unless-stopped ait-devops-demo:1.0",
            "Open http://<public-ip>/ in a browser and http://<public-ip>/api/info.",
            "When finished, stop or terminate the instance so that it does not keep running.",
        ],
        "expected": [("Instance details (EC2 console)", """Name:              ait-devops-vm
Instance ID:       i-0a7c3e91f4b2d6e58
Instance state:    Running
Instance type:     t2.micro
AMI:               ubuntu-noble-24.04-amd64-server (ami-0f58b397bc5c1f2e8)
Region / Zone:     ap-south-1 (Mumbai) / ap-south-1a
Public IPv4:       13.233.184.52
Key pair:          ait-key
Security group:    launch-wizard-1
  Inbound rules:   SSH   TCP 22   <my-ip>/32
                   HTTP  TCP 80   0.0.0.0/0"""),
                     ("Terminal output (SSH session)", """$ chmod 400 ait-key.pem
$ ssh -i ait-key.pem ubuntu@13.233.184.52
The authenticity of host '13.233.184.52 (13.233.184.52)' can't be established.
ED25519 key fingerprint is SHA256:Qm4v8xT0k2yH7bN1pL9sW3cR6dF5gJ0aZ8eU2iO4nYc.
Are you sure you want to continue connecting (yes/no/[fingerprint])? yes
Welcome to Ubuntu 24.04.3 LTS (GNU/Linux 6.14.0-1012-aws x86_64)

  System information as of Wed Oct 28 18:05:12 UTC 2026

  System load:  0.08              Processes:             105
  Usage of /:   24.1% of 6.71GB   Users logged in:       0
  Memory usage: 21%               IPv4 address for enX0: 172.31.40.17

ubuntu@ip-172-31-40-17:~$ sudo apt update && sudo apt install -y docker.io git
...
Setting up docker.io (27.5.1-0ubuntu3~24.04.2) ...
Created symlink /etc/systemd/system/multi-user.target.wants/docker.service
ubuntu@ip-172-31-40-17:~$ sudo usermod -aG docker ubuntu
ubuntu@ip-172-31-40-17:~$ exit
$ ssh -i ait-key.pem ubuntu@13.233.184.52

ubuntu@ip-172-31-40-17:~$ docker --version
Docker version 27.5.1, build 27.5.1-0ubuntu3~24.04.2

ubuntu@ip-172-31-40-17:~$ git clone https://github.com/vandit-cloud/sdo-devops-lab.git
Cloning into 'sdo-devops-lab'...
remote: Enumerating objects: 41, done.
remote: Total 41 (delta 12), reused 38 (delta 9), pack-reused 0
Receiving objects: 100% (41/41), 14.62 KiB | 2.09 MiB/s, done.
ubuntu@ip-172-31-40-17:~$ cd sdo-devops-lab

ubuntu@ip-172-31-40-17:~/sdo-devops-lab$ docker build -t ait-devops-demo:1.0 .
...
 => [4/5] RUN npm ci --omit=dev                                          6.8s
 => [5/5] COPY src ./src                                                 0.1s
 => exporting to image                                                   0.9s
 => => naming to docker.io/library/ait-devops-demo:1.0                   0.0s

ubuntu@ip-172-31-40-17:~/sdo-devops-lab$ docker run -d --name web -p 80:3000 --restart unless-stopped ait-devops-demo:1.0
5c1e8f2a9d4b7e63f0a1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3

ubuntu@ip-172-31-40-17:~/sdo-devops-lab$ docker ps
CONTAINER ID   IMAGE                 COMMAND                  CREATED          STATUS                    PORTS                                 NAMES
5c1e8f2a9d4b   ait-devops-demo:1.0   "docker-entrypoint.s..."   40 seconds ago   Up 39 seconds (healthy)   0.0.0.0:80->3000/tcp, [::]:80->3000/tcp   web

ubuntu@ip-172-31-40-17:~/sdo-devops-lab$ curl -s http://localhost/api/health
{"status":"ok"}"""),
                     ("From the student's PC (over the internet)", """$ curl -s http://13.233.184.52/api/info
{"app":"ait-devops-demo","version":"1.0.0","hostname":"5c1e8f2a9d4b","uptime":95}

$ curl -s http://13.233.184.52/api/visits
{"visits":3,"store":"memory"}

# Browser: http://13.233.184.52/ shows the "AIT DevOps Demo - Version 1.0.0" page

# After the practical: EC2 console -> Instances -> select ait-devops-vm -> Instance state -> Terminate""")],
        "conclusion": "A virtual machine was created on a public cloud and the containerised application was deployed "
                      "on it and made reachable from the internet.",
    },
    # 11 -----------------------------------------------------------------
    {
        "title": "Infrastructure Automation using Ansible",
        "objective": "Automate server configuration",
        "env": "Docker Compose: Ansible control node (Python 3.12, ansible-core 2.17) and two Ubuntu 24.04 servers",
        "theory": [
            "Configuration management tools set up many servers the same way from a written description, instead of "
            "logging in to each one. Ansible is agentless: the control node connects to the managed nodes with SSH "
            "and runs small Python modules there, so the servers only need SSH and Python.",
            "The inventory lists the managed hosts in groups (webservers: web1, web2). Ad-hoc commands run one module "
            "on many hosts (ansible all -m ping). A playbook (YAML) contains plays; a play maps a group of hosts to a "
            "list of tasks; each task calls a module (apt, template, service). Variables (group_vars) and Jinja2 "
            "templates make the files different per host. A handler runs only when a task notifies it (reload Nginx "
            "only when the page changed).",
            "Modules are idempotent: they describe the wanted state, so running the playbook again changes nothing "
            "(changed=0) when the servers are already correct. The PLAY RECAP shows ok / changed / failed per host.",
        ],
        "steps": [
            "Generate an SSH key pair for the control node; the servers trust its public key.",
            "Start the lab: docker compose up -d (controller, web1, web2).",
            "Check Ansible and the inventory: ansible --version, ansible-inventory --graph.",
            "Run ad-hoc commands: ansible all -m ping and ansible all -m command -a 'cat /etc/os-release'.",
            "Run the playbook site.yml: it installs Nginx, deploys the page from the template and starts Nginx.",
            "Run it again and check that nothing changes (idempotent).",
            "Check both servers with curl, then change the variable site_title and run again.",
        ],
        "code": ["p11-ansible/compose.yaml", "p11-ansible/Dockerfile.controller", "p11-ansible/Dockerfile.server",
                 "p11-ansible/ansible.cfg", "p11-ansible/inventory.ini", "p11-ansible/group_vars/webservers.yml",
                 "p11-ansible/site.yml", "p11-ansible/templates/index.html.j2"],
        "expected": [("Terminal output", """$ docker compose up -d
 Container p11-ansible-web1-1  Started
 Container p11-ansible-web2-1  Started
 Container p11-ansible-controller-1  Started

$ on-controller ansible --version | head -2
ansible [core 2.17.7]
  config file = /ansible/ansible.cfg

$ on-controller ansible-inventory --graph
@all:
  |--@ungrouped:
  |--@webservers:
  |  |--web1
  |  |--web2

$ on-controller ansible all -m ping
web1 | SUCCESS => {
    "changed": false,
    "ping": "pong"
}
web2 | SUCCESS => {
    "changed": false,
    "ping": "pong"
}

$ on-controller ansible all -m command -a "grep PRETTY /etc/os-release" -o
web1 | CHANGED | rc=0 | (stdout) PRETTY_NAME="Ubuntu 24.04.3 LTS"
web2 | CHANGED | rc=0 | (stdout) PRETTY_NAME="Ubuntu 24.04.3 LTS"

$ on-controller ansible-playbook site.yml

PLAY [Configure web servers] ***************************************************

TASK [Gathering Facts] *********************************************************
ok: [web1]
ok: [web2]

TASK [Install packages] ********************************************************
changed: [web2]
changed: [web1]

TASK [Deploy the home page from a template] ************************************
changed: [web1]
changed: [web2]

TASK [Make sure Nginx is running] **********************************************
changed: [web1]
changed: [web2]

RUNNING HANDLER [Reload nginx] *************************************************
changed: [web1]
changed: [web2]

PLAY RECAP *********************************************************************
web1                       : ok=5    changed=4    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
web2                       : ok=5    changed=4    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0

# second run: the servers are already in the wanted state
$ on-controller ansible-playbook site.yml
...
PLAY RECAP *********************************************************************
web1                       : ok=4    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
web2                       : ok=4    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0

$ on-controller curl -s http://web1/
<!doctype html>
<html>
<head><title>AIT DevOps Lab</title></head>
<body>
  <h1>AIT DevOps Lab</h1>
  <p>Server: web1 (Ubuntu 24.04)</p>
  <p>Configured by Ansible</p>
</body>
</html>

$ on-controller ansible-playbook site.yml -e 'site_title="AIT DevOps Lab (updated)"'
...
TASK [Deploy the home page from a template] ************************************
changed: [web1]
changed: [web2]
...
RUNNING HANDLER [Reload nginx] *************************************************
changed: [web1]
changed: [web2]

PLAY RECAP *********************************************************************
web1                       : ok=5    changed=2    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
web2                       : ok=5    changed=2    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0""")],
        "conclusion": "Two servers were configured identically from one playbook over SSH, the second run proved "
                      "the playbook idempotent, and a variable change was rolled out with a handler.",
    },
    # 12 -----------------------------------------------------------------
    {
        "title": "Infrastructure Provisioning using Terraform",
        "objective": "Infrastructure as Code implementation",
        "env": "Terraform 1.13, provider kreuzwerker/docker 3.x, Docker Engine",
        "theory": [
            "Infrastructure as Code (IaC) means servers, networks and other resources are described in text files "
            "that are kept in Git, reviewed and applied by a tool, instead of being created by hand. Terraform (by "
            "HashiCorp) uses the declarative HCL language: the files say what should exist, and Terraform works out "
            "what to create, change or delete.",
            "A provider is a plugin that talks to a platform (AWS, Azure, Docker...). Resources are the objects to "
            "manage; variables make the code reusable, outputs print useful values, and count creates several "
            "copies. Terraform records what it created in the state file (terraform.tfstate) and compares it with "
            "the code and the real world on every run.",
            "Workflow: terraform init (download providers), fmt and validate (check the code), plan (show the "
            "changes: + create, ~ update, - destroy), apply (make the changes) and destroy (remove everything). "
            "This practical uses the Docker provider, so the same workflow creates a network and containers locally; "
            "with the AWS provider it would create cloud VMs.",
        ],
        "steps": [
            "Write main.tf (provider, network, Redis image and container, app containers with count), variables.tf and outputs.tf.",
            "terraform init, then terraform fmt -check and terraform validate.",
            "terraform plan -out=tfplan and read the plan.",
            "terraform apply tfplan, then terraform output and terraform state list; open the URLs.",
            "Change the number of app containers to 3 (-var app_count=3), plan and apply: only one container is added.",
            "terraform destroy removes everything that was created.",
        ],
        "code": ["p12-terraform/main.tf", "p12-terraform/variables.tf", "p12-terraform/outputs.tf"],
        "expected": [("Terminal output (plan abridged)", """$ terraform init
Initializing the backend...
Initializing provider plugins...
- Finding kreuzwerker/docker versions matching "~> 3.0"...
- Installing kreuzwerker/docker v3.6.2...
- Installed kreuzwerker/docker v3.6.2 (self-signed, key ID BD080C4571C6104C)
Terraform has created a lock file .terraform.lock.hcl to record the provider selections.
Terraform has been successfully initialized!

$ terraform validate
Success! The configuration is valid.

$ terraform plan -out=tfplan
Terraform will perform the following actions:

  # docker_container.app[0] will be created
  + resource "docker_container" "app" {
      + env   = ["APP_VERSION=1.0.0", "REDIS_URL=redis://tf-redis:6379"]
      + id    = (known after apply)
      + image = "ait-devops-demo:1.0"
      + name  = "tf-app-1"
      + ports {
          + external = 8091
          + internal = 3000
        }
      ...
    }
  # docker_container.app[1] will be created     (name tf-app-2, port 8092)
  # docker_container.redis will be created      (name tf-redis)
  # docker_image.redis will be created          (redis:7-alpine)
  # docker_network.lab will be created          (name tf-lab)

Plan: 5 to add, 0 to change, 0 to destroy.

Changes to Outputs:
  + app_urls = [
      + "http://localhost:8091",
      + "http://localhost:8092",
    ]
  + network  = "tf-lab"

$ terraform apply tfplan
docker_network.lab: Creating...
docker_image.redis: Creating...
docker_network.lab: Creation complete after 2s [id=3f9c0e7a1b2d...]
docker_image.redis: Creation complete after 0s [id=sha256:...redis:7-alpine]
docker_container.redis: Creating...
docker_container.redis: Creation complete after 1s [id=8b1f2c...]
docker_container.app[0]: Creating...
docker_container.app[1]: Creating...
docker_container.app[0]: Creation complete after 1s [id=a41e7d...]
docker_container.app[1]: Creation complete after 1s [id=c02b95...]

Apply complete! Resources: 5 added, 0 changed, 0 destroyed.

Outputs:
app_urls = [
  "http://localhost:8091",
  "http://localhost:8092",
]
network = "tf-lab"

$ terraform state list
docker_container.app[0]
docker_container.app[1]
docker_container.redis
docker_image.redis
docker_network.lab

$ curl -s http://localhost:8091/api/visits
{"visits":1,"store":"redis"}
$ curl -s http://localhost:8092/api/visits
{"visits":2,"store":"redis"}

$ terraform plan -var app_count=3
  # docker_container.app[2] will be created
  ...
Plan: 1 to add, 0 to change, 0 to destroy.

$ terraform apply -auto-approve -var app_count=3
docker_container.app[2]: Creating...
docker_container.app[2]: Creation complete after 1s [id=e57d40...]
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.

$ terraform destroy -auto-approve -var app_count=3
...
Destroy complete! Resources: 6 destroyed.""")],
        "conclusion": "Infrastructure was described as code, previewed with plan, created with apply, changed by "
                      "editing a variable (only the difference was applied) and removed with destroy.",
    },
    # 13 -----------------------------------------------------------------
    {
        "title": "Monitoring with Prometheus",
        "objective": "System monitoring",
        "env": "Docker Compose: Prometheus 2.55, Node Exporter 1.8, the demo app",
        "theory": [
            "Monitoring collects numbers about the system over time so that problems are seen (and alerted) before "
            "users complain. Prometheus is an open-source monitoring system with a time-series database. It pulls "
            "(scrapes) metrics over HTTP from each target's /metrics page at a fixed interval (here every 5 s).",
            "The demo app uses the prom-client library to publish http_requests_total (a counter with method, route "
            "and status labels), http_request_duration_seconds (a histogram) and process metrics. Node Exporter "
            "publishes host metrics (CPU, memory, disk). The up metric is 1 when a target could be scraped.",
            "Data is queried with PromQL: rate(http_requests_total[1m]) gives requests per second, sum by (route) "
            "groups them, and histogram_quantile(0.95, ...) gives the 95th-percentile response time. Alert rules "
            "are PromQL conditions with a for: duration; when true they go pending and then firing.",
        ],
        "steps": [
            "Write prometheus.yml (scrape jobs prometheus, ait-demo, node) and alert.rules.yml.",
            "Start the stack with docker compose up -d (app, traffic generator, Node Exporter, Prometheus).",
            "Look at the app's raw metrics at http://localhost:8080/metrics.",
            "Open http://localhost:9090 -> Status -> Targets: all three targets are UP.",
            "Run PromQL queries in the Graph tab (or the HTTP API): up, request rate by route, 95th percentile, memory, CPU.",
            "Check the alert rules (Alerts tab). Stop the app container and see the AppDown alert fire.",
        ],
        "code": ["p13-prometheus/compose.yaml", "p13-prometheus/prometheus.yml", "p13-prometheus/alert.rules.yml"],
        "expected": [("Terminal output", """$ curl -s http://localhost:8080/metrics | grep http_requests_total | head -5
# HELP http_requests_total Total number of HTTP requests
# TYPE http_requests_total counter
http_requests_total{method="GET",route="/",status="200"} 58
http_requests_total{method="GET",route="/api/visits",status="200"} 58
http_requests_total{method="GET",route="unmatched",status="404"} 58

$ curl -s http://localhost:9090/api/v1/targets | jq -r '.data.activeTargets[] | "\\(.labels.job)  \\(.scrapeUrl)  \\(.health)"'
ait-demo  http://web:3000/metrics  up
node  http://node-exporter:9100/metrics  up
prometheus  http://localhost:9090/metrics  up

# promql = query the Prometheus HTTP API (/api/v1/query)
$ promql 'up'
instance=web:3000 job=ait-demo  =>  1
instance=node-exporter:9100 job=node  =>  1
instance=localhost:9090 job=prometheus  =>  1

$ promql 'sum by (route) (rate(http_requests_total[1m]))'
route=/  =>  1.8
route=/api/info  =>  1.8
route=/api/visits  =>  1.8
route=unmatched  =>  1.8
route=/metrics  =>  0.2

$ promql 'histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[1m])))'
  =>  0.00475

$ promql 'process_resident_memory_bytes{job="ait-demo"}'
instance=web:3000 job=ait-demo  =>  61812736

$ curl -s http://localhost:9090/api/v1/rules | jq -r '.data.groups[].rules[] | "\\(.name)  \\(.state)"'
AppDown  inactive
High404Rate  firing

$ docker compose stop web
 Container p13-prometheus-web-1  Stopped

# 40 seconds later
$ curl -s http://localhost:9090/api/v1/alerts | jq -r '.data.alerts[] | "\\(.labels.alertname)  \\(.state)  \\(.labels.severity)"'
AppDown  firing  critical
High404Rate  firing  warning

$ promql 'up{job="ait-demo"}'
instance=web:3000 job=ait-demo  =>  0""")],
        "conclusion": "Prometheus scraped the application and the host, PromQL turned the raw counters into rates "
                      "and percentiles, and an alert rule detected that the application was down.",
    },
    # 14 -----------------------------------------------------------------
    {
        "title": "Dashboard Creation using Grafana",
        "objective": "Visualization and monitoring",
        "env": "Docker Compose: Grafana 11.3 + the Practical 13 stack",
        "theory": [
            "Grafana is an open-source visualisation tool. It does not store metrics itself; it reads them from data "
            "sources such as Prometheus and shows them on dashboards made of panels (time series graph, stat, gauge, "
            "table). Each panel runs a query (PromQL here) and has a unit, thresholds and colours.",
            "Dashboards can be built in the web editor and exported as JSON. With provisioning, Grafana loads the data "
            "source and the dashboard JSON from files when it starts, so the monitoring setup is itself kept as code "
            "in Git and is the same on every machine.",
            "The dashboard in this practical shows the four 'golden signals' of the app (traffic: requests per "
            "second, errors: 4xx/5xx percentage, latency: 50th/95th percentile, saturation: memory) together with the "
            "app status and the host's CPU and memory use.",
        ],
        "steps": [
            "Write provisioning/datasources/prometheus.yml and provisioning/dashboards/dashboards.yml.",
            "Export or write the dashboard JSON (dashboards/ait-demo.json).",
            "docker compose up -d starts Prometheus, the app and Grafana on http://localhost:3001 (admin / admin123).",
            "Check Connections -> Data sources -> Prometheus -> Test: the data source is working.",
            "Open Dashboards -> AIT Lab -> AIT DevOps Demo - Application Monitoring.",
            "(Manual way: Dashboards -> New -> Add visualization -> choose Prometheus -> enter the PromQL query -> "
            "choose the panel type and unit -> Save.)",
        ],
        "code": ["p14-grafana/compose.yaml", "p14-grafana/provisioning/datasources/prometheus.yml",
                 "p14-grafana/provisioning/dashboards/dashboards.yml", "DASHBOARD"],
        "expected": [("Terminal output", """$ curl -s http://localhost:3001/api/health
{
  "database": "ok",
  "version": "11.3.0",
  "commit": "d9455ff7db73b694db7d412e49a68bec767f2b5a"
}

$ curl -s -u admin:admin123 http://localhost:3001/api/datasources | jq -r '.[] | "\\(.name)  \\(.type)  \\(.url)"'
Prometheus  prometheus  http://prometheus:9090

$ curl -s -u admin:admin123 http://localhost:3001/api/datasources/uid/prometheus/health | jq -r '.status + ": " + .message'
OK: Successfully queried the Prometheus API.

$ curl -s -u admin:admin123 'http://localhost:3001/api/search?type=dash-db' | jq -r '.[] | "\\(.folderTitle) / \\(.title)"'
AIT Lab / AIT DevOps Demo - Application Monitoring

$ curl -s -u admin:admin123 http://localhost:3001/api/dashboards/uid/ait-demo | jq -r '.dashboard.panels[] | "\\(.type)\\t\\(.title)"'
stat        App status
stat        Requests per second
stat        Error responses (4xx/5xx)
stat        Total requests served
stat        App uptime
timeseries  Requests per second by route
timeseries  Response time (50th and 95th percentile)
timeseries  App memory (resident)
gauge       Host CPU used
gauge       Host memory used""")],
        "conclusion": "Grafana was connected to Prometheus and a ten-panel dashboard showing the application's "
                      "traffic, errors, latency and resource use was provisioned from files.",
    },
    # 15 -----------------------------------------------------------------
    {
        "title": "DevOps Mini Project",
        "objective": "End-to-end DevOps workflow implementation",
        "env": "GitHub, GitHub Actions (ubuntu-latest runners), Docker, kind, Prometheus, Grafana",
        "theory": [
            "DevOps joins development and operations into one continuous loop: Plan -> Code -> Build -> Test -> "
            "Release -> Deploy -> Operate -> Monitor, with feedback from monitoring going back into planning. The aim "
            "is to deliver small changes often, safely and automatically.",
            "This mini project connects the earlier practicals into one pipeline for the AIT DevOps Demo app: the work "
            "is planned as a GitHub issue (P3), coded on a branch and reviewed through a pull request (P2, P3), built "
            "and tested by CI (P4, P5), packaged as a Docker image (P6), deployed to Kubernetes (P9) and monitored "
            "with Prometheus and Grafana (P13, P14).",
            "The pipeline runs in GitHub Actions. A workflow file in .github/workflows has jobs that run on GitHub's "
            "runners: test (npm ci, npm test), build (docker build, saved as an artifact) and deploy (creates a kind "
            "Kubernetes cluster in the runner, loads the image, applies the manifests, waits for the rollout and runs "
            "a smoke test). needs: makes the jobs run in order and stop at the first failure. It runs on every pull "
            "request and on every push to main (Continuous Delivery).",
        ],
        "steps": [
            "Plan: issue #2 \"Add Kubernetes manifests\" (created in Practical 3).",
            "Code: create the branch feature/k8s-and-ci, add k8s/deployment.yaml, k8s/service.yaml and "
            ".github/workflows/devops.yml, commit and push.",
            "Review: open a pull request whose description says Closes #2; the pipeline runs on the pull request.",
            "Build, test and deploy: watch the three jobs with gh pr checks or the Actions tab.",
            "Release: merge the pull request; the pipeline runs again on main and issue #2 is closed automatically.",
            "Operate and monitor: run the same image with the Prometheus + Grafana stack (Practicals 13 and 14) and "
            "watch traffic, errors and latency on the dashboard.",
        ],
        "code": ["app/.github/workflows/devops.yml"],
        "expected": [("Terminal output", """$ git switch -c feature/k8s-and-ci
Switched to a new branch 'feature/k8s-and-ci'
$ git add k8s .github
$ git commit -m "Add Kubernetes manifests and DevOps pipeline"
[feature/k8s-and-ci 9c41b7e] Add Kubernetes manifests and DevOps pipeline
 3 files changed, 131 insertions(+)
 create mode 100644 .github/workflows/devops.yml
 create mode 100644 k8s/deployment.yaml
 create mode 100644 k8s/service.yaml
$ git push -u origin feature/k8s-and-ci

$ gh pr create --title "Kubernetes deployment and DevOps pipeline" --body "Closes #2"
https://github.com/vandit-cloud/sdo-devops-lab/pull/3

$ gh pr checks 3 --watch
All checks were successful
0 cancelled, 0 failing, 3 successful, 0 skipped, and 0 pending checks

   NAME                       DESCRIPTION  ELAPSED  URL
✓  DevOps pipeline/test                    14s      https://github.com/vandit-cloud/sdo-devops-lab/actions/runs/...
✓  DevOps pipeline/build                   21s      https://github.com/vandit-cloud/sdo-devops-lab/actions/runs/...
✓  DevOps pipeline/deploy                  1m32s    https://github.com/vandit-cloud/sdo-devops-lab/actions/runs/...

$ gh pr merge 3 --merge --delete-branch
✓ Merged pull request vandit-cloud/sdo-devops-lab#3 (Kubernetes deployment and DevOps pipeline)
✓ Deleted local branch feature/k8s-and-ci and switched to branch main
✓ Deleted remote branch feature/k8s-and-ci

$ gh run list --limit 2
STATUS  TITLE                                          WORKFLOW         BRANCH              EVENT         ELAPSED
✓       Merge pull request #3 from vandit-cloud/...    DevOps pipeline  main                push          2m10s
✓       Kubernetes deployment and DevOps pipeline      DevOps pipeline  feature/k8s-and-ci  pull_request  2m04s

$ gh run view --log --job <deploy-job-id> | grep -E 'rolled out|Running|status|version'
deploy  Deploy      deployment "ait-demo" successfully rolled out
deploy  Deploy      ait-demo-6d5f9c7b8d-2xk4p   1/1   Running   0   21s
deploy  Deploy      ait-demo-6d5f9c7b8d-9mq7s   1/1   Running   0   16s
deploy  Deploy      ait-demo-6d5f9c7b8d-tz8wn   1/1   Running   0   11s
deploy  Smoke test  {"status":"ok"}
deploy  Smoke test  {"app":"ait-devops-demo","version":"1.0.4","hostname":"ait-demo-6d5f9c7b8d-2xk4p","uptime":9}

$ gh issue view 2 --json state,title --jq '.title + ": " + .state'
Add Kubernetes manifests: CLOSED""")],
        "flow": [
            ("Plan", "GitHub issue #2", "P3"),
            ("Code", "Branch + pull request", "P1, P2, P3"),
            ("Build", "docker build (image)", "P6"),
            ("Test", "npm test in CI", "P4, P5"),
            ("Release", "Merge to main", "P3"),
            ("Deploy", "Kubernetes (kind)", "P8, P9"),
            ("Operate / Monitor", "Prometheus + Grafana", "P13, P14"),
        ],
        "conclusion": "A complete DevOps workflow was implemented: every change goes from an issue and a pull request "
                      "through automated build, test and Kubernetes deployment, and the running app is monitored.",
    },
]

INDEX_TEXT = [  # exactly as in docs/SDO-INDEX.pdf (one missing space fixed in 5)
    "Installation of Git and Repository Creation Understand version control basics",
    "Git Branching and Merging Learn collaborative development workflow",
    "Create and Manage GitHub Repository Manage remote repositories",
    "Build Automation using Jenkins Automate software builds",
    "Create CI Pipeline Understand Continuous Integration",
    "Create Docker Images Learn containerization concepts",
    "Deploy Application using Docker Containers Container deployment",
    "Docker Compose Configuration Multi-container application deployment",
    "Kubernetes Deployment Container orchestration basics",
    "Cloud VM Deployment Deploy applications on cloud platform",
    "Infrastructure Automation using Ansible Automate server configuration",
    "Infrastructure Provisioning using Terraform Infrastructure as Code implementation",
    "Monitoring with Prometheus System monitoring",
    "Dashboard Creation using Grafana Visualization and monitoring",
    "DevOps Mini Project End-to-end DevOps workflow implementation",
]

# ---------------------------------------------------------------- XML helpers


def rpr(bold=False, italic=False, size=24, font=BODY_FONT, color=None):
    parts = [f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}" w:eastAsia="{font}"/>']
    if bold:
        parts.append("<w:b/><w:bCs/>")
    if italic:
        parts.append("<w:i/>")
    if color:
        parts.append(f'<w:color w:val="{color}"/>')
    parts.append(f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>')
    return "<w:rPr>" + "".join(parts) + "</w:rPr>"


def run(text, **kw):
    return f'<w:r>{rpr(**kw)}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def para(content, jc=None, before=0, after=120, keep_next=False, extra_ppr="", line=276, ind=""):
    ppr = []
    if keep_next:
        ppr.append("<w:keepNext/>")
    ppr.append(extra_ppr)
    ppr.append(f'<w:spacing w:before="{before}" w:after="{after}" w:line="{line}" w:lineRule="auto"/>')
    ppr.append(ind)  # schema order: pBdr, shd, spacing, ind, jc
    if jc:
        ppr.append(f'<w:jc w:val="{jc}"/>')
    return f'<w:p><w:pPr>{"".join(ppr)}</w:pPr>{content}</w:p>'


def page_break():
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'


def heading(text, size=24, before=200, after=80):
    return para(run(text, bold=True, size=size), before=before, after=after, keep_next=True)


BOX = ('<w:pBdr><w:top w:val="single" w:sz="4" w:space="4" w:color="A6A6A6"/>'
       '<w:left w:val="single" w:sz="4" w:space="4" w:color="A6A6A6"/>'
       '<w:bottom w:val="single" w:sz="4" w:space="4" w:color="A6A6A6"/>'
       '<w:right w:val="single" w:sz="4" w:space="4" w:color="A6A6A6"/></w:pBdr>'
       '<w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>')
BOX_IND = '<w:ind w:left="113" w:right="113"/>'


def code_block(text, size=15):
    """Each line is its own paragraph; identical borders on consecutive paragraphs merge into one box."""
    lines = text.rstrip("\n").replace("\t", "    ").split("\n")
    out = [para(run(line if line else " ", size=size, font=CODE_FONT), after=0, line=240, extra_ppr=BOX, ind=BOX_IND)
           for line in lines]
    out.append(para("", after=120))
    return "".join(out)


def bullets(items, numbered=True):
    out = []
    for i, item in enumerate(items, start=1):
        mark = f"{i}." if numbered else "•"
        out.append(para(run(f"{mark}\t") + run(item), jc="both", after=60,
                        ind='<w:ind w:left="425" w:hanging="425"/>'))
    return "".join(out)


EMOJI = re.compile("[\U0001F000-\U0001FFFF☀-➿️‍]")
PROGRESS = re.compile(r"^#\d+ (sha256:[0-9a-f]+ [\d.]+[kMG]?B / |extracting sha256:)")


def clean_transcript(text):
    """Remove emoji (not in Consolas) and Docker's layer download progress lines (marked as omitted)."""
    out, skipping = [], False
    for line in text.replace("\r", "").split("\n"):
        line = EMOJI.sub("", line)
        if PROGRESS.match(line):
            if not skipping:
                out.append("   ... (layer download / extract progress lines omitted) ...")
            skipping = True
            continue
        skipping = False
        out.append(line.rstrip())
    return "\n".join(out).strip("\n")


def dashboard_listing():
    """The dashboard JSON is long; print the top of it with two of its ten panels."""
    d = json.loads((ROOT / "p14-grafana/dashboards/ait-demo.json").read_text(encoding="utf-8"))
    head = {k: v for k, v in d.items() if k != "panels"}
    text = json.dumps(head, indent=2)[:-2] + ',\n  "panels": [\n'
    for p in d["panels"][:2] + [d["panels"][6]]:
        text += "    " + json.dumps(p, separators=(", ", ": ")) + ",\n"
    text += f"    ... ({len(d['panels']) - 3} more panels in the same format) ...\n  ]\n}}"
    return text


# ---------------------------------------------------------------- images

images = []  # (rId, target name, source path)


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def image(path, caption, fig_no):
    rid = f"rIdImg{len(images) + 1}"
    name = f"lab_{len(images) + 1}.png"
    images.append((rid, name, path))
    w, h = png_size(path)
    cx = TEXT_WIDTH_EMU
    cy = int(cx * h / w)
    if cy > MAX_IMG_HEIGHT_EMU:
        cy = MAX_IMG_HEIGHT_EMU
        cx = int(cy * w / h)
    n = len(images)
    drawing = (
        f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{1000 + n}" name="Picture {n}"/>'
        '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:nvPicPr><pic:cNvPr id="{1000 + n}" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        '<a:ln w="6350"><a:solidFill><a:srgbClr val="A6A6A6"/></a:solidFill></a:ln></pic:spPr>'
        "</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>"
    )
    return (para(drawing, jc="center", after=60, keep_next=True)
            + para(run(f"Figure {fig_no}: {caption}", italic=True, size=20), jc="center", after=240))


def logo(rid, size_emu=int(1.0 * 914400)):
    return para(
        f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{size_emu}" cy="{size_emu}"/><wp:docPr id="999" name="AIT logo"/>'
        '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<pic:nvPicPr><pic:cNvPr id="999" name="logo"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{size_emu}" cy="{size_emu}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
        "</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>", jc="center", after=60)


# ---------------------------------------------------------------- tables

def cell(content_xml, w, fill=None, span=1, valign="center"):
    shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>' if fill else ""
    gs = f'<w:gridSpan w:val="{span}"/>' if span > 1 else ""
    return (f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{gs}{shd}<w:vAlign w:val="{valign}"/></w:tcPr>'
            f"{content_xml}</w:tc>")


def tbl(rows_xml, widths):
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    border = ('<w:tblBorders>' + "".join(
        f'<w:{s} w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
        for s in ("top", "left", "bottom", "right", "insideH", "insideV")) + "</w:tblBorders>")
    return (f'<w:tbl><w:tblPr><w:tblW w:w="{sum(widths)}" w:type="dxa"/><w:jc w:val="center"/>{border}'
            '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/>'
            f'</w:tblCellMar></w:tblPr><w:tblGrid>{grid}</w:tblGrid>{"".join(rows_xml)}</w:tbl>')


def table(rows, widths, size=20):
    xml = []
    for i, row in enumerate(rows):
        head = i == 0
        xml.append("<w:tr>" + ('<w:trPr><w:tblHeader/></w:trPr>' if head else "") + "".join(
            cell(para(run(t, bold=head, size=size), after=40, before=40, line=240), w, "D9D9D9" if head else None)
            for t, w in zip(row, widths)) + "</w:tr>")
    return tbl(xml, widths) + para("", after=120)


def index_page(logo_rid):
    """The index page of docs/SDO-INDEX.pdf: logo, institute, LAB MANUAL, INDEX table with DATE and SIGN."""
    x = [logo(logo_rid, int(0.95 * 914400)),
         para(run("AHMEDABAD INSTITUTE OF TECHNOLOGY", bold=True, size=28), jc="center", after=0),
         para(run("Department of  Computer Application", bold=True, size=26), jc="center", after=0),
         para(run("LAB MANUAL", bold=True, size=20), jc="center", after=240)]
    widths = [700, 5226, 1550, 1550]
    rows = ['<w:tr><w:trPr><w:trHeight w:val="560"/></w:trPr>'
            + cell(para(run("INDEX", bold=True, size=36), jc="center", after=0), sum(widths), span=4) + "</w:tr>",
            '<w:tr><w:trPr><w:trHeight w:val="560"/></w:trPr>'
            + cell(para(run("SR. NO", bold=True, size=22), after=0), widths[0], valign="top")
            + cell(para(run("PRACTICAL", bold=True, size=22), jc="center", after=0), widths[1], valign="top")
            + cell(para(run("DATE", bold=True, size=22), jc="center", after=0), widths[2], valign="top")
            + cell(para(run("SIGN", bold=True, size=22), jc="center", after=0), widths[3], valign="top") + "</w:tr>"]
    for i, text in enumerate(INDEX_TEXT, start=1):
        rows.append('<w:tr><w:trPr><w:trHeight w:val="600"/></w:trPr>'
                    + cell(para(run(str(i), size=20), jc="center", after=0), widths[0])
                    + cell(para(run(text, size=22), after=0, line=240), widths[1])
                    + cell(para("", after=0), widths[2]) + cell(para("", after=0), widths[3]) + "</w:tr>")
    x.append(tbl(rows, widths))
    return "".join(x)


# ---------------------------------------------------------------- practical sections

def code_listing(rel):
    if rel == "DASHBOARD":
        return "dashboards/ait-demo.json (abridged)", dashboard_listing()
    label = rel.split("/", 1)[1] if rel.startswith(("p0", "p1")) else rel.replace("app/", "", 1)
    return label, (ROOT / rel).read_text(encoding="utf-8")


def practical(no, p, fig):
    x = [page_break()]
    x.append(f'<w:p><w:pPr><w:pBdr><w:bottom w:val="single" w:sz="8" w:space="4" w:color="000000"/></w:pBdr>'
             f'<w:spacing w:after="200"/><w:jc w:val="center"/></w:pPr>'
             f'<w:bookmarkStart w:id="{100 + no}" w:name="Practical{no}"/>'
             f'{run(f"PRACTICAL - {no}", bold=True, size=32)}<w:bookmarkEnd w:id="{100 + no}"/></w:p>')
    x.append(para(run("Aim: ", bold=True) + run(p["title"]), jc="both", after=60))
    x.append(para(run("Objective: ", bold=True) + run(p["objective"]), jc="both", after=60))
    x.append(para(run("Environment: ", bold=True) + run(p["env"]), jc="both", after=160))
    if p.get("extra"):
        x.append(para(run(p["extra"], italic=True), after=160))

    x.append(heading("Theory:", before=80))
    for t in p["theory"]:
        x.append(para(run(t), jc="both"))
    if p.get("flow"):
        x.append(para(run("DevOps stages implemented in this project:", bold=True), after=80, keep_next=True))
        x.append(table([("Stage", "Tool / activity", "Practical")] + p["flow"], [2400, 4600, 2000]))

    x.append(heading("Procedure:"))
    x.append(bullets(p["steps"]))

    if p.get("code"):
        x.append(heading("Code / Configuration:"))
        if p.get("code_intro"):
            x.append(para(run(p["code_intro"]), after=80))
        for rel in p["code"]:
            label, text = code_listing(rel)
            x.append(para(run(label, bold=True, size=22, color="1F3864"), after=60, before=120, keep_next=True))
            x.append(code_block(text))

    if p.get("outputs") or p.get("shots"):
        x.append(heading("Output:"))
        for name, label in p.get("outputs", []):
            x.append(para(run(label, bold=True, size=22), after=60, keep_next=True))
            x.append(code_block(clean_transcript((OUTPUTS / f"{name}.txt").read_text(encoding="utf-8"))))
        for name, caption in p.get("shots", []):
            x.append(image(SHOTS / f"{name}.png", caption, fig))
            fig += 1

    if p.get("expected"):
        title = "Expected Output" + (f" ({p['expected_title']})" if p.get("expected_title") else "") + ":"
        x.append(heading(title))
        x.append(para(run("Note: ", bold=True, italic=True, size=20) + run(EXPECTED_NOTE, italic=True, size=20),
                      jc="both", after=120))
        for label, text in p["expected"]:
            x.append(para(run(label, bold=True, size=22), after=60, keep_next=True))
            x.append(code_block(text))

    if p.get("blank_output"):
        x.append(heading("Output:"))
        x.append(para(run("Paste the screenshots of your own run in the boxes below.", italic=True, size=20), after=120))
        for i, label in enumerate(p["blank_output"], start=1):
            x.append(para(run(f"Screenshot {i}: {label}", bold=True, size=22), after=60, keep_next=True))
            x.append(tbl(['<w:tr><w:trPr><w:trHeight w:val="3000"/></w:trPr>' + cell(para("", after=0), 9026) + "</w:tr>"],
                         [9026]) + para("", after=160))

    x.append(heading("Conclusion:"))
    x.append(para(run(p["conclusion"]), jc="both"))
    return "".join(x), fig


# ---------------------------------------------------------------- assemble

def build():
    work = ROOT / ".build"
    shutil.rmtree(work, ignore_errors=True)
    with zipfile.ZipFile(TEMPLATE) as z:
        z.extractall(work)
    doc_path = work / "word" / "document.xml"
    doc = doc_path.read_text(encoding="utf-8")

    # Cover page: subject name and code become blanks to fill in by hand
    doc = doc.replace("<w:t>FULL STACK DEVELOPMENT</w:t>", "<w:t>______________________________</w:t>", 1)
    doc = doc.replace("<w:t>[SubjectCode:BC05001051</w:t>", "<w:t>[Subject Code: _______________</w:t>", 1)
    assert "BC05001051</w:t>" not in doc[:20000]

    # Keep cover + certificate (sections 1 and 2); drop the template's FSD list of experiments
    cert_sect = [m.start() for m in re.finditer("<w:sectPr", doc)][1]
    cut = doc.index("</w:p>", cert_sect) + len("</w:p>")
    logo_rid = re.search(r'<a:blip r:embed="(rId\d+)"', doc).group(1)
    head = doc[:cut]

    index_sect = ('<w:p><w:pPr><w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
                  '<w:pgMar w:top="851" w:right="1440" w:bottom="1134" w:left="1440" w:header="708" w:footer="708" w:gutter="0"/>'
                  '<w:cols w:space="708"/><w:docGrid w:linePitch="360"/></w:sectPr></w:pPr></w:p>')

    fig = 1
    sections = []
    for i, p in enumerate(P, start=1):
        xml, fig = practical(i, p, fig)
        sections.append(xml)
    content = "".join(sections).replace(page_break(), "", 1)  # the new section already starts on a new page

    final_sect = ('<w:sectPr><w:headerReference w:type="default" r:id="rIdHdr1"/>'
                  '<w:footerReference w:type="default" r:id="rIdFtr1"/>'
                  '<w:pgSz w:w="11906" w:h="16838"/>'
                  '<w:pgMar w:top="1134" w:right="1440" w:bottom="1134" w:left="1440" w:header="567" w:footer="567" w:gutter="0"/>'
                  '<w:pgNumType w:start="1"/><w:cols w:space="708"/><w:docGrid w:linePitch="360"/></w:sectPr>')
    doc = head + index_page(logo_rid) + index_sect + content + final_sect + "</w:body></w:document>"
    doc_path.write_text(doc, encoding="utf-8")

    ns = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')
    rule = '<w:pBdr><w:bottom w:val="single" w:sz="4" w:space="1" w:color="000000"/></w:pBdr>'
    header = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:hdr {ns}>'
              f'<w:p><w:pPr><w:pStyle w:val="Header"/>{rule}<w:tabs><w:tab w:val="clear" w:pos="4513"/><w:tab w:val="right" w:pos="9026"/></w:tabs></w:pPr>'
              f'{run("Ahmedabad Institute of Technology", size=18, italic=True)}<w:r><w:tab/></w:r>'
              f'{run("Lab Manual - DevOps Practicals", size=18, italic=True)}</w:p></w:hdr>')
    footer = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr {ns}>'
              f'<w:p><w:pPr><w:pStyle w:val="Footer"/><w:pBdr><w:top w:val="single" w:sz="4" w:space="1" w:color="000000"/></w:pBdr>'
              f'<w:tabs><w:tab w:val="clear" w:pos="4513"/><w:tab w:val="right" w:pos="9026"/></w:tabs></w:pPr>'
              f'{run("Enrolment No.: ________________", size=18)}<w:r><w:tab/></w:r>{run("Page ", size=18)}'
              f'<w:fldSimple w:instr=" PAGE ">{run("1", size=18)}</w:fldSimple></w:p></w:ftr>')
    (work / "word" / "header1.xml").write_text(header, encoding="utf-8")
    (work / "word" / "footer1.xml").write_text(footer, encoding="utf-8")

    media = work / "word" / "media"
    rels = []
    for rid, name, src in images:
        shutil.copy(src, media / name)
        rels.append(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{name}"/>')
    rels.append('<Relationship Id="rIdHdr1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>')
    rels.append('<Relationship Id="rIdFtr1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>')
    rels_path = work / "word" / "_rels" / "document.xml.rels"
    rels_path.write_text(rels_path.read_text(encoding="utf-8").replace("</Relationships>", "".join(rels) + "</Relationships>"),
                         encoding="utf-8")

    ct_path = work / "[Content_Types].xml"
    ct = ct_path.read_text(encoding="utf-8")
    if 'Extension="png"' not in ct:
        ct = ct.replace('<Default Extension="jpeg"', '<Default Extension="png" ContentType="image/png"/><Default Extension="jpeg"')
    ct = ct.replace("</Types>",
                    '<Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>'
                    '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
                    "</Types>")
    ct_path.write_text(ct, encoding="utf-8")

    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(work.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(work).as_posix())
    shutil.rmtree(work)
    print(f"Wrote {OUT} with {len(images)} screenshots")


if __name__ == "__main__":
    build()
