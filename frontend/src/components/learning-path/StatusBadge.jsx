// Renders the status badge for a level
import React from 'react';
import styles from './learning-path.module.css';

const StatusBadge = ({ status }) => {
  let badgeClass = styles.levelTag;
  let text = '';
  if (status === 'done') {
    badgeClass += ' ' + styles.tagDone;
    text = '✓ COMPLETED';
  } else if (status === 'active') {
    badgeClass += ' ' + styles.tagActive;
    text = 'ACTIVE';
  } else {
    badgeClass += ' ' + styles.tagLocked;
    text = 'LOCKED';
  }
  return <div className={badgeClass}>{text}</div>;
};

export default StatusBadge;
