# Local deployment checklist

Use fictional lab data only. The application listens on port 5001. Follow the
README setup steps to create your private .env file before running containers.
Keep the file outside version control and never include its values in screenshots.

## Docker Desktop

1. Stop the local Python server if it is using host port 5001.
2. Build the lab image with `docker build -t student-portal:lab5001 .`.
3. Inspect the image's runtime user with
   `docker run --rm student-portal:lab5001 id`. The user should be non-root.
4. Start the container with the read-only filesystem and dropped capabilities
   using the hardened command in the README's Docker Desktop section.
5. Check the readiness endpoint with
   `curl.exe --noproxy "*" http://localhost:5001/ready`. Expect `ready`.
6. Stop the demo container using `docker stop student-portal-demo`.

If port 5001 is occupied, identify the listener before stopping anything. A
separate host port can map to container port 5001 for a lab demonstration.

## Kubernetes on Docker Desktop

1. Confirm the context with `kubectl config current-context` and check the
   Docker Desktop nodes as shown in the README.
2. Use a fresh lab namespace and create the Secret from your private .env file
   using the README commands. Do not print or export the Secret contents.
3. Apply deployment.lab.yaml and service.yaml in that namespace.
4. Check rollout status and that both replicas are ready using the README
   commands. The service forwards traffic to ready pods on port 5001.
5. Port-forward the service, then check /ready and sign in with fictional data.

## Troubleshooting

- For ImagePullBackOff, confirm the lab image tag exists in the cluster's image
  store and matches deployment.lab.yaml.
- For an unready pod, check its status and events with `kubectl describe pod`
  in the lab namespace. Check that the Secret exists and the readiness port is
  5001. Review output privately before sharing it.
- If sign-in fails, use the exact localhost hostname and confirm that the
  container or pods received the intended private configuration. Never paste
  passwords, signing keys or Secret values into an issue.
