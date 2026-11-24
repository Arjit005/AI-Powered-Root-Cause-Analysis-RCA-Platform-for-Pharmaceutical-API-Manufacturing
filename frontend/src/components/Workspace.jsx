import React from 'react';
import LeftPanel from './LeftPanel';
import CenterPanel from './CenterPanel';
import RightPanel from './RightPanel';

export default function Workspace() {
  return (
    <div className="flex-1 flex flex-col md:flex-row h-[calc(100vh-4rem)] overflow-hidden">
      
      {/* Left Panel: Document Ingestion & Page Evidence (approx 28% width) */}
      <div className="w-full md:w-80 lg:w-[28%] h-full flex-shrink-0 no-print">
        <LeftPanel />
      </div>

      {/* Center Panel: Interactive RCA Form & Investigation Details (approx 48% width) */}
      <div className="w-full md:flex-1 h-full flex-shrink-0 print:w-full">
        <CenterPanel />
      </div>

      {/* Right Panel: Active AI Assistant & Missing Info (approx 24% width) */}
      <div className="w-full md:w-80 lg:w-[24%] h-full flex-shrink-0 no-print">
        <RightPanel />
      </div>

    </div>
  );
}
