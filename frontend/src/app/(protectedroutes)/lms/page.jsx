'use client'

import { useState } from 'react'
import Link from 'next/link'
import { beginner_plan } from './(data)/Beginner'
import { intermediate_plan } from './(data)/Intermedaite'
import { advanced_plan } from './(data)/Advance'

// ─── Icons ────────────────────────────────────────────────────────────────────

function MicIcon({ className }) {
    return (
        <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M12 2a3 3 0 0 1 3 3v7a3 3 0 0 1-6 0V5a3 3 0 0 1 3-3z" />
            <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
            <line x1="12" y1="19" x2="12" y2="22" />
            <line x1="8" y1="22" x2="16" y2="22" />
        </svg>
    )
}

function BookIcon({ className }) {
    return (
        <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20" />
            <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z" />
        </svg>
    )
}

function PencilIcon({ className }) {
    return (
        <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7" />
            <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z" />
        </svg>
    )
}

function HeadphonesIcon({ className }) {
    return (
        <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M3 18v-6a9 9 0 0 1 18 0v6" />
            <path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z" />
        </svg>
    )
}

function LockIcon({ className }) {
    return (
        <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <rect x="3" y="11" width="18" height="11" rx="2" ry="2" />
            <path d="M7 11V7a5 5 0 0 1 10 0v4" />
        </svg>
    )
}

function CheckIcon({ className }) {
    return (
        <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
            <polyline points="20 6 9 17 4 12" />
        </svg>
    )
}

function ChevronDownIcon({ className }) {
    return (
        <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <polyline points="6 9 12 15 18 9" />
        </svg>
    )
}

function PlayIcon({ className }) {
    return (
        <svg className={className} viewBox="0 0 24 24" fill="currentColor">
            <polygon points="5 3 19 12 5 21 5 3" />
        </svg>
    )
}

function StarIcon({ className }) {
    return (
        <svg className={className} viewBox="0 0 24 24" fill="currentColor">
            <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />
        </svg>
    )
}

function ZapIcon({ className }) {
    return (
        <svg className={className} viewBox="0 0 24 24" fill="currentColor">
            <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
        </svg>
    )
}

// ─── Constants ────────────────────────────────────────────────────────────────

const LEVELS = [
    { key: 'Beginner', plan: beginner_plan, color: '#8b5cf6', bg: '#f3f0ff', cta: '#7c3aed' },
    { key: 'Intermediate', plan: intermediate_plan, color: '#7c3aed', bg: '#ede9fe', cta: '#6d28d9' },
    { key: 'Advanced', plan: advanced_plan, color: '#f59e0b', bg: '#fef3c7', cta: '#d97706' },
]

const SKILL_CONFIG = {
    speaking: { Icon: MicIcon, color: '#7c3aed', bg: '#ede9fe', label: 'Speaking' },
    reading: { Icon: BookIcon, color: '#0369a1', bg: '#e0f2fe', label: 'Reading' },
    writing: { Icon: PencilIcon, color: '#b45309', bg: '#fef3c7', label: 'Writing' },
    listening: { Icon: HeadphonesIcon, color: '#047857', bg: '#d1fae5', label: 'Listening' },
}

const LEVEL_GRADIENTS = {
    Beginner: 'linear-gradient(135deg, #8b5cf6 0%, #6366f1 100%)',
    Intermediate: 'linear-gradient(135deg, #7c3aed 0%, #4a40e0 100%)',
    Advanced: 'linear-gradient(135deg, #f59e0b 0%, #ef4444 100%)',
}

const LEVEL_CEFR = {
    Beginner: 'A1 – A2',
    Intermediate: 'B1 – B2',
    Advanced: 'C1 – C2',
}

// ─── Sub-components ───────────────────────────────────────────────────────────

function LevelTab({ level, active, color, onClick }) {
    return (
        <button
            onClick={onClick}
            className="relative px-5 py-3 text-sm font-semibold transition-all duration-200 whitespace-nowrap focus:outline-none"
            style={{ color: active ? color : '#6b7280' }}
        >
            {level}
            {active && (
                <span
                    className="absolute bottom-0 left-0 right-0 h-0.5 rounded-full"
                    style={{ background: color }}
                />
            )}
        </button>
    )
}

