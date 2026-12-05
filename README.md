<div align="center">

<img src="docs/logo.svg" alt="bracketboard logo" width="88" height="88">

# bracketboard

**Knockout brackets, made simple.**

Create a bracket, fill in names and scores, share the link.<br>
No accounts. Self-host it with one command.

[![License: MIT](https://img.shields.io/badge/license-MIT-10b981)](LICENSE)

[**Live demo**](https://bracketboard.mariga.dev) · [Self-hosting](#self-hosting) · [Development](#development)

<img src="docs/demo.gif" alt="Creating a bracket, entering scores and advancing the winners to the final" width="100%">

</div>

## Features

- 🔗 **Shareable links**: anyone can follow the bracket live, read-only
- 📜 **Rules in Markdown**, shown to everyone in a pop-up
- 🖼️ **Export as PNG** or copy the image to the clipboard
- 🔑 **No accounts**: each competition has its own passphrase

## Self-hosting

All you need is [Docker](https://docs.docker.com/get-docker/). Save this as `compose.yaml`
in an empty folder:

```yaml
name: bracketboard

services:
  app:
    image: ghcr.io/leomariga/bracketboard:latest
    restart: unless-stopped
    env_file:
      - path: .env
        required: false
    ports:
      - "8080:8000"
    volumes:
      - data:/data

volumes:
  data:
```

Then run `docker compose up -d` and open **http://localhost:8080**. To update:
`docker compose pull && docker compose up -d`. Images are published for amd64 and arm64
(e.g. Raspberry Pi).

<details>
<summary><b>Building from source instead</b></summary>

<br>

```bash
git clone https://github.com/leomariga/bracketboard.git
cd bracketboard
docker compose up -d
```

To update: `git pull && docker compose up -d --build`.

</details>

### Configuration

Everything is optional. Create a `.env` file next to `compose.yaml` (see
[`.env.example`](.env.example)), then run `docker compose up -d`.

| Variable | Default | Description |
|---|---|---|
| `PORT` | `8080` | Port on your machine |
| `ADMIN_PASSWORD` | — | Enables the admin page at `/admin` |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING` or `ERROR` |

<details>
<summary><b>Running behind a reverse proxy (HTTPS)</b></summary>

<br>

For a public instance, put the app behind a reverse proxy with HTTPS (Caddy, Traefik,
nginx...): passphrases are sent with each edit. The client IP is read from
`X-Forwarded-For`.

Adapt the container in a `compose.override.yaml` (loaded automatically, ignored by git).
For example, with Traefik on a Docker network called `proxy`:

```yaml
services:
  app:
    ports: !reset []
    labels:
      - traefik.enable=true
      - traefik.http.routers.bracketboard.rule=Host(`brackets.example.com`)
      - traefik.http.services.bracketboard.loadbalancer.server.port=8000
    networks: [proxy]

networks:
  proxy:
    external: true
```

</details>

<details>
<summary><b>Data and backups</b></summary>

<br>

Data lives in SQLite in the `bracketboard_data` Docker volume. To back it up while the
app runs:

```bash
docker compose exec app python -c "import sqlite3; sqlite3.connect('/data/app.db').backup(sqlite3.connect('/data/backup.db'))"
docker compose cp app:/data/backup.db .
```

</details>

## Development

Requires Docker and `make`; everything else runs in containers.

```bash
make dev     # live-reload dev server at http://localhost:5173
make test    # backend (pytest), frontend (Vitest) and end-to-end (Playwright) tests
make fmt     # format with Ruff and Prettier
make api     # regenerate the typed API client after changing the API
make stop    # stop the dev server
```

<details>
<summary><b>Project layout and tips</b></summary>

<br>

```
backend/    FastAPI: routes → services → repositories → models (+ schemas, core)
frontend/   Vue 3 + Nuxt UI: pages, components, lib
e2e/        Playwright tests, run against the production image
```

- **Migrations**: after editing `backend/app/models/`, run
  `docker compose -f compose.dev.yaml run --rm --no-deps api alembic revision --autogenerate -m "describe the change"`.
  They run automatically on startup.
- **API docs**: http://localhost:5173/api/docs while `make dev` runs.
- **Admin page in dev**: set `ADMIN_PASSWORD` in `.env` and run `make dev`.
- **Production locally**: `make deploy` builds and starts `compose.yaml`, then smoke tests it.
- **Local settings** (ignored by git): `local.mk` can set `DEV_URL` and `APP_URL`, and
  `compose.dev.override.yaml` can customize the dev containers (for a reverse proxy, set
  `DEV_ALLOWED_HOSTS` and `DEV_HMR_CLIENT_PORT` on the `web` service).

</details>

## License

[MIT](LICENSE)
