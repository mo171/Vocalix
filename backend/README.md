## Backend Setup (Pip-Only Default)

```bash
pip install -r requirements.txt
```

### Pronunciation Backend Flags

- `PRONUNCIATION_BACKEND=heuristic_cloud` (default)
- `ENABLE_LEGACY_ACOUSTIC=false` (default)

With defaults, no MFA/conda installation is required.

### Optional Legacy Acoustic Mode

If you want to compare against the old acoustic stack:

```bash
pip install -r requirements.txt -r requirements-acoustic.txt
```

Then set:

```bash
PRONUNCIATION_BACKEND=legacy_acoustic
ENABLE_LEGACY_ACOUSTIC=true
```

### Health Check

`GET /ping` now reports active pronunciation backend:

- `pronunciation_backend`
- `legacy_acoustic_enabled`
