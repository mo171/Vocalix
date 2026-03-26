"use client";
// Main container for the Learning Path section

import React from 'react';
import LevelRow from './LevelRow';
import PathLine from './PathLine';
import styles from './learning-path.module.css';
import { usePathLineProgress } from '@/hooks/usePathLineProgress';

// Exact data and structure from index.html
export const levels = [
  {
    id: 1,
    status: 'done',
    nodeIcon: '✅',
    nodeNum: 'DONE',
    tag: '✓ Completed',
    tagClass: 'tag-done',
    title: '🌱 First Words',
    desc: 'Basic greetings, self-introductions, and everyday phrases. Perfect for absolute beginners.',
    xp: '+200 XP earned',
    xpIcon: '⚡',
    xpColor: '',
    contentStyle: {},
    nodeStyle: {},
  },
  {
    id: 2,
    status: 'done',
    nodeIcon: '✅',
    nodeNum: 'DONE',
    tag: '✓ Completed',
    tagClass: 'tag-done',
    title: '💬 Small Talk Champion',
    desc: 'Weather, hobbies, weekends. Nail casual conversations with confidence and natural flow.',
    xp: '+350 XP earned',
    xpIcon: '⚡',
    xpColor: '',
    contentStyle: {},
    nodeStyle: {},
  },
  {
    id: 3,
    status: 'active',
    nodeIcon: '⚔️',
    nodeNum: 'ACTIVE',
    tag: '▶ Current Level',
    tagClass: 'tag-active',
    title: '🎤 Conversation Warrior',
    desc: 'Deep discussions, opinions, storytelling. Tackle complex topics with an AI conversation partner.',
    xp: 'Earn up to +500 XP',
    xpIcon: '⚡',
    xpColor: 'var(--primary)',
    contentStyle: { borderColor: 'var(--primary)', borderWidth: 2 },
    nodeStyle: {},
  },
  {
    id: 4,
    status: 'locked',
    nodeIcon: '🔒',
    nodeNum: 'LOCKED',
    tag: '🔒 Locked',
    tagClass: 'tag-locked',
    title: '💼 Boardroom Boss',
    desc: 'Emails, meetings, presentations. Dominate the professional English scene and impress colleagues.',
    xp: '+700 XP available',
    xpIcon: '⚡',
    xpColor: 'var(--outline)',
    contentStyle: { opacity: 0.7 },
    nodeStyle: { filter: 'grayscale(1)' },
  },
  {
    id: 5,
    status: 'locked',
    nodeIcon: '🔒',
    nodeNum: 'LOCKED',
    tag: '🔒 Locked',
    tagClass: 'tag-locked',
    title: '🏅 IELTS Legend',
    desc: 'Timed mock tests, AI scoring, examiner feedback. Crush the IELTS speaking band 7+.',
    xp: '+1,200 XP available',
    xpIcon: '⚡',
    xpColor: 'var(--outline)',
    contentStyle: { opacity: 0.5 },
    nodeStyle: { filter: 'grayscale(1)' },
  },
];


const LearningPathSection = () => {
  const [containerRef, progress] = usePathLineProgress();
  return (
    <section className={styles.levelsSection} id="path">
      <div className={styles.levelsInner}>
        <div className={styles.levelsHeader}>
          <div className={styles.sectionTag}>📖 Learning Path</div>
          <h2>Your Journey to Fluency</h2>
          <p>Complete levels, earn XP, unlock new challenges. Every step gets you closer to speaking English like a native.</p>
        </div>
        <div className={styles.pathContainer} ref={containerRef}>
          <PathLine levels={levels} scrollProgress={progress} />
          {levels.map((level, idx) => (
            <LevelRow key={level.id} level={level} index={idx} />
          ))}
        </div>
      </div>
    </section>
  );
};

export default LearningPathSection;
