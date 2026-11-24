import React from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { 
  Activity, 
  Database, 
  Cpu, 
  FileText, 
  PlusCircle, 
  PlayCircle,
  LayoutDashboard,
  Columns
} from 'lucide-react';
import { setViewMode, setReviewModalOpen } from '../store/investigationSlice';

export default function Navbar({ onNewInvestigation, onLoadDemoScenario }) {
  const dispatch = useDispatch();
  const { llmStatus, viewMode, activeInvestigation, currentRun } = useSelector((state) => state.investigation);

  return (
    <header className="bg-pharma-navy text-white border-b border-slate-700 shadow-sm sticky top-0 z-30">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        
        {/* Brand & Module */}
        <div className="flex items-center space-x-3">
          <div className="bg-sky-500 text-white p-2 rounded-lg shadow-sm">
            <Activity className="h-5 w-5" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <span className="font-bold text-lg tracking-tight">PharmaRCA</span>
              <span className="text-xs bg-sky-950 text-sky-300 font-medium px-2 py-0.5 rounded border border-sky-800">
                API Manufacturing
              </span>
            </div>
            <p className="text-xs text-slate-400">Enterprise AI Root Cause Analysis & CAPA Module</p>
          </div>
        </div>

        {/* Live System & LLM Status Pill */}
        <div className="hidden md:flex items-center space-x-3 bg-slate-800/80 px-3 py-1.5 rounded-full border border-slate-700 text-xs">
          <div className="flex items-center space-x-1.5">
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
            </span>
            <span className="text-slate-300 font-medium">DB:</span>
            <span className="text-emerald-400 font-mono">Neon Postgres</span>
          </div>
          <span className="text-slate-600">|</span>
          <div className="flex items-center space-x-1.5">
            <Cpu className="h-3.5 w-3.5 text-sky-400" />
            <span className="text-slate-300 font-medium">Model:</span>
            <span className="text-sky-300 font-mono font-semibold">
              {currentRun?.model_id || llmStatus?.configured_primary_model || 'llama-3.3-70b-versatile'}
            </span>
            {currentRun?.fallback_used && (
              <span className="bg-amber-900/60 text-amber-300 border border-amber-700 px-1.5 py-0.5 rounded text-[10px] font-bold">
                Fallback
              </span>
            )}
          </div>
          {llmStatus?.app_mode === 'offline_demo' && (
            <span className="bg-amber-900/60 text-amber-300 border border-amber-700 px-2 py-0.5 rounded text-[10px] font-bold">
              OFFLINE DEMO
            </span>
          )}
        </div>

        {/* Action Controls */}
        <div className="flex items-center space-x-2">
          {/* View switcher */}
          <div className="bg-slate-800 p-1 rounded-lg border border-slate-700 flex items-center space-x-1">
            <button
              onClick={() => dispatch(setViewMode('dashboard'))}
              className={`px-3 py-1 rounded text-xs font-medium flex items-center space-x-1 transition ${
                viewMode === 'dashboard' ? 'bg-sky-600 text-white shadow' : 'text-slate-400 hover:text-white'
              }`}
            >
              <LayoutDashboard className="h-3.5 w-3.5" />
              <span>Dashboard</span>
            </button>
            <button
              onClick={() => dispatch(setViewMode('workspace'))}
              className={`px-3 py-1 rounded text-xs font-medium flex items-center space-x-1 transition ${
                viewMode === 'workspace' ? 'bg-sky-600 text-white shadow' : 'text-slate-400 hover:text-white'
              }`}
            >
              <Columns className="h-3.5 w-3.5" />
              <span>RCA Workspace</span>
            </button>
          </div>

          {/* Quick Demo Button */}
          <button
            onClick={onLoadDemoScenario}
            className="hidden lg:flex items-center space-x-1.5 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-medium px-3 py-1.5 rounded-lg shadow-sm transition"
            title="Load Precomputed Synthetic Scenario API-X-014"
          >
            <PlayCircle className="h-4 w-4" />
            <span>Load Scenario (API-X-014)</span>
          </button>

          {/* New Investigation Button */}
          <button
            onClick={onNewInvestigation}
            className="flex items-center space-x-1.5 bg-sky-600 hover:bg-sky-500 text-white text-xs font-medium px-3.5 py-1.5 rounded-lg shadow-sm transition"
          >
            <PlusCircle className="h-4 w-4" />
            <span>New Investigation</span>
          </button>

          {/* Review Signoff Button if in workspace */}
          {viewMode === 'workspace' && activeInvestigation && (
            <button
              onClick={() => dispatch(setReviewModalOpen(true))}
              className="flex items-center space-x-1.5 bg-slate-700 hover:bg-slate-600 text-slate-200 text-xs font-medium px-3 py-1.5 rounded-lg border border-slate-600 transition"
            >
              <FileText className="h-3.5 w-3.5" />
              <span>QA Sign-off</span>
            </button>
          )}
        </div>

      </div>
    </header>
  );
}
