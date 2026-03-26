import React from 'react';
import styles from './learning-path.module.css';

const PathLineMobile = ({ levels }) => {
  // Progress: done levels out of total
  const fill = (levels.filter(l => l.status === 'done').length / levels.length);
  return (
    <div className={styles.pathLine} style={{ left: 30, right: 'auto', top: 0, bottom: 0, height: '100%', width: 4, position: 'absolute', zIndex: 0 }}>
      <div className={styles.pathLineFill} style={{ height: `${fill * 100}%` }} />
    </div>
  );
};

export default PathLineMobile;
