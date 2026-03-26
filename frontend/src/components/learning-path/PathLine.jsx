// Renders the vertical progress line for the learning path
import React from 'react';
import styles from './learning-path.module.css';


const PathLine = ({ levels, scrollProgress }) => {
  // If scrollProgress is provided, use it; else fallback to completed levels
  const fallback = (levels.filter(l => l.status === 'done').length / levels.length);
  const fill = typeof scrollProgress === 'number' ? scrollProgress : fallback;
  return (
    <div className={styles.pathLine}>
      <div className={styles.pathLineFill} style={{ height: `${fill * 100}%` }} />
    </div>
  );
};

export default PathLine;
