"use client";
import React from 'react';
import LevelNode from './LevelNode';
import LevelContent from './LevelContent';
import styles from './learning-path.module.css';

// Import the same levels data as desktop

import { levels } from './LearningPathSection';
import PathLineMobile from './PathLineMobile';

const LearningPathSectionMobile = () => (
  <section className={styles.levelsSection} id="path">
    <div className={styles.levelsInner}>
      <div className={styles.levelsHeader}>
        <div className={styles.sectionTag}>📖 Learning Path</div>
        <h2>Your Journey to Fluency</h2>
        <p>Complete levels, earn XP, unlock new challenges. Every step gets you closer to speaking English like a native.</p>
      </div>
      <div className={styles.pathContainer} style={{ position: 'relative' }}>
        <PathLineMobile levels={levels} />
        {/* No alternation: always node above card */}
        {levels.map((level) => (
          <div className={styles.levelRow} key={level.id} style={{ flexDirection: 'column', alignItems: 'stretch', gap: 12, marginBottom: 32, position: 'relative' }}>
            <LevelNode
              status={level.status}
              nodeIcon={level.nodeIcon}
              nodeNum={level.nodeNum}
              nodeStyle={level.nodeStyle}
            />
            <LevelContent level={level} align="left" contentStyle={level.contentStyle} />
          </div>
        ))}
      </div>
    </div>
  </section>
);

export default LearningPathSectionMobile;
