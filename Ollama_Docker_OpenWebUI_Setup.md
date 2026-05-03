# Beginner Local LLM Setup (Windows) - Confluence Style

## 1. Document Purpose

This document explains how to set up a beginner-friendly local AI chat environment on Windows.

## 2. Scope

At the end of this setup, you will have:

- `Ollama` installed and running locally
- `Docker Desktop` installed and validated
- `Open WebUI` running in Docker
- `llama3.2:1b` ready for chat in browser

## 3. Audience

This guide is for beginners with Windows 10/11 and basic PowerShell usage.

## 4. Prerequisites

- Windows 10 or Windows 11
- Internet connection for downloads
- minimum 4-6 GB free disk space (more is better)
- Administrator access (required for some installs)

## 5. Step-by-Step Procedure

### Step 1 - Install Ollama

Run in PowerShell:

```powershell
winget install --id Ollama.Ollama -e --accept-source-agreements --accept-package-agreements
```

Validate:

```powershell
ollama --version
```

If command is not recognized, close and reopen PowerShell.

### Step 2 - Install/Enable WSL 2 (Required by Docker Desktop)

Run in **PowerShell as Administrator**:

```powershell
wsl --install
```

Restart Windows if prompted.

Validate:

```powershell
wsl --status
```

Reference:
- [WSL installation guide](https://learn.microsoft.com/windows/wsl/install)

### Step 3 - Install Docker Desktop

Run in PowerShell:

```powershell
winget install -e --id Docker.DockerDesktop --accept-source-agreements --accept-package-agreements
```

If `winget` install does not complete:

1. Download Docker Desktop: [https://www.docker.com/products/docker-desktop/](https://www.docker.com/products/docker-desktop/)
2. Right-click installer and select **Run as administrator**
3. Complete setup and launch Docker Desktop once

Validate Docker installation:

```powershell
docker --version
docker ps
docker run hello-world
```

`hello-world` confirms Docker can pull and run containers.

### Step 4 - Pull Lightweight Model

```powershell
ollama pull llama3.2:1b
```

Validate:

```powershell
ollama list
```

### Step 5 - Start Open WebUI Container

```powershell
docker rm -f open-webui 2>$null
docker run -d `
  -p 3000:8080 `
  -e OLLAMA_BASE_URL=http://host.docker.internal:11434 `
  -v open-webui:/app/backend/data `
  --name open-webui `
  ghcr.io/open-webui/open-webui:main
```

Validate container is running:

```powershell
docker ps
```

### Step 6 - Open the Chat UI

1. Open `http://localhost:3000`
2. Create Open WebUI account (first run only)
3. Select model `llama3.2:1b`
4. Start chatting

## 6. Operational Checks (Success Criteria)

Setup is successful when all are true:

- `ollama list` shows `llama3.2:1b`
- `docker ps` shows `open-webui`
- browser opens `http://localhost:3000`
- model is selectable in Open WebUI

## 7. Troubleshooting

### Issue: Open WebUI loads but model list is empty

- Check model availability:
  ```powershell
  ollama list
  ```
- Check container environment:
  ```powershell
  docker inspect open-webui --format "{{json .Config.Env}}"
  ```
- Confirm env contains:
  - `OLLAMA_BASE_URL=http://host.docker.internal:11434`

### Issue: `docker` command not found

- Close and reopen PowerShell
- Ensure Docker Desktop is running
- Re-run validation:
  ```powershell
  docker --version
  ```

### Issue: Docker Desktop reports WSL 2 requirement

- Run:
  ```powershell
  wsl --install
  ```
- Restart Windows
- Re-check:
  ```powershell
  wsl --status
  ```

### Issue: Low disk space

- Keep only lightweight models like `llama3.2:1b`
- Remove unused models:
  ```powershell
  ollama rm mistral:latest
  ```

## 8. Restart Procedure (Later Use)

Start Docker Desktop, then run:

```powershell
docker start open-webui
```

Open `http://localhost:3000` and continue chat.