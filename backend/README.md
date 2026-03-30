## Backend Setup (Pip-Only Default)

```bash
pip install -r requirements.txt
```

### Pronunciation Backend Flags

- `PRONUNCIATION_BACKEND=heuristic_cloud` (default)
- `ENABLE_LEGACY_ACOUSTIC=false` (default)
- `WORKBENCH_ASR_PROVIDER=openai` (default)
- `WORKBENCH_STRICT_ACOUSTIC=true` (default)
- `WORKBENCH_ACOUSTIC_ALLOW_HEURISTIC_FALLBACK=false` (default)
- `WORKBENCH_PRELOAD_ACOUSTIC_MODEL=true` (default)
- `WORKBENCH_OPENAI_TRANSCRIBE_MODEL=whisper-1` (default)
- `WORKBENCH_ACOUSTIC_MODEL=facebook/wav2vec2-base-960h` (default)

With defaults, no MFA/conda installation is required.
Workbench audio decoding is PyAV-only (no system `ffmpeg` binary required).

### Optional Legacy Acoustic Mode

If you want Wav2Vec acoustic scoring locally:

```bash
pip install -r requirements.txt -r requirements-acoustic.txt
```

Then set (Workbench-only strict acoustic):

```bash
WORKBENCH_ASR_PROVIDER=openai
WORKBENCH_STRICT_ACOUSTIC=true
WORKBENCH_ACOUSTIC_ALLOW_HEURISTIC_FALLBACK=false
WORKBENCH_OPENAI_TRANSCRIBE_MODEL=whisper-1
```

When strict mode is enabled with fallback disabled, Workbench returns a clear acoustic error instead of heuristic substitution.

### Health Check

`GET /ping` now reports active pronunciation backend:

- `pronunciation_backend`
- `legacy_acoustic_enabled`
- `workbench_asr_provider`
- `workbench_strict_acoustic`
- `workbench_acoustic_model`
- `workbench_acoustic_allow_heuristic_fallback`
- `workbench_preload_acoustic_model`
