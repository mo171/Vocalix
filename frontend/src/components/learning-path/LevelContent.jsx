// Renders the content for a level (title, desc, XP, status)
import React from 'react';
import StatusBadge from './StatusBadge';
import styles from './learning-path.module.css';


const LevelContent = ({ level, align, contentStyle }) => (
  <div
    className={styles.levelContent}
    style={{ textAlign: align, maxWidth: 420, ...contentStyle }}
  >
    <span className={styles.levelTag + ' ' + styles[level.tagClass]}>{level.tag}</span>
    <div className={styles.levelTitle}>{level.title}</div>
    <div className={styles.levelDesc}>{level.desc}</div>
    <div
      className={styles.levelXpReward}
      style={level.xpColor ? { color: level.xpColor } : {}}
    >
      {level.xpIcon} {level.xp}
    </div>
  </div>
);

export default LevelContent;