function LessonRow({ lesson, isLocked }) {
    const config = SKILL_CONFIG[lesson.type] || SKILL_CONFIG.speaking
    const { Icon } = config

    const content = (
        <div
            className={`group flex items-center gap-3 rounded-xl px-3.5 py-3 transition-all duration-150 ${isLocked
                ? 'opacity-45 cursor-not-allowed'
                : 'hover:bg-surface-low cursor-pointer border border-transparent hover:border-border'
                }`}
        >
            <div
                className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg"
                style={{ background: config.bg }}
            >
                <Icon className="h-3.5 w-3.5" style={{ color: config.color }} />
            </div>

            <div className="min-w-0 flex-1">
                <p className="text-sm font-semibold truncate leading-tight text-on-surface">
                    {lesson.title}
                </p>
                <p className="text-xs text-on-surface-variant mt-0.5">
                    {lesson.objectives} objectives · {config.label}
                </p>
            </div>

            <div className="flex items-center gap-2 shrink-0">
                <span className="flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-bold" style={{ background: '#eef0ff', color: '#4a40e0' }}>
                    <StarIcon className="h-2.5 w-2.5" />
                    +{lesson.xp}
                </span>
                {lesson.completed ? (
                    <div className="flex h-6 w-6 items-center justify-center rounded-full bg-emerald-500">
                        <CheckIcon className="h-3 w-3 text-white" />
                    </div>
                ) : isLocked ? (
                    <div className="flex h-6 w-6 items-center justify-center rounded-full bg-surface-highest">
                        <LockIcon className="h-3 w-3 text-on-surface-variant" />
                    </div>
                ) : (
                    <div className="flex h-6 w-6 items-center justify-center rounded-full opacity-0 group-hover:opacity-100 transition-opacity" style={{ background: '#4a40e0' }}>
                        <PlayIcon className="h-2.5 w-2.5 text-white ml-px" />
                    </div>
                )}
            </div>
        </div>
    )

    if (!isLocked) {
        return <Link href={`/lms/${lesson.id}`} className="block">{content}</Link>
    }

    return content
}

function SectionCard({ section, index, isOpen, onToggle, accentColor }) {
    const isLocked = !section.unlocked
    const completedCount = section.lessons.filter(l => l.completed).length
    const progress = Math.round((completedCount / section.lessonCount) * 100)

    return (
        <div
            className={`flex flex-col rounded-2xl border transition-all duration-200 overflow-hidden ${isLocked
                ? 'border-border bg-white/50 opacity-60'
                : 'border-border bg-white shadow-sm hover:shadow-md hover:-translate-y-px'
                }`}
            style={{ transition: 'box-shadow 0.2s ease, transform 0.15s ease, opacity 0.2s' }}
        >
            {/* Thin accent top bar on unlocked sections */}
            {!isLocked && (
                <div className="h-0.5 w-full" style={{ background: isOpen ? accentColor : '#e5e7eb' }} />
            )}

            {/* Header */}
            <button
                onClick={onToggle}
                disabled={isLocked}
                className="w-full flex items-start gap-3.5 p-5 text-left disabled:cursor-not-allowed focus:outline-none"
            >
                {/* Number bubble */}
                <div
                    className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl text-sm font-bold font-display mt-0.5"
                    style={
                        isLocked
                            ? { background: '#f3f4f6', color: '#9ca3af' }
                            : { background: isOpen ? accentColor : '#eef0ff', color: isOpen ? '#fff' : accentColor }
                    }
                >
                    {isLocked ? <LockIcon className="h-4 w-4" /> : index + 1}
                </div>

                {/* Title block */}
                <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 flex-wrap mb-0.5">
                        <h3 className="font-bold text-on-surface font-display text-[15px] leading-tight">
                            {section.title}
                        </h3>
                    </div>
                    <p className="text-xs text-on-surface-variant leading-snug line-clamp-2 mb-2">
                        {section.description}
                    </p>
                    {/* Progress + lesson count row */}
                    <div className="flex items-center gap-2">
                        <span className="text-xs font-medium text-on-surface-variant">
                            {section.lessonCount} lessons
                        </span>
                        {!isLocked && completedCount > 0 && (
                            <>
                                <span className="text-on-surface-variant text-xs">·</span>
                                <span className="text-xs font-semibold" style={{ color: accentColor }}>
                                    {completedCount}/{section.lessonCount} done
                                </span>
                                <div className="flex-1 h-1 rounded-full bg-surface-low overflow-hidden max-w-16">
                                    <div className="h-full rounded-full" style={{ width: `${progress}%`, background: accentColor }} />
                                </div>
                            </>
                        )}
                    </div>
                </div>

                {/* Chevron */}
                {!isLocked && (
                    <ChevronDownIcon
                        className={`h-4 w-4 shrink-0 text-on-surface-variant transition-transform duration-200 mt-1`}
                        style={{ transform: isOpen ? 'rotate(180deg)' : 'rotate(0deg)' }}
                    />
                )}
            </button>

            {/* Lesson list */}
            {isOpen && !isLocked && (
                <div className="border-t border-border px-4 pb-4 pt-2 space-y-1">
                    {section.lessons.map((lesson, idx) => {
                        const isLessonLocked = !section.unlocked || section.lessons.slice(0, idx).some(l => !l.completed);
                        return (
                            <LessonRow key={lesson.id} lesson={lesson} isLocked={isLessonLocked} />
                        )
                    })}
                </div>
            )}
        </div>
    )
}

