ALTER TABLE workbench_recordings
ADD COLUMN IF NOT EXISTS audio_path TEXT;
