from __future__ import annotations

from enum import Enum
from pydantic import BaseModel, Field


class IELTSPracticeMode(str, Enum):
    practice = "practice"


class IELTSDifficulty(str, Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"


class IELTSAccent(str, Enum):
    neutral = "neutral"
    british = "british"
    australian = "australian"
    american = "american"


class IELTSConversationSpeed(str, Enum):
    slow = "slow"
    normal = "normal"
    fast = "fast"


class IELTSVocabularyLevel(str, Enum):
    simple = "simple"
    moderate = "moderate"
    advanced = "advanced"


class IELTSListeningQuestionType(str, Enum):
    multiple_choice = "multiple_choice"
    short_answer = "short_answer"


class IELTSListeningPreferences(BaseModel):
    topic: str = Field(min_length=2, max_length=60)
    difficulty: IELTSDifficulty = IELTSDifficulty.easy
    accent: IELTSAccent = IELTSAccent.neutral
    speed: IELTSConversationSpeed = IELTSConversationSpeed.normal
    vocabulary_level: IELTSVocabularyLevel = IELTSVocabularyLevel.simple
    question_count: int = Field(default=5, ge=4, le=6)
    duration_target_sec: int = Field(default=120, ge=90, le=120)


class IELTSListeningSpeaker(BaseModel):
    id: str
    name: str
    role: str


class IELTSListeningScriptTurn(BaseModel):
    speaker_id: str
    text: str


class IELTSListeningQuestion(BaseModel):
    id: str
    type: IELTSListeningQuestionType
    question: str
    options: list[str] = []
    answer: str
    explanation: str


class IELTSListeningQuestionPublic(BaseModel):
    id: str
    type: IELTSListeningQuestionType
    question: str
    options: list[str] = []


class IELTSListeningAudioState(BaseModel):
    plays_used: int
    play_limit: int


class IELTSListeningAudioRecord(BaseModel):
    path: str | None = None
    plays_used: int = 0
    play_limit: int = 0


class IELTSListeningExercise(BaseModel):
    id: str
    title: str
    mode: IELTSPracticeMode = IELTSPracticeMode.practice
    topic: str
    difficulty: IELTSDifficulty
    accent: IELTSAccent
    speed: IELTSConversationSpeed
    vocabulary_level: IELTSVocabularyLevel
    duration_target_sec: int
    setting: str
    speakers: list[IELTSListeningSpeaker]
    script: list[IELTSListeningScriptTurn]
    key_facts: list[str]
    questions: list[IELTSListeningQuestion]
    generated_by: str = "fallback"
    audio: IELTSListeningAudioRecord | None = None

    def to_public(self) -> "IELTSListeningExercisePublic":
        audio_state = (
            IELTSListeningAudioState(
                plays_used=self.audio.plays_used,
                play_limit=self.audio.play_limit,
            )
            if self.audio is not None
            else None
        )
        return IELTSListeningExercisePublic(
            id=self.id,
            title=self.title,
            mode=self.mode,
            topic=self.topic,
            difficulty=self.difficulty,
            accent=self.accent,
            speed=self.speed,
            vocabulary_level=self.vocabulary_level,
            duration_target_sec=self.duration_target_sec,
            setting=self.setting,
            speakers=self.speakers,
            script=self.script,
            key_facts=self.key_facts,
            questions=[
                IELTSListeningQuestionPublic(
                    id=question.id,
                    type=question.type,
                    question=question.question,
                    options=question.options,
                )
                for question in self.questions
            ],
            generated_by=self.generated_by,
            audio=audio_state,
        )


class IELTSListeningExercisePublic(BaseModel):
    id: str
    title: str
    mode: IELTSPracticeMode = IELTSPracticeMode.practice
    topic: str
    difficulty: IELTSDifficulty
    accent: IELTSAccent
    speed: IELTSConversationSpeed
    vocabulary_level: IELTSVocabularyLevel
    duration_target_sec: int
    setting: str
    speakers: list[IELTSListeningSpeaker]
    script: list[IELTSListeningScriptTurn]
    key_facts: list[str]
    questions: list[IELTSListeningQuestionPublic]
    generated_by: str
    audio: IELTSListeningAudioState | None = None


class IELTSListeningGenerateRequest(BaseModel):
    user_id: str
    preferences: IELTSListeningPreferences


class IELTSListeningGenerateResponse(BaseModel):
    exercise: IELTSListeningExercisePublic
    answer_token: str | None = None


class IELTSListeningAnswer(BaseModel):
    question_id: str
    answer: str


class IELTSListeningSubmitRequest(BaseModel):
    user_id: str
    exercise_id: str
    answer_token: str | None = None
    answers: list[IELTSListeningAnswer]


class IELTSListeningQuestionResult(BaseModel):
    question_id: str
    question: str
    user_answer: str
    correct_answer: str
    correct: bool
    explanation: str


class IELTSListeningSubmitResponse(BaseModel):
    exercise_id: str
    attempt_id: str | None = None
    total_questions: int
    correct_answers: int
    score_percent: float
    feedback_summary: str
    results: list[IELTSListeningQuestionResult]


class IELTSListeningAudioPlayRequest(BaseModel):
    user_id: str


class IELTSListeningAudioPlayResponse(BaseModel):
    audio_url: str
    plays_used: int
    play_limit: int
    plays_remaining: int


class IELTSListeningExerciseRecord(BaseModel):
    id: str
    user_id: str
    title: str
    topic: str
    difficulty: IELTSDifficulty
    accent: IELTSAccent
    speed: IELTSConversationSpeed
    vocabulary_level: IELTSVocabularyLevel
    duration_target_sec: int
    setting: str
    speakers: list[IELTSListeningSpeaker]
    script: list[IELTSListeningScriptTurn]
    key_facts: list[str]
    questions: list[IELTSListeningQuestion]
    generated_by: str
    audio_path: str | None = None
    audio_play_count: int = 0
    audio_play_limit: int = 0
    created_at: str


class IELTSListeningAttemptRecord(BaseModel):
    id: str
    exercise_id: str
    user_id: str
    score_percent: float
    correct_answers: int
    total_questions: int
    feedback_summary: str
    completed_at: str


class IELTSListeningHistoryResponse(BaseModel):
    exercises: list[IELTSListeningAttemptRecord]
