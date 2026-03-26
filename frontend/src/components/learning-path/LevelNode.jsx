// Renders the circular node for a level (done/active/locked)
import React from 'react';
import styles from './learning-path.module.css';


const LevelNode = ({ status, nodeIcon, nodeNum, nodeStyle }) => {
  let nodeClass = styles.levelNode;
  if (status === 'done') nodeClass += ' ' + styles.levelNodeDone;
  else if (status === 'active') nodeClass += ' ' + styles.levelNodeActive;
  else nodeClass += ' ' + styles.levelNodeLocked;

  return (
    <div className={nodeClass} style={nodeStyle}>
      <div className={styles.levelNodeIcon}>{nodeIcon}</div>
      <div className={styles.levelNodeNum}>{nodeNum}</div>
    </div>
  );
};

export default LevelNode;
