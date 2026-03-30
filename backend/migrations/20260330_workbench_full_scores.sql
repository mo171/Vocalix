ALTER TABLE workbench_recordings
ADD COLUMN IF NOT EXISTS word_accuracy_score NUMERIC CHECK (word_accuracy_score BETWEEN 0 AND 100),
ADD COLUMN IF NOT EXISTS pronunciation_score NUMERIC CHECK (pronunciation_score BETWEEN 0 AND 100),
ADD COLUMN IF NOT EXISTS fluency_score NUMERIC CHECK (fluency_score BETWEEN 0 AND 100),
ADD COLUMN IF NOT EXISTS grammar_score NUMERIC CHECK (grammar_score BETWEEN 0 AND 100),
ADD COLUMN IF NOT EXISTS vocabulary_score NUMERIC CHECK (vocabulary_score BETWEEN 0 AND 100),
ADD COLUMN IF NOT EXISTS weak_phonemes_detected TEXT[] DEFAULT '{}',
ADD COLUMN IF NOT EXISTS mti_flags TEXT[] DEFAULT '{}';
