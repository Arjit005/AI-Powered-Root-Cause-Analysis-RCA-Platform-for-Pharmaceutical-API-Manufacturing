import React, { useState, useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { 
  Bot, 
  Sparkles, 
  AlertOctagon, 
  CheckCircle2, 
  RefreshCw, 
  Cpu, 
  ShieldAlert, 
  HelpCircle,
  FileSearch,
  Zap,
  Activity
} from 'lucide-react';
import api from '../api/client';
import { setCurrentRun, setActiveInvestigation } from '../store/investigationSlice';

export default function RightPanel() {
  const dispatch = useDispatch();
  const { activeInvestigation, currentRun, isAnalyzing, llmStatus, sourceDocuments } = useSelector((state) => state.investigation);
  const data = activeInvestigation?.current_data;

  const [pollIntervalId, setPollIntervalId] = useState(null);
  const [triggerError, setTriggerError] = useState(null);

  // Polling logic when analysis is active
  useEffect(() => {
    if (currentRun && (currentRun.status === 'PROCESSING' || currentRun.status === 'QUEUED')) {
      const interval = setInterval(async () => {
        try {
          const res = await api.get(`/investigations/${activeInvestigation.id}/analysis-runs/${currentRun.run_id}`);
          dispatch(setCurrentRun(res.data));

          if (res.data.status === 'COMPLETED' || res.data.status === 'FAILED') {
            clearInterval(interval);
            // Refresh investigation data
            const invRes = await api.get(`/investigations/${activeInvestigation.id}`);
            dispatch(setActiveInvestigation(invRes.data.investigation));
          }
        } catch (err) {
          console.error('Polling error:', err);
          clearInterval(interval);
        }
      }, 1500);

      setPollIntervalId(interval);
      return () => clearInterval(interval);
    }
  }, [currentRun?.run_id, currentRun?.status]);

  const handleTriggerAnalysis = async () => {
    if (!activeInvestigation) return;
    setTriggerError(null);

    const formData = new FormData();
    if (sourceDocuments.length > 0) {
      formData.append('document_id', sourceDocuments[0].id);
    }

    try {
      const res = await api.post(`/investigations/${activeInvestigation.id}/analysis-runs`, formData);
      dispatch(setCurrentRun(res.data));
    } catch (err) {
      console.error('Trigger analysis failed:', err);
      setTriggerError(err.response?.data?.detail || 'Failed to initiate AI analysis.');
    }
  };

  return (
    <div className="h-full flex flex-col bg-white border-l border-slate-200">
      
      {/* Header */}
      <div className="p-3.5 border-b border-slate-200 bg-slate-50 flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <Bot className="w-4 h-4 text-sky-600" />
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-700">AI Quality Assistant</h2>
        </div>
        <span className="flex items-center space-x-1 text-[11px] bg-emerald-100 text-emerald-800 px-2 py-0.5 rounded font-mono font-semibold">
          <Zap className="w-3 h-3 text-emerald-600" />
          <span>Active</span>
        </span>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-5">
        
        {/* Active AI Model Info Card */}
        <div className="bg-slate-50 p-3.5 rounded-xl border border-slate-200 space-y-2">
          <div className="flex items-center justify-between text-xs">
            <span className="text-slate-500 font-medium">Provider:</span>
            <span className="font-semibold text-slate-900 font-mono">
              {currentRun?.provider || llmStatus?.primary_provider || 'Groq'}
            </span>
          </div>
          <div className="flex items-center justify-between text-xs">
            <span className="text-slate-500 font-medium">Active Model:</span>
            <span className="font-semibold text-sky-700 font-mono text-[11px]">
              {currentRun?.model_id || llmStatus?.configured_primary_model || 'openai/gpt-oss-20b'}
            </span>
          </div>
          <div className="flex items-center justify-between text-xs">
            <span className="text-slate-500 font-medium">Source Evidence:</span>
            <span className="font-semibold text-slate-800 font-mono text-[11px]">
              {sourceDocuments.length} Attached Doc{sourceDocuments.length !== 1 ? 's' : ''}
            </span>
          </div>

          {currentRun?.fallback_used && (
            <div className="mt-2 p-2 bg-amber-50 border border-amber-200 rounded text-[11px] text-amber-800">
              <span className="font-bold">Model Fallback Engaged:</span> {currentRun.fallback_reason}
            </div>
          )}
        </div>

        {/* Trigger Button & Status */}
        <div className="space-y-3">
          <button
            onClick={handleTriggerAnalysis}
            disabled={isAnalyzing}
            className={`w-full py-2.5 px-4 rounded-xl text-xs font-bold shadow flex items-center justify-center space-x-2 transition ${
              isAnalyzing 
                ? 'bg-slate-300 text-slate-500 cursor-not-allowed' 
                : 'bg-sky-600 hover:bg-sky-500 text-white'
            }`}
          >
            {isAnalyzing ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin" />
                <span>Analyzing Dossier...</span>
              </>
            ) : (
              <>
                <Sparkles className="w-4 h-4 text-sky-200" />
                <span>Execute AI Investigation</span>
              </>
            )}
          </button>

          {triggerError && (
            <div className="p-2.5 bg-rose-50 border border-rose-200 rounded-lg text-xs text-rose-700">
              {triggerError}
            </div>
          )}

          {/* Polling Progress Stepper & Bar */}
          {isAnalyzing && currentRun && (
            <div className="p-3.5 bg-sky-50/80 rounded-xl border border-sky-200 space-y-3 shadow-xs">
              <div className="flex items-center justify-between text-xs font-semibold text-sky-950">
                <span className="flex items-center space-x-1.5">
                  <RefreshCw className="w-3.5 h-3.5 animate-spin text-sky-600" />
                  <span>{currentRun.current_stage || 'Processing Pipeline...'}</span>
                </span>
                <span className="font-mono text-sky-700">{currentRun.progress_percentage || 25}%</span>
              </div>
              <div className="w-full bg-sky-200/80 rounded-full h-2 overflow-hidden">
                <div 
                  className="bg-sky-600 h-2 rounded-full transition-all duration-500 ease-out" 
                  style={{ width: `${Math.max(currentRun.progress_percentage || 20, 15)}%` }}
                ></div>
              </div>
              <div className="space-y-1.5 pt-1 border-t border-sky-100 text-[11px]">
                <div className="flex items-center space-x-2 text-slate-700">
                  <span className="text-emerald-600 font-bold">✓</span>
                  <span>1. Ingesting Multi-Source Dossier</span>
                </div>
                <div className="flex items-center space-x-2 text-slate-700">
                  <span className={currentRun.progress_percentage >= 35 ? "text-emerald-600 font-bold" : "text-sky-600 animate-pulse font-bold"}>
                    {currentRun.progress_percentage >= 35 ? "✓" : "⟳"}
                  </span>
                  <span>2. Detecting 7 Evidence & Document Gaps</span>
                </div>
                <div className="flex items-center space-x-2 text-slate-700">
                  <span className={currentRun.progress_percentage >= 70 ? "text-emerald-600 font-bold" : "text-slate-400 font-bold"}>
                    {currentRun.progress_percentage >= 70 ? "✓" : "○"}
                  </span>
                  <span>3. Synthesizing 5 Whys & 6M Ishikawa Fishbone</span>
                </div>
                <div className="flex items-center space-x-2 text-slate-700">
                  <span className={currentRun.progress_percentage >= 90 ? "text-emerald-600 font-bold" : "text-slate-400 font-bold"}>
                    {currentRun.progress_percentage >= 90 ? "✓" : "○"}
                  </span>
                  <span>4. Evidence-Linked Hypotheses & CAPA</span>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Missing Information Detection Card (ICH Q7 Compliance) */}
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-4 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800 flex items-center space-x-1.5">
              <AlertOctagon className="w-4 h-4 text-amber-600" />
              <span>Missing Information Detection</span>
            </h3>
            {data?.missing_information?.length > 0 && (
              <span className="text-[10px] font-bold bg-amber-100 text-amber-800 px-1.5 py-0.2 rounded">
                {data.missing_information.length} Gaps
              </span>
            )}
          </div>
          <p className="text-[11px] text-slate-500 leading-normal">
            Automated detection of missing manufacturing records, certificates of analysis, or calibration logs required for full investigation rigor.
          </p>

          <div className="space-y-2">
            {data?.missing_information?.length > 0 ? (
              data.missing_information.map((item) => (
                <div key={item.item_id} className="p-2.5 rounded-lg border border-slate-200 bg-slate-50 text-xs space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-slate-900">{item.item_name}</span>
                    <span className={`text-[9px] font-bold px-1.5 py-0.2 rounded uppercase ${
                      item.criticality === 'High' 
                        ? 'bg-rose-100 text-rose-800' 
                        : item.criticality === 'Medium' 
                        ? 'bg-amber-100 text-amber-800' 
                        : 'bg-slate-200 text-slate-700'
                    }`}>
                      {item.criticality} Priority
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-600 leading-snug">{item.why_needed}</p>
                </div>
              ))
            ) : (
              <p className="text-xs text-slate-400 italic">No missing information detected yet.</p>
            )}
          </div>
        </div>

        {/* Field Provenance Overview */}
        {data?.field_provenances && (
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-4 space-y-2">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800 flex items-center space-x-1.5">
              <Activity className="w-4 h-4 text-sky-600" />
              <span>Field Provenance Audit</span>
            </h3>
            <div className="grid grid-cols-2 gap-2 text-center pt-1">
              <div className="p-2 bg-sky-50 rounded border border-sky-200">
                <span className="text-sm font-bold text-sky-700 block">
                  {Object.values(data.field_provenances).filter(p => !p.is_user_modified).length}
                </span>
                <span className="text-[10px] text-slate-500 uppercase font-semibold">AI Extracted</span>
              </div>
              <div className="p-2 bg-amber-50 rounded border border-amber-200">
                <span className="text-sm font-bold text-amber-700 block">
                  {Object.values(data.field_provenances).filter(p => p.is_user_modified).length}
                </span>
                <span className="text-[10px] text-slate-500 uppercase font-semibold">User Modified</span>
              </div>
            </div>
          </div>
        )}

      </div>

    </div>
  );
}
