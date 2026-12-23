# SecureDevOps Student Portal

This revision preserves the original Flask home, directory and grade routes and the three fictional records. The public directory lists fictional names and IDs only. Each student signs in to see one grade. Use only on a local lab computer. No real student data belongs here.

## First run on Windows

Extract the source ZIP. Open PowerShell in the folder containing app.py. Use Python 3.12 or 3.14. Install dependencies and create a private local configuration once.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-test.txt
.\.venv\Scripts\python configure.py
```

Enter three different invented passwords of at least 15 characters when prompted for Ali (4821), Sara (4822) and Ahmed (4823). Input stays hidden. Keep these passwords private. The setup script refuses to overwrite .env and saves only a random signing key and password hashes. Never upload that file or show its contents. The blank .env.example describes the fields.

Start the portal each time with this command.

```powershell
.\.venv\Scripts\python run_local.py
```

Visit http://localhost:5001 in Chrome or Edge using the exact hostname localhost for the Secure cookie. Select Sign in, enter the chosen ID and password, then check My grade. Sign out before switching users. Stop with Ctrl+C. Use only one listener on each host port. If occupied, check who owns the listener first.

```powershell
Get-NetTCPConnection -LocalPort 5001 -State Listen
```

The local launcher reads .env and starts Flask on loopback. Direct app.py execution expects SECRET_KEY and STUDENT_HASHES already in the environment. Never use the development server for real records. HTTPS, production session revocation and a managed user store are outside this lab.

## Tests

In another PowerShell in the same folder run the following. The tests generate fresh credentials in process and never need .env.

```powershell
.\.venv\Scripts\python -m pytest -v
```

Check that every collected test passes. Run the following to see the exact count for your branch.

```powershell
.\.venv\Scripts\python -m pytest --collect-only -q
```

The original four remain, with authentication added before grade checks. See test_app.py for the added privacy, session, missing-key and readiness cases. A local pass does not prove GitHub enforced this check.

## Assignment image on a clean machine

The standard deployment uses myapp:v1. First check whether this tag already belongs to another project. If it does, skip this block and use the isolated steps below throughout. On the original laptop another deployment already uses myapp:v1.

```powershell
docker build -t myapp:v1 .
docker run --rm myapp:v1 ls -a
docker run --rm -p 127.0.0.1:5001:5001 --env-file .env myapp:v1
```

Open http://localhost:5001 then press Ctrl+C. For the Kubernetes steps use deployment.yaml in place of deployment.lab.yaml only if you built myapp:v1 for this portal. Port 5001 follows the requested revision to the handout's 5000 example.

## Docker Desktop on the shared lab computer

Use Linux containers. Stop the local Python server first if using 5001 on the host. Run from the source folder after configure.py.

```powershell
docker build -t student-portal:lab5001 .
docker run --rm student-portal:lab5001 sh -c "id && find /app -type f | sort"
docker run -d --name student-portal-demo --env-file .env --read-only --cap-drop=ALL --security-opt no-new-privileges -p 127.0.0.1:5001:5001 student-portal:lab5001
docker ps --filter name=student-portal-demo
curl.exe --noproxy "*" http://localhost:5001/ready
docker stop student-portal-demo
```

For the recorded run, an existing kubectl process held host port 5001. Docker therefore published 127.0.0.1:15001:5001. Use http://localhost:15001 for that mapping. The application continues listening on 5001. The recorded container uses disposable credentials, so use a fresh container with your own .env for a personal login demo. Do not display the complete docker inspect output.

## Kubernetes on Docker Desktop

Check that docker-desktop is your disposable cluster and the local image is available to it. Use a fresh namespace for a new run. The recorded deployment lives in student-portal-lab-5001. The commands below create a separate rehearsal namespace. Stop if the namespace already exists and you did not create it.

```powershell
kubectl --context docker-desktop get nodes
$ns = "student-portal-rehearsal"
kubectl --context docker-desktop create namespace $ns
kubectl --context docker-desktop -n $ns create secret generic student-portal-secret --from-env-file=.env
kubectl --context docker-desktop -n $ns get secret student-portal-secret
kubectl --context docker-desktop -n $ns apply -f deployment.lab.yaml -f service.yaml
kubectl --context docker-desktop -n $ns rollout status deployment/student-portal --timeout=120s
kubectl --context docker-desktop -n $ns get deployment,pods,service,endpointslices -o wide
kubectl --context docker-desktop -n $ns port-forward service/student-portal-service 15002:5001
```

Open http://localhost:15002 and /ready. Stop forwarding with Ctrl+C before replacing a pod. Both containers share the same Secret, so either can verify the session. Secret values must stay out of manifests, logs and screenshots. If an updated build reuses a tag, give the new image a distinct tag in both the build and deployment before applying. For ImagePullBackOff check local image availability in Docker Desktop.

## Disposable recovery demonstration

Confirm two ready pods in your rehearsal namespace. In the same PowerShell run these lines only for that disposable deployment.

```powershell
$pods = @(kubectl --context docker-desktop -n $ns get pods -l app=student-portal -o name)
if ($ns -ne "student-portal-rehearsal" -or $pods.Count -ne 2) { throw "Check lab namespace and replicas" }
$pods
kubectl --context docker-desktop -n $ns delete $pods[0]
kubectl --context docker-desktop -n $ns get pods -l app=student-portal -w
```

When a new pod name shows 1/1 and the surviving pod is ready, press Ctrl+C. Repeat the service check. Save both names and readiness counts before and after. The Deployment maintains replicas through a ReplicaSet. The readiness probe controls traffic eligibility.

## Privacy checks for the live demo

Use only the invented students. The directory can show their names and IDs. Check the grade page after signing in, then sign out and revisit it. The browser should return to sign-in. The server should also keep grade URLs out of the Referer header on subsequent requests. The test suite checks this policy independently of browser defaults.

## GitHub handoff

The original workflow already covered push and pull_request. The revised test job uses Python 3.12, read-only repository access and disposable test keys. A separate main-push job checks only that a CI-only repository secret named SECRET_KEY has at least 32 characters. Use a fresh, random, independent value stored privately via GitHub Actions repository secrets. No secret is passed to PR test code. This check does not deploy the application.

Require a pull request for main, one independent partner approval, dismissal of stale approvals, no bypasses, and the actual Actions test check after its first run. Restrict eligible reviewers to the partner where repository permissions allow. One approval alone does not guarantee a particular partner. Never require the push-only secret-check job on a PR. Confirm the rule applies to administrators too. Preserve any existing stronger settings. No live GitHub configuration is implied by this file.

For a deployment verification checklist and troubleshooting steps, see [Local deployment checklist](docs/deployment-checklist.md).

## AI assistance

OpenAI Codex adapted the supplied portal, wrote tests, changed local deployment configuration, ran lab checks and drafted documentation. No team commit, independent review or authorship claim follows from these activities. Reconcile the disclosure with the actual course policy before submission.
