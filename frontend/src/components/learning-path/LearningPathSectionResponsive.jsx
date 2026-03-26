"use client";
import React from 'react';
import { useIsMobile } from '@/hooks/useIsMobile';
import LearningPathSection from './LearningPathSection';
import LearningPathSectionMobile from './LearningPathSectionMobile';

const LearningPathSectionResponsive = () => {
  const isMobile = useIsMobile();
  return isMobile ? <LearningPathSectionMobile /> : <LearningPathSection />;
};

export default LearningPathSectionResponsive;
