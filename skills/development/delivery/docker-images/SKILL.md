---
name: docker-images
description: "Write and fix Dockerfiles that build fast, stay small, keep secrets out and do not run as root, with a script that audits them. Use when containerising an app, writing a Dockerfile or .dockerignore, or when an image is too big, a docker build is slow or fails, or a container exits or will not stop."
license: MIT
compatibility: Building needs Docker with BuildKit. The audit script needs Python 3.8+ (standard library only).
metadata:
  title: "Docker images"
  category: delivery-tools
---

# Docker images

`scripts/` is inside this skill's folder.

## When to use

- Putting an application in a container, or reviewing a Dockerfile.
- Slow builds, large images, or a container that exits, runs as root or ignores a stop.

## When NOT to use

- The application itself fails the same way outside the container: `bug-diagnosis`.

## Procedure

1. Find out how the app is built and started (package file, lock file, README), its port, the files it writes, and the runtime version it needs.
2. Write `.dockerignore` first: `.git`, dependencies, build output, `.env*`, keys. Without it `COPY . .` can put secrets in the image.
3. Write the Dockerfile by the rules below.
4. Audit, then prove it:
   ```bash
   python scripts/docker_audit.py .
   docker build -t app:dev .
   docker run --rm -p 8080:8080 app:dev
   docker image ls app:dev
   docker history app:dev
   ```
   Call the running app, check `docker exec <id> id` is not root, and time `docker stop <id>`: ten seconds means the app never got the signal.
5. Report the size before and after, and what you could not run.

## Rules

1. **Use stages.** Build with the full toolchain, copy only the result into a small runtime image.
2. **Copy the lock file and install before copying the source**, so a code change does not reinstall everything.
3. **Choose the base image tag on purpose:** a version, never `latest`. Pin the digest too if a tool keeps it up to date; an old digest gets no security fixes.
4. **No secrets in `ARG`, `ENV` or `COPY`.** They stay in the image. Use `RUN --mount=type=secret,id=token ...` with `docker build --secret id=token,env=TOKEN`.
5. **Run as a normal user**, and give that user only the folders it writes.
6. **Start with the JSON form**, `CMD ["node", "server.js"]`. The text form starts a shell that does not pass on the stop signal.
7. **Install system packages in one `RUN`:** `apt-get update && apt-get install -y --no-install-recommends ... && rm -rf /var/lib/apt/lists/*`.
8. One process per container; logs to standard output; settings from the environment at run time.

```dockerfile
# syntax=docker/dockerfile:1
FROM node:24-slim AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build && npm prune --omit=dev

FROM node:24-slim
WORKDIR /app
ENV NODE_ENV=production
COPY --from=build /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
USER node
EXPOSE 8080
CMD ["node", "dist/server.js"]
```

Take the version from the project, not from this example. Alpine images use another C library (musl): packages with compiled parts may fail or build slowly, so prefer `-slim` unless size decides.

## Safety rules for the agent

- Ask before pushing an image, and before `docker system prune` or removing volumes: volumes hold data.
- A secret that was ever in a layer is leaked, even if a later layer deletes it. Tell the user to replace it.
- Do not use `--privileged`, mount the Docker socket or return to root to make an error go away.

## Troubleshooting

| Symptom | Fix |
|---|---|
| Every build reinstalls dependencies | The source is copied before the install: rule 2 |
| `COPY` cannot find a file | It is outside the build context or in `.dockerignore` |
| `exec format error` | Built for another processor: `--platform linux/amd64`, or a script with Windows line endings |
| `no such file` for a program that exists | Windows line endings in the script, or a glibc program on Alpine |
| Container exits at once | Its main process ended: `docker logs <id>` |
| App is not reachable | It listens on `127.0.0.1`: listen on `0.0.0.0`, and publish the port |
| Permission denied on a volume | The folder belongs to another user id: `COPY --chown`, or set the owner |

Sources: [best practices](https://docs.docker.com/build/building/best-practices/), [build secrets](https://docs.docker.com/build/building/secrets/).
