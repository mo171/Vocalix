// Renders a row for each level in the learning path
import React from 'react';
import LevelNode from './LevelNode';
import LevelContent from './LevelContent';
import styles from './learning-path.module.css';


const LevelRow = ({ level, index }) => {
  const isEven = index % 2 === 1;
  return (
    <div className={styles.levelRow + ' ' + (isEven ? styles.levelRowEven : '')}>
      {!isEven && (
        <LevelNode
          status={level.status}
          nodeIcon={level.nodeIcon}
          nodeNum={level.nodeNum}
          nodeStyle={level.nodeStyle}
        />
      )}
      <LevelContent level={level} align={isEven ? 'right' : 'left'} contentStyle={level.contentStyle} />
      {isEven && (
        <LevelNode
          status={level.status}
          nodeIcon={level.nodeIcon}
          nodeNum={level.nodeNum}
          nodeStyle={level.nodeStyle}
        />
      )}
    </div>
  );
};

export default LevelRow;
