# Desktop Enterprise Client (Windows)

This repository includes a Windows desktop packaging implementation path for enterprise deployment.

## Stack
- Electron shell
- Auto updates via `electron-updater`
- Signed installers via `electron-builder` (NSIS + MSI)

## Build locally

```bash
cd desktop/windows
npm ci
npm run dist
```

## CI/CD release

- Workflow: `.github/workflows/windows-desktop-release.yml`
- Trigger on tags: `desktop-v*`
- Produces signed `.exe` and `.msi` artifacts.

Required GitHub secrets:

- `WINDOWS_CERT_FILE`
- `WINDOWS_CERT_PASSWORD`

## Enterprise Controls
- Corporate proxy support through Electron session proxy config.
- Certificate pinning hooks for internal APIs.
- Offline mode via local encrypted cache (`safeStorage`).
- Crash reporting and client telemetry forwarding to SIEM.