// ─── Main Page ────────────────────────────────────────────────────────────────

export default function LmsPage() {
    const [activeLevel, setActiveLevel] = useState('Beginner')
    const [openSections, setOpenSections] = useState({ b1: true })

    const activeLevelData = LEVELS.find(l => l.key === activeLevel)
    const currentPlan = activeLevelData?.plan
    const accentColor = activeLevelData?.color || '#4a40e0'

    const handleLevelChange = (level) => {
        setActiveLevel(level)
        const plan = LEVELS.find(l => l.key === level)?.plan
        if (plan) {
            const firstId = plan.sections[0]?.id
            setOpenSections(firstId ? { [firstId]: true } : {})
        }
    }

    const toggleSection = (id) => {
        setOpenSections(prev => ({ ...prev, [id]: !prev[id] }))
    }

    const nextLesson = currentPlan?.sections
        .filter(s => s.unlocked)
        .flatMap(s => s.lessons)
        .find(l => !l.completed)

    const totalXP = currentPlan?.sections
        .flatMap(s => s.lessons)
        .filter(l => l.completed)
        .reduce((sum, l) => sum + l.xp, 0) || 0

    const totalLessons = currentPlan?.sections.flatMap(s => s.lessons).length || 0

    return (
        <div className="flex flex-col min-h-screen overflow-y-auto" style={{ background: '#f5f6ff' }}>

            {/* ── Topbar ── */}
            <header className="sticky top-0 z-20 border-b border-border bg-white/90 backdrop-blur-md">
                <div className="flex h-14 items-center justify-between px-4 sm:px-6 lg:px-8">
                    <h1 className="text-base font-bold text-on-surface font-display tracking-tight">
                        Learning Path
                    </h1>
                    <nav className="flex items-center">
                        {LEVELS.map(({ key, color }) => (
                            <LevelTab
                                key={key}
                                level={key}
                                active={activeLevel === key}
                                color={color}
                                onClick={() => handleLevelChange(key)}
                            />
                        ))}
                    </nav>
                </div>
            </header>

            {/* ── Body ── */}
            <div className="flex-1 px-4 py-6 sm:px-6 lg:px-8">

                {/* ── Hero header card ── */}
                {currentPlan && (
                    <div
                        className="relative overflow-hidden rounded-2xl mb-6 p-6 text-white animate-in fade-in duration-300"
                        style={{ background: LEVEL_GRADIENTS[activeLevel] }}
                    >
                        {/* Decorative circles */}
                        <div className="absolute -right-10 -top-10 h-48 w-48 rounded-full bg-white/10" />
                        <div className="absolute -right-4 top-12 h-24 w-24 rounded-full bg-white/10" />

                        <div className="relative flex flex-wrap items-center justify-between gap-4">
                            <div>
                                <div className="flex items-center gap-2 mb-2">
                                    <span className="rounded-full bg-white/20 px-3 py-1 text-xs font-bold backdrop-blur-sm">
                                        {LEVEL_CEFR[activeLevel]}
                                    </span>
                                    <span className="text-white/70 text-xs font-medium">
                                        {currentPlan.totalSections} sections · {totalLessons} lessons
                                    </span>
                                </div>
                                <h2 className="text-2xl font-black font-display leading-tight">
                                    {currentPlan.level} English
                                </h2>
                                <p className="text-white/80 text-sm mt-1">
                                    {currentPlan.completedSections} of {currentPlan.totalSections} sections completed
                                </p>
                            </div>

                            {/* Stats */}
                            <div className="flex gap-4">
                                <div className="rounded-2xl bg-white/15 backdrop-blur-sm px-4 py-3 text-center">
                                    <div className="text-2xl font-black font-display">{currentPlan.progressPercent}%</div>
                                    <div className="text-white/70 text-[11px] font-medium mt-0.5">Progress</div>
                                </div>
                                <div className="rounded-2xl bg-white/15 backdrop-blur-sm px-4 py-3 text-center">
                                    <div className="text-2xl font-black font-display flex items-center gap-1">
                                        <ZapIcon className="h-5 w-5" />{totalXP}
                                    </div>
                                    <div className="text-white/70 text-[11px] font-medium mt-0.5">XP Earned</div>
                                </div>
                            </div>
                        </div>

                        {/* Progress bar */}
                        <div className="relative mt-4 h-2 w-full overflow-hidden rounded-full bg-white/20">
                            <div
                                className="h-full rounded-full bg-white/90 transition-all duration-700"
                                style={{ width: `${currentPlan.progressPercent}%` }}
                            />
                        </div>
                    </div>
                )}

                {/* ── Section grid — 2 columns on desktop ── */}
                <div className="grid grid-cols-1 gap-4 lg:grid-cols-2 animate-in fade-in slide-in-from-bottom-2 duration-400">
                    {currentPlan?.sections.map((section, index) => {
                        const isSectionLocked = !section.unlocked || currentPlan.sections.slice(0, index).some(s => s.lessons.some(l => !l.completed));
                        const sectionWithLock = { ...section, unlocked: !isSectionLocked };
                        return (
                            <SectionCard
                                key={sectionWithLock.id}
                                section={sectionWithLock}
                                index={index}
                                isOpen={!!openSections[sectionWithLock.id]}
                                onToggle={() => toggleSection(sectionWithLock.id)}
                                accentColor={accentColor}
                            />
                        )
                    })}
                </div>

                {/* ── Bottom CTA ── */}
                <div className="mt-6 flex justify-center pb-8">
                    {nextLesson ? (
                        <Link
                            href={`/lms/${nextLesson.id}`}
                            className="flex items-center gap-2.5 rounded-2xl px-8 py-4 font-bold text-white text-sm shadow-lg hover:-translate-y-0.5 active:translate-y-0 focus:outline-none transition-all duration-200"
                            style={{
                                background: LEVEL_GRADIENTS[activeLevel],
                                boxShadow: `0 8px 24px ${accentColor}40`,
                            }}
                        >
                            <PlayIcon className="h-4 w-4" />
                            Continue Learning
                        </Link>
                    ) : (
                        <button
                            className="flex items-center gap-2.5 rounded-2xl px-8 py-4 font-bold text-white text-sm shadow-lg opacity-80 cursor-not-allowed"
                            style={{
                                background: LEVEL_GRADIENTS[activeLevel],
                                boxShadow: `0 8px 24px ${accentColor}40`,
                            }}
                            disabled
                        >
                            <PlayIcon className="h-4 w-4" />
                            All Lessons Complete 🎉
                        </button>
                    )}
                </div>
            </div>
        </div>
    )
}
