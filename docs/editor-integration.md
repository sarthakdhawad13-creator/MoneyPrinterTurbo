# Browser editor integration guide

This fork keeps MoneyPrinterTurbo as a separate video-generation service. A browser editor should call it through a trusted backend or a locally running service; it should not embed provider credentials or call paid providers directly from browser JavaScript.

## Supported architecture

```text
Browser editor
    |
    | authenticated request to your own backend
    v
Editor backend / local desktop bridge
    |
    | HTTP + x-api-key (when configured)
    v
MoneyPrinterTurbo API
    |
    +-- script and search-term generation
    +-- video, audio and subtitle task pipeline
    +-- task status and artifact retrieval
    v
MP4 / audio / subtitle artifacts
```

MoneyPrinterTurbo already exposes its API and interactive OpenAPI reference. Start the service locally and inspect `/docs` and `/openapi.json` on that same machine before implementing a client. The OpenAPI document is the authoritative request/response contract for the exact checked-out version.

## Safe local setup

1. Use Python 3.11 or newer and install FFmpeg/FFprobe as required by the media workflow.
2. Install the project using its documented `uv` or package workflow.
3. Start the API on loopback for local development. Do not bind it to a public interface just to make a hosted webpage reach it.
4. Open the local WebUI/API docs and complete a small test generation.
5. Keep `config.toml`, generated media, task storage, and credentials out of Git.

The example configuration now uses `127.0.0.1` as its listen host. The launcher also defaults the WebUI to loopback. This is intentional: a local development service should not become reachable by every device on the network by default.

## Authentication and browser access

- Configure a long, unique `app.api_key` in your private local `config.toml` before allowing a separate client to call the API.
- Send the key as the `x-api-key` HTTP header. Never place it in query parameters, browser bundles, public environment variables, logs, or source control.
- The API's CORS allowlist is separate from authentication. If a local browser editor runs on a different origin, add only that exact trusted origin to `CORS_ALLOWED_ORIGINS`. Do not use `*` for a credentialed editor.
- A production hosted editor must call a server-side integration service that stores the MoneyPrinterTurbo key. Do not expose the API key to the browser.
- Do not expose the API directly to the public internet. Use a properly authenticated backend, private network, or secure local bridge with request limits and ownership checks.

The API retains an unauthenticated compatibility mode when `app.api_key` is empty. That mode is suitable only for an isolated local loopback workflow. It is not a production security boundary.

## Free-first generation profile

The project supports multiple providers; not all are free.

- Edge TTS is available without a provider API key, subject to service availability and its terms.
- Local footage/material uploads avoid a stock-provider API key.
- Stock footage providers such as Pexels or Pixabay require their own credentials and are subject to their terms and limits.
- Script generation requires a configured LLM provider. A locally hosted provider such as Ollama can avoid per-request hosted API billing, but requires local installation, model storage, and sufficient hardware.
- Cloud LLM, hosted TTS, and AI video-generation providers may charge money. Keep them disabled until the user explicitly configures and approves them.

A zero-cost setup does not mean unlimited generation or guaranteed availability. Check each provider's current terms and rate limits.

## Editor client workflow

1. Read the service health endpoint and confirm the expected API is reachable.
2. Fetch `/openapi.json` from the running service and generate/validate the client against that schema.
3. Submit a generation request to the appropriate documented route.
4. Store the returned task ID and poll the task status route; do not submit the same generation again just because a response was delayed.
5. When the task is complete, retrieve the artifact using the documented download/stream route. If API authentication is enabled, include `x-api-key` on artifact requests too.
6. Import the downloaded media into the editor's own project/timeline. Keep editor project data separate from MoneyPrinterTurbo task storage.

Use the task and artifact routes documented by the running OpenAPI schema rather than hard-coding assumptions from another version.

## Integration boundary

MoneyPrinterTurbo is responsible for generating media and returning artifacts. The editor remains responsible for its timeline, trim points, layers, keyframes, transitions, motion graphics, and final editing UX. Do not treat MoneyPrinterTurbo as a replacement for the editor renderer.

## Verification checklist

- [ ] API starts on loopback and the local docs load.
- [ ] A request without the configured key is rejected.
- [ ] A request with the correct key succeeds.
- [ ] A small generation completes and the output can be downloaded.
- [ ] The editor backend can poll without duplicate submissions.
- [ ] A browser origin not on the CORS allowlist cannot read API responses.
- [ ] No API key, local config, task media, or generated output is committed.
- [ ] Paid-provider tests are mocked; no paid request is made without explicit approval.
