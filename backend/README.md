## Backend Setup (Pip-Only Default)

```bash
pip install -r requirements.txt
```

### Pronunciation Backend Flags

- `PRONUNCIATION_BACKEND=heuristic_cloud` (default)
- `ENABLE_LEGACY_ACOUSTIC=false` (default)
- `WORKBENCH_ASR_PROVIDER=openai` (default)
- `WORKBENCH_STRICT_ACOUSTIC=true` (default)
- `WORKBENCH_OPENAI_TRANSCRIBE_MODEL=whisper-1` (default)
- `WORKBENCH_ACOUSTIC_MODEL=facebook/wav2vec2-base-960h` (default)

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

For Workbench-only true acoustic scoring (recommended):

```bash
WORKBENCH_ASR_PROVIDER=openai
WORKBENCH_STRICT_ACOUSTIC=true
WORKBENCH_OPENAI_TRANSCRIBE_MODEL=whisper-1
```

When strict mode is enabled, Workbench does **not** fall back to heuristic scoring if acoustic steps fail.
Exception: missing system dependency errors (for example `[WinError 2]` / missing `ffmpeg`)
trigger an automatic pip-only fallback scorer so analysis still completes.

### Health Check

`GET /ping` now reports active pronunciation backend:

- `pronunciation_backend`
- `legacy_acoustic_enabled`
- `workbench_asr_provider`
- `workbench_strict_acoustic`
