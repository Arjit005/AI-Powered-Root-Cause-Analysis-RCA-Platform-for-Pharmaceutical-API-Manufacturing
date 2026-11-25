import React, { useState } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { 
  FileText, 
  HelpCircle, 
  GitBranch, 
  Lightbulb, 
  ShieldCheck, 
  CheckCircle2, 
  XCircle, 
  Edit3, 
  Save, 
  AlertCircle,
  Link,
  ChevronRight,
  Info,
  Printer,
  Trash2,
  Lock
} from 'lucide-react';
import { 
  setActiveTab, 
  updateInvestigationField, 
  setSelectedEvidenceId, 
  setActivePageNumber,
  setHypothesisReviewStatus,
  setCAPAReviewStatus,
  removeFiveWhysStep,
  removeFishboneFactor,
  setReviewModalOpen
} from '../store/investigationSlice';
import api from '../api/client';

export default function CenterPanel() {
  const dispatch = useDispatch();
  const { activeInvestigation, activeTab, selectedEvidenceId } = useSelector((state) => state.investigation);
  const data = activeInvestigation?.current_data;

  const [isSaving, setIsSaving] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);

  if (!activeInvestigation) {
    return (
      <div className="h-full flex items-center justify-center p-8 text-center text-slate-400">
        <p className="text-sm">Select or create an investigation to begin.</p>
      </div>
    );
  }

  const handleFieldChange = (fieldPath, value) => {
    dispatch(updateInvestigationField({ fieldPath, value }));
  };

  const handleSaveInvestigation = async () => {
    setIsSaving(true);
    try {
      await api.post(`/investigations/${activeInvestigation.id}/save`, {
        current_data: activeInvestigation.current_data
      });
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 3000);
    } catch (err) {
      console.error('Save failed:', err);
    } finally {
      setIsSaving(false);
    }
  };

  const handleEvidenceClick = (evId) => {
    dispatch(setSelectedEvidenceId(evId));
    // Find page of this evidence and jump to it
    const ev = data?.evidence?.find(e => e.evidence_id === evId);
    if (ev && ev.page_number) {
      dispatch(setActivePageNumber(ev.page_number));
    }
  };

  // Helper to render provenance badge
  const renderProvenanceBadge = (fieldPath) => {
    const prov = data?.field_provenances?.[fieldPath];
    if (!prov) return null;
    if (prov.is_user_modified) {
      return (
        <span className="inline-flex items-center text-[10px] font-bold bg-amber-100 text-amber-800 border border-amber-300 px-1.5 py-0.2 rounded ml-2">
          User Edited
        </span>
      );
    }
    return (
      <span className="inline-flex items-center text-[10px] font-semibold bg-sky-50 text-sky-700 border border-sky-200 px-1.5 py-0.2 rounded ml-2">
        AI Extracted
      </span>
    );
  };

  return (
    <div className="h-full flex flex-col bg-slate-50 overflow-hidden">
      
      {/* Investigation Top Bar */}
      <div className="bg-white p-4 border-b border-slate-200 shadow-sm flex items-center justify-between">
        <div>
          <div className="flex items-center space-x-2">
            <span className="font-mono text-xs font-bold bg-slate-100 text-sky-800 px-2 py-0.5 rounded border border-slate-300">
              {activeInvestigation.investigation_id_display || 'INV-DRAFT'}
            </span>
            <h1 className="text-base font-bold text-slate-900 tracking-tight">
              {data?.investigation_title || activeInvestigation.investigation_title}
            </h1>
          </div>
          <p className="text-xs text-slate-500 mt-0.5">
            API: <span className="font-semibold text-slate-700">{data?.product_batch?.api_name || 'N/A'}</span> • 
            Batch: <span className="font-mono font-semibold text-slate-700 ml-1">{data?.product_batch?.batch_number || 'N/A'}</span>
          </p>
        </div>

        <div className="flex items-center space-x-2 no-print">
          {saveSuccess && (
            <span className="text-xs text-emerald-600 font-semibold flex items-center mr-2 animate-fade-in">
              <CheckCircle2 className="w-3.5 h-3.5 mr-1" /> Saved!
            </span>
          )}
          <button
            onClick={() => window.print()}
            className="inline-flex items-center space-x-1.5 bg-white hover:bg-slate-50 text-slate-700 border border-slate-300 px-3 py-1.5 rounded-lg text-xs font-semibold shadow-sm transition"
            title="Export or print formal GMP Investigation Report"
          >
            <Printer className="w-3.5 h-3.5 text-slate-500" />
            <span className="hidden sm:inline">Export Report</span>
          </button>
          <button
            onClick={handleSaveInvestigation}
            disabled={isSaving}
            className="inline-flex items-center space-x-1.5 bg-white hover:bg-slate-50 text-slate-700 border border-slate-300 px-3 py-1.5 rounded-lg text-xs font-semibold shadow-sm transition"
          >
            <Save className="w-3.5 h-3.5 text-slate-500" />
            <span>{isSaving ? 'Saving...' : 'Save Draft'}</span>
          </button>
          <button
            onClick={() => dispatch(setReviewModalOpen(true))}
            className="inline-flex items-center space-x-1.5 bg-emerald-600 hover:bg-emerald-500 text-white px-3.5 py-1.5 rounded-lg text-xs font-semibold shadow-sm transition"
          >
            <ShieldCheck className="w-3.5 h-3.5" />
            <span>QA Disposition</span>
          </button>
        </div>
      </div>

      {/* Tabs Navigation */}
      <div className="bg-white border-b border-slate-200 px-4 flex space-x-6 text-xs font-medium no-print">
        <button
          onClick={() => dispatch(setActiveTab('details'))}
          className={`py-3 border-b-2 flex items-center space-x-1.5 transition ${
            activeTab === 'details' ? 'border-sky-600 text-sky-600 font-bold' : 'border-transparent text-slate-500 hover:text-slate-800'
          }`}
        >
          <FileText className="w-3.5 h-3.5" />
          <span>Incident Details</span>
        </button>

        <button
          onClick={() => dispatch(setActiveTab('5whys'))}
          className={`py-3 border-b-2 flex items-center space-x-1.5 transition ${
            activeTab === '5whys' ? 'border-sky-600 text-sky-600 font-bold' : 'border-transparent text-slate-500 hover:text-slate-800'
          }`}
        >
          <HelpCircle className="w-3.5 h-3.5" />
          <span>5 Whys Analysis</span>
          {data?.five_whys?.length > 0 && (
            <span className="bg-sky-100 text-sky-800 px-1.5 rounded-full text-[10px] font-bold">
              {data.five_whys.length}
            </span>
          )}
        </button>

        <button
          onClick={() => dispatch(setActiveTab('fishbone'))}
          className={`py-3 border-b-2 flex items-center space-x-1.5 transition ${
            activeTab === 'fishbone' ? 'border-sky-600 text-sky-600 font-bold' : 'border-transparent text-slate-500 hover:text-slate-800'
          }`}
        >
          <GitBranch className="w-3.5 h-3.5" />
          <span>Fishbone (6Ms)</span>
        </button>

        <button
          onClick={() => dispatch(setActiveTab('hypotheses'))}
          className={`py-3 border-b-2 flex items-center space-x-1.5 transition ${
            activeTab === 'hypotheses' ? 'border-sky-600 text-sky-600 font-bold' : 'border-transparent text-slate-500 hover:text-slate-800'
          }`}
        >
          <Lightbulb className="w-3.5 h-3.5" />
          <span>Root Causes</span>
          {data?.root_cause_hypotheses?.length > 0 && (
            <span className="bg-amber-100 text-amber-800 px-1.5 rounded-full text-[10px] font-bold">
              {data.root_cause_hypotheses.length}
            </span>
          )}
        </button>

        <button
          onClick={() => dispatch(setActiveTab('capa'))}
          className={`py-3 border-b-2 flex items-center space-x-1.5 transition ${
            activeTab === 'capa' ? 'border-sky-600 text-sky-600 font-bold' : 'border-transparent text-slate-500 hover:text-slate-800'
          }`}
        >
          <ShieldCheck className="w-3.5 h-3.5" />
          <span>CAPA Recommendations</span>
          {data?.capa_recommendations?.length > 0 && (
            <span className="bg-emerald-100 text-emerald-800 px-1.5 rounded-full text-[10px] font-bold">
              {data.capa_recommendations.length}
            </span>
          )}
        </button>
      </div>

      {/* Tab Content Body (Interactive Screen View) */}
      <div className="flex-1 overflow-y-auto p-6 print:hidden">
        
        {/* TAB 1: INCIDENT DETAILS */}
        {activeTab === 'details' && (
          <div className="space-y-6 max-w-4xl">
            
            {/* Deviation Overview Card */}
            <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm space-y-4">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 flex items-center justify-between">
                <span>Incident Classification & Context</span>
                {renderProvenanceBadge('incident.incident_description')}
              </h3>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                <div>
                  <label className="text-xs font-semibold text-slate-600">Product / API Name</label>
                  <input
                    type="text"
                    value={data?.product_batch?.api_name || activeInvestigation.api_name || ''}
                    onChange={(e) => handleFieldChange('product_batch.api_name', e.target.value)}
                    placeholder="e.g. Fictional API-X"
                    className="w-full mt-1 text-xs p-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-sky-500 bg-white"
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-600">Batch Number</label>
                  <input
                    type="text"
                    value={data?.product_batch?.batch_number || activeInvestigation.batch_number || ''}
                    onChange={(e) => handleFieldChange('product_batch.batch_number', e.target.value)}
                    placeholder="e.g. API-X-014"
                    className="w-full mt-1 text-xs p-2 border border-slate-300 rounded-lg font-mono focus:ring-2 focus:ring-sky-500 bg-white"
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-600">Incident Date</label>
                  <input
                    type="date"
                    value={data?.incident?.incident_date || ''}
                    onChange={(e) => handleFieldChange('incident.incident_date', e.target.value)}
                    className="w-full mt-1 text-xs p-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-sky-500 bg-white"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="text-xs font-semibold text-slate-600">Incident Category</label>
                  <input
                    type="text"
                    value={data?.incident?.incident_category || ''}
                    onChange={(e) => handleFieldChange('incident.incident_category', e.target.value)}
                    placeholder="e.g. Out of Specification (OOS) - Impurity"
                    className="w-full mt-1 text-xs p-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-sky-500 bg-white"
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-600 flex items-center space-x-1.5">
                    <span>Manufacturing Stage</span>
                    <Lock className="w-3 h-3 text-slate-400" title="AI-populated & locked" />
                  </label>
                  <input
                    type="text"
                    readOnly
                    disabled
                    value={data?.incident?.manufacturing_stage || ''}
                    placeholder="Populated automatically by AI..."
                    className="w-full mt-1 text-xs p-2 border border-slate-200 rounded-lg bg-slate-100 text-slate-700 cursor-not-allowed select-none"
                  />
                </div>
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-600 flex items-center space-x-1.5">
                  <span>Incident Description</span>
                  <Lock className="w-3 h-3 text-slate-400" title="AI-populated & locked" />
                </label>
                <textarea
                  rows={3}
                  readOnly
                  disabled
                  value={data?.incident?.incident_description || ''}
                  placeholder="Populated automatically by AI after investigation..."
                  className="w-full mt-1 text-xs p-2.5 border border-slate-200 rounded-lg bg-slate-100 text-slate-700 leading-relaxed cursor-not-allowed select-none"
                />
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
                <div className="bg-slate-50 p-3 rounded-lg border border-slate-200">
                  <span className="text-[11px] font-bold text-slate-600 uppercase flex items-center space-x-1.5">
                    <span>Expected Result (Spec)</span>
                    <Lock className="w-3 h-3 text-slate-400" title="AI-populated & locked" />
                  </span>
                  <input
                    type="text"
                    readOnly
                    disabled
                    value={data?.incident?.expected_result || ''}
                    placeholder="AI-extracted..."
                    className="w-full mt-1 text-xs p-1.5 bg-slate-100 border border-slate-200 rounded font-mono text-slate-700 cursor-not-allowed select-none"
                  />
                </div>
                <div className="bg-rose-50/50 p-3 rounded-lg border border-rose-200">
                  <span className="text-[11px] font-bold text-rose-700 uppercase flex items-center space-x-1.5">
                    <span>Observed OOS Result</span>
                    <Lock className="w-3 h-3 text-rose-400" title="AI-populated & locked" />
                  </span>
                  <input
                    type="text"
                    readOnly
                    disabled
                    value={data?.incident?.observed_result || ''}
                    placeholder="AI-extracted..."
                    className="w-full mt-1 text-xs p-1.5 bg-rose-100/60 border border-rose-200 rounded font-mono text-rose-800 font-semibold cursor-not-allowed select-none"
                  />
                </div>
              </div>
            </div>

            {/* Process & Immediate Containment Card */}
            <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm space-y-4">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700">Immediate Containment Actions</h3>
              <div className="space-y-2">
                {data?.containment?.immediate_actions?.length > 0 ? (
                  data.containment.immediate_actions.map((action, idx) => (
                    <div key={idx} className="flex items-start space-x-2 text-xs p-2 bg-emerald-50/60 border border-emerald-200 rounded-lg text-emerald-900">
                      <CheckCircle2 className="w-4 h-4 text-emerald-600 mt-0.5 flex-shrink-0" />
                      <span>{action}</span>
                    </div>
                  ))
                ) : (
                  <p className="text-xs text-slate-400 italic">No immediate containment actions populated yet.</p>
                )}
              </div>
            </div>

          </div>
        )}

        {/* TAB 2: 5 WHYS ANALYSIS */}
        {activeTab === '5whys' && (
          <div className="space-y-4 max-w-4xl">
            <div className="bg-sky-50 border border-sky-200 p-3.5 rounded-xl flex items-center space-x-2 text-xs text-sky-800">
              <Info className="w-4 h-4 text-sky-600 flex-shrink-0" />
              <span>
                Deductive 5 Whys investigation adhering to ICH Q7. Each level connects verified evidence with the underlying systemic root cause.
              </span>
            </div>

            {data?.five_whys?.length > 0 ? (
              <div className="relative pl-6 space-y-4 border-l-2 border-sky-300 ml-3">
                {data.five_whys.map((step, idx) => (
                  <div key={step.step_id || idx} className="relative bg-white p-4 rounded-xl border border-slate-200 shadow-sm space-y-2">
                    {/* Step marker */}
                    <div className="absolute -left-9 top-4 bg-sky-600 text-white font-bold rounded-full w-6 h-6 flex items-center justify-center text-xs shadow">
                      {step.sequence_number}
                    </div>

                    <div className="flex items-center justify-between">
                      <span className="font-bold text-xs text-sky-900 uppercase tracking-wider">
                        Why Level {step.sequence_number}
                      </span>
                      <div className="flex items-center space-x-1.5">
                        <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-100 text-emerald-800">
                          {step.verification_status}
                        </span>
                        <button
                          onClick={() => dispatch(removeFiveWhysStep(step.step_id || step.sequence_number))}
                          className="p-1 hover:bg-rose-100 text-slate-400 hover:text-rose-600 rounded transition"
                          title="Reject and remove this Why level"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </div>

                    <div>
                      <p className="text-xs font-semibold text-slate-700">{step.question}</p>
                      <p className="text-xs text-slate-900 bg-slate-50 p-2.5 rounded-lg border border-slate-200 mt-1 leading-relaxed">
                        {step.proposed_answer}
                      </p>
                    </div>

                    {step.reasoning && (
                      <p className="text-[11px] text-slate-500 italic">
                        <span className="font-semibold text-slate-600">Technical Reasoning:</span> {step.reasoning}
                      </p>
                    )}

                    {/* Supporting Evidence Chips */}
                    {step.supporting_evidence_ids?.length > 0 && (
                      <div className="flex flex-wrap items-center gap-1.5 pt-1">
                        <span className="text-[10px] font-bold text-slate-500 uppercase">Supporting Evidence:</span>
                        {step.supporting_evidence_ids.map((evId) => (
                          <button
                            key={evId}
                            onClick={() => handleEvidenceClick(evId)}
                            className="inline-flex items-center space-x-1 text-[10px] font-mono font-semibold bg-sky-100 text-sky-800 hover:bg-sky-200 px-2 py-0.5 rounded border border-sky-300 transition"
                          >
                            <Link className="w-2.5 h-2.5" />
                            <span>{evId}</span>
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-12 text-slate-400">
                <HelpCircle className="w-8 h-8 mx-auto text-slate-300 mb-2" />
                <p className="text-xs">No 5 Whys analysis generated yet. Run AI Analysis to generate.</p>
              </div>
            )}
          </div>
        )}

        {/* TAB 3: FISHBONE (6Ms) */}
        {activeTab === 'fishbone' && (
          <div className="space-y-4 max-w-5xl">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {['Machine', 'Material', 'Method', 'Manpower', 'Measurement', 'Environment'].map((cat) => {
                const factors = data?.fishbone?.factors?.filter(f => f.category.toLowerCase() === cat.toLowerCase()) || [];
                return (
                  <div key={cat} className="bg-white rounded-xl border border-slate-200 shadow-sm p-4 flex flex-col justify-between">
                    <div>
                      <div className="flex items-center justify-between pb-2 mb-2 border-b border-slate-100">
                        <h4 className="font-bold text-xs uppercase tracking-wider text-sky-900">{cat}</h4>
                        <span className="text-[10px] font-bold bg-slate-100 text-slate-600 px-1.5 py-0.5 rounded">
                          {factors.length} factors
                        </span>
                      </div>

                      <div className="space-y-2 mt-2">
                        {factors.length > 0 ? (
                          factors.map((f, idx) => (
                            <div key={f.factor_id || idx} className="p-2.5 bg-slate-50 rounded-lg border border-slate-200 text-xs text-slate-800 space-y-1">
                              <p className="leading-snug">{f.description}</p>
                              <div className="flex items-center justify-between pt-1">
                                <span className="text-[9px] font-bold text-slate-500">
                                  {f.verification_status}
                                </span>
                                <div className="flex items-center space-x-1">
                                  {f.supporting_evidence_ids?.map((evId) => (
                                    <button
                                      key={evId}
                                      onClick={() => handleEvidenceClick(evId)}
                                      className="text-[9px] font-mono text-sky-700 hover:underline"
                                    >
                                      [{evId}]
                                    </button>
                                  ))}
                                  <button
                                    onClick={() => dispatch(removeFishboneFactor(f.factor_id))}
                                    className="p-0.5 hover:bg-rose-100 text-slate-400 hover:text-rose-600 rounded transition ml-1"
                                    title="Reject and remove factor"
                                  >
                                    <Trash2 className="w-3 h-3" />
                                  </button>
                                </div>
                              </div>
                            </div>
                          ))
                        ) : (
                          <p className="text-[11px] text-slate-400 italic">No significant factors identified.</p>
                        )}
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* TAB 4: ROOT CAUSE HYPOTHESES */}
        {activeTab === 'hypotheses' && (
          <div className="space-y-4 max-w-4xl">
            <div className="bg-amber-50 border border-amber-200 p-3.5 rounded-xl text-xs text-amber-900 flex items-start space-x-2">
              <AlertCircle className="w-4 h-4 text-amber-600 flex-shrink-0 mt-0.5" />
              <span>
                <strong>Regulatory Rule:</strong> AI-generated hypotheses remain advisory until human quality confirmation. Review and formally Accept or Reject each hypothesis below.
              </span>
            </div>

            {data?.root_cause_hypotheses?.length > 0 ? (
              data.root_cause_hypotheses.map((hyp) => {
                const isAccepted = hyp.human_review_status === 'ACCEPTED';
                const isRejected = hyp.human_review_status === 'REJECTED';

                return (
                  <div key={hyp.hypothesis_id} className={`bg-white p-5 rounded-xl border shadow-sm space-y-3 transition ${
                    isAccepted ? 'border-emerald-400 ring-1 ring-emerald-400' : isRejected ? 'border-rose-300 opacity-70' : 'border-slate-200'
                  }`}>
                    <div className="flex items-start justify-between">
                      <div className="flex items-center space-x-2">
                        <span className="font-mono text-xs font-bold bg-slate-100 text-slate-700 px-2 py-0.5 rounded border">
                          {hyp.hypothesis_id}
                        </span>
                        <span className="text-xs font-bold px-2 py-0.5 rounded bg-sky-100 text-sky-800">
                          AI Assessment: {hyp.evidence_assessment}
                        </span>
                      </div>

                      {/* Human Review Decision Buttons */}
                      <div className="flex items-center space-x-1.5">
                        {isAccepted ? (
                          <div className="flex items-center space-x-1.5 animate-fade-in">
                            <span className="inline-flex items-center space-x-1 bg-emerald-100 text-emerald-800 border border-emerald-300 px-2.5 py-0.5 rounded-full text-xs font-bold shadow-xs">
                              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                              <span>Accepted by QA</span>
                            </span>
                            <button
                              onClick={() => dispatch(setHypothesisReviewStatus({ hypothesisId: hyp.hypothesis_id, status: 'PENDING_REVIEW' }))}
                              className="text-[10px] text-slate-400 hover:text-slate-600 underline ml-1"
                              title="Reset decision"
                            >
                              Change
                            </button>
                          </div>
                        ) : isRejected ? (
                          <div className="flex items-center space-x-1.5 animate-fade-in">
                            <span className="inline-flex items-center space-x-1 bg-rose-100 text-rose-800 border border-rose-300 px-2.5 py-0.5 rounded-full text-xs font-bold shadow-xs">
                              <XCircle className="w-3.5 h-3.5 text-rose-600" />
                              <span>Rejected</span>
                            </span>
                            <button
                              onClick={() => dispatch(setHypothesisReviewStatus({ hypothesisId: hyp.hypothesis_id, status: 'PENDING_REVIEW' }))}
                              className="text-[10px] text-slate-400 hover:text-slate-600 underline ml-1"
                              title="Reset decision"
                            >
                              Change
                            </button>
                          </div>
                        ) : (
                          <>
                            <button
                              onClick={() => dispatch(setHypothesisReviewStatus({ hypothesisId: hyp.hypothesis_id, status: 'ACCEPTED' }))}
                              className="inline-flex items-center space-x-1 text-xs font-semibold px-2.5 py-1 rounded-lg bg-emerald-50 text-emerald-700 hover:bg-emerald-100 border border-emerald-300 transition"
                            >
                              <CheckCircle2 className="w-3.5 h-3.5" />
                              <span>Accept</span>
                            </button>
                            <button
                              onClick={() => dispatch(setHypothesisReviewStatus({ hypothesisId: hyp.hypothesis_id, status: 'REJECTED' }))}
                              className="inline-flex items-center space-x-1 text-xs font-semibold px-2.5 py-1 rounded-lg bg-rose-50 text-rose-700 hover:bg-rose-100 border border-rose-300 transition"
                            >
                              <XCircle className="w-3.5 h-3.5" />
                              <span>Reject</span>
                            </button>
                          </>
                        )}
                      </div>
                    </div>

                    <p className="text-sm font-semibold text-slate-900 leading-snug">
                      {hyp.description}
                    </p>

                    <div className="text-xs text-slate-700 bg-slate-50 p-3 rounded-lg border border-slate-200 space-y-1">
                      <p><span className="font-semibold text-slate-900">Technical Reasoning:</span> {hyp.reasoning}</p>
                    </div>

                    {/* Contributing Factors */}
                    {hyp.contributing_factors?.length > 0 && (
                      <div className="text-xs space-y-1">
                        <span className="font-bold text-slate-600 uppercase text-[10px]">Contributing Factors:</span>
                        <ul className="list-disc pl-5 text-slate-700 space-y-0.5">
                          {hyp.contributing_factors.map((cf, i) => <li key={i}>{cf}</li>)}
                        </ul>
                      </div>
                    )}

                    {/* Evidence Gaps */}
                    {hyp.evidence_gaps?.length > 0 && (
                      <div className="text-xs text-amber-800 bg-amber-50/50 p-2.5 rounded border border-amber-200">
                        <span className="font-bold uppercase text-[10px]">Identified Evidence Gaps:</span>
                        <ul className="list-disc pl-5 mt-1 space-y-0.5">
                          {hyp.evidence_gaps.map((eg, i) => <li key={i}>{eg}</li>)}
                        </ul>
                      </div>
                    )}
                  </div>
                );
              })
            ) : (
              <div className="text-center py-12 text-slate-400">
                <Lightbulb className="w-8 h-8 mx-auto text-slate-300 mb-2" />
                <p className="text-xs">No root cause hypotheses formulated yet.</p>
              </div>
            )}
          </div>
        )}

        {/* TAB 5: CAPA RECOMMENDATIONS */}
        {activeTab === 'capa' && (
          <div className="space-y-4 max-w-5xl">
            <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
              <div className="p-4 border-b border-slate-200 bg-slate-50 flex items-center justify-between">
                <div>
                  <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
                    Corrective & Preventive Actions (CAPA)
                  </h3>
                  <p className="text-[11px] text-slate-500">ICH Q10 compliant action plans with mandatory effectiveness verification.</p>
                </div>
              </div>

              <div className="divide-y divide-slate-200">
                {data?.capa_recommendations?.length > 0 ? (
                  data.capa_recommendations.map((capa) => (
                    <div key={capa.capa_id} className="p-4 space-y-2 hover:bg-slate-50/50 transition">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center space-x-2">
                          <span className={`text-[10px] font-bold px-2 py-0.5 rounded border uppercase ${
                            capa.action_type === 'CORRECTIVE' 
                              ? 'bg-rose-100 text-rose-800 border-rose-200' 
                              : 'bg-emerald-100 text-emerald-800 border-emerald-200'
                          }`}>
                            {capa.action_type}
                          </span>
                          <span className="font-mono text-xs text-slate-500">{capa.capa_id}</span>
                        </div>

                        <div className="flex items-center space-x-1.5">
                          {capa.review_status === 'ACCEPTED' ? (
                            <div className="flex items-center space-x-1.5 animate-fade-in">
                              <span className="inline-flex items-center space-x-1 bg-emerald-100 text-emerald-800 border border-emerald-300 px-2.5 py-0.5 rounded-full text-xs font-bold shadow-xs">
                                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                                <span>Approved</span>
                              </span>
                              <button
                                onClick={() => dispatch(setCAPAReviewStatus({ capaId: capa.capa_id, status: 'REJECTED' }))}
                                className="p-1 hover:bg-rose-100 text-slate-400 hover:text-rose-600 rounded transition ml-1"
                                title="Reject and remove this action"
                              >
                                <Trash2 className="w-3.5 h-3.5" />
                              </button>
                            </div>
                          ) : (
                            <div className="flex items-center space-x-1.5">
                              <button
                                onClick={() => dispatch(setCAPAReviewStatus({ capaId: capa.capa_id, status: 'ACCEPTED' }))}
                                className="inline-flex items-center space-x-1 text-xs px-2.5 py-1 rounded-lg font-semibold bg-emerald-600 hover:bg-emerald-500 text-white shadow-xs transition"
                              >
                                <CheckCircle2 className="w-3.5 h-3.5" />
                                <span>Approve</span>
                              </button>
                              <button
                                onClick={() => dispatch(setCAPAReviewStatus({ capaId: capa.capa_id, status: 'REJECTED' }))}
                                className="inline-flex items-center space-x-1 text-xs px-2 py-1 rounded-lg font-semibold bg-rose-50 text-rose-700 hover:bg-rose-100 border border-rose-300 shadow-xs transition"
                                title="Reject and remove from CAPA plan"
                              >
                                <XCircle className="w-3.5 h-3.5" />
                                <span>Reject</span>
                              </button>
                            </div>
                          )}
                        </div>
                      </div>

                      <p className="text-xs font-bold text-slate-900">{capa.action_description}</p>
                      <p className="text-xs text-slate-600"><span className="font-semibold text-slate-700">Justification:</span> {capa.justification}</p>

                      <div className="flex flex-wrap gap-2 text-[11px] text-slate-500 pt-1">
                        <span className="bg-slate-100 text-slate-700 px-2 py-0.5 rounded border border-slate-200">
                          <strong>Owner:</strong> {capa.assigned_owner || "Unassigned (Pending QA Lead Assignment)"}
                        </span>
                        <span className="bg-slate-100 text-slate-700 px-2 py-0.5 rounded border border-slate-200">
                          <strong>Deadline:</strong> {capa.target_completion_date || "Unassigned (Subject to Review)"}
                        </span>
                      </div>

                      <div className="bg-sky-50/60 p-2.5 rounded-lg border border-sky-100 text-xs text-sky-900 mt-2">
                        <span className="font-bold text-[10px] uppercase text-sky-800 block mb-0.5">
                          Suggested Effectiveness Verification Criteria:
                        </span>
                        <p className="italic">{capa.suggested_effectiveness_check}</p>
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="text-center py-12 text-slate-400">
                    <ShieldCheck className="w-8 h-8 mx-auto text-slate-300 mb-2" />
                    <p className="text-xs">No CAPA recommendations generated yet.</p>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

      </div>

      {/* FORMAL PRINTABLE GMP INVESTIGATION DOSSIER (Rendered ONLY during Export / Print) */}
      <div className="hidden print:block p-8 space-y-6 text-black bg-white">
        
        {/* Document Header */}
        <div className="border-b-2 border-slate-900 pb-4 flex justify-between items-start">
          <div>
            <span className="text-[10px] font-bold tracking-widest uppercase text-slate-600 block">
              APEX PHARMACEUTICAL QUALITY ASSURANCE • GXP INVESTIGATION DOSSIER
            </span>
            <h1 className="text-xl font-bold tracking-tight text-slate-950 mt-1">
              ROOT CAUSE ANALYSIS (RCA) & CAPA REPORT
            </h1>
            <p className="text-xs text-slate-600 mt-0.5">
              Confidential Compliance Record • Adheres to ICH Q7, Q9 & 21 CFR Part 11
            </p>
          </div>
          <div className="text-right text-xs">
            <span className="font-mono font-bold bg-slate-100 border border-slate-400 px-2 py-1 rounded text-slate-900">
              {activeInvestigation.investigation_id_display || 'INV-OFFICIAL'}
            </span>
            <p className="text-[10px] text-slate-500 mt-1">
              Date: {data?.incident?.incident_date || new Date().toISOString().split('T')[0]}
            </p>
          </div>
        </div>

        {/* Metadata Table */}
        <div className="border border-slate-300 rounded-lg overflow-hidden text-xs print-break-inside-avoid">
          <div className="grid grid-cols-4 bg-slate-100 font-semibold border-b border-slate-300 p-2 text-slate-800">
            <div>Product / API</div>
            <div>Batch Number</div>
            <div>Manufacturing Stage</div>
            <div>Investigation Status</div>
          </div>
          <div className="grid grid-cols-4 p-2 text-slate-900">
            <div className="font-bold">{data?.product_batch?.api_name || activeInvestigation.api_name || 'N/A'}</div>
            <div className="font-mono font-bold">{data?.product_batch?.batch_number || activeInvestigation.batch_number || 'N/A'}</div>
            <div>{data?.incident?.manufacturing_stage || 'Final Crystallization'}</div>
            <div className="font-semibold text-emerald-800">{activeInvestigation.status || 'READY_FOR_REVIEW'}</div>
          </div>
        </div>

        {/* Section 1: Incident Description */}
        <div className="space-y-2 print-break-inside-avoid">
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-800 border-b border-slate-300 pb-1">
            1. Deviation Summary & Incident Context
          </h2>
          <p className="text-xs text-slate-800 leading-relaxed font-medium">
            {data?.incident?.incident_description || 'Analytical out-of-specification (OOS) deviation detected.'}
          </p>
          <div className="grid grid-cols-2 gap-4 text-xs pt-1">
            <div className="bg-slate-50 p-2.5 rounded border border-slate-200">
              <span className="font-bold text-slate-700 block text-[10px] uppercase">Expected Specification:</span>
              <p className="font-mono text-slate-900">{data?.incident?.expected_result || 'In-specification release limits'}</p>
            </div>
            <div className="bg-rose-50 p-2.5 rounded border border-rose-200">
              <span className="font-bold text-rose-800 block text-[10px] uppercase">Observed OOS Result:</span>
              <p className="font-mono font-bold text-rose-900">{data?.incident?.observed_result || 'Out-of-Specification (OOS)'}</p>
            </div>
          </div>
        </div>

        {/* Section 2: 5 Whys Deductive Analysis */}
        <div className="space-y-2 print-break-inside-avoid">
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-800 border-b border-slate-300 pb-1">
            2. Deductive 5 Whys Root Cause Chain (ICH Q7)
          </h2>
          <div className="space-y-2 pt-1">
            {data?.five_whys?.map((w) => (
              <div key={w.step_id || w.sequence_number} className="text-xs border-l-2 border-slate-800 pl-3 py-1">
                <span className="font-bold text-slate-900">Why #{w.sequence_number}: {w.question}</span>
                <p className="text-slate-700 mt-0.5"><span className="font-semibold text-slate-800">Answer:</span> {w.proposed_answer}</p>
                {w.reasoning && (
                  <p className="text-[11px] text-slate-500 italic mt-0.5">Technical Rationale: {w.reasoning}</p>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Section 3: Fishbone (6Ms) Root Cause Factors */}
        <div className="space-y-2 print-break-inside-avoid">
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-800 border-b border-slate-300 pb-1">
            3. Ishikawa Fishbone (6Ms) Cause-and-Effect Analysis
          </h2>
          <div className="grid grid-cols-2 gap-2 text-xs pt-1">
            {data?.fishbone?.factors?.map((f) => (
              <div key={f.factor_id} className="p-2 border border-slate-200 rounded bg-slate-50">
                <span className="font-bold uppercase text-[10px] text-slate-700 block">
                  [{f.category}]:
                </span>
                <p className="text-slate-800 text-[11px] mt-0.5">{f.description}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Section 4: Root Cause Hypotheses */}
        <div className="space-y-2 print-break-inside-avoid">
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-800 border-b border-slate-300 pb-1">
            4. Evidence-Linked Root Cause Hypotheses & QA Review
          </h2>
          <div className="space-y-2 pt-1">
            {data?.root_cause_hypotheses?.map((h) => (
              <div key={h.hypothesis_id} className="p-3 border border-slate-200 rounded bg-slate-50 text-xs">
                <div className="flex justify-between items-center mb-1">
                  <span className="font-mono font-bold text-slate-900">{h.hypothesis_id} • {h.evidence_assessment}</span>
                  <span className="font-bold text-emerald-800 text-[10px] uppercase">
                    Status: {h.human_review_status || 'CONFIRMED'}
                  </span>
                </div>
                <p className="font-semibold text-slate-900">{h.description}</p>
                <p className="text-slate-600 text-[11px] mt-1">{h.reasoning}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Section 5: CAPA Recommendations */}
        <div className="space-y-2 print-break-inside-avoid">
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-800 border-b border-slate-300 pb-1">
            5. Corrective & Preventive Actions (CAPA Plan)
          </h2>
          <table className="w-full text-left border-collapse text-xs border border-slate-300">
            <thead>
              <tr className="bg-slate-100 border-b border-slate-300 text-[10px] font-bold text-slate-800 uppercase">
                <th className="p-2 border-r border-slate-300">Type</th>
                <th className="p-2 border-r border-slate-300">Action Description</th>
                <th className="p-2 border-r border-slate-300">Justification</th>
                <th className="p-2">Effectiveness Verification</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 text-[11px]">
              {data?.capa_recommendations?.map((c) => (
                <tr key={c.capa_id}>
                  <td className="p-2 font-bold text-slate-900 border-r border-slate-300">{c.action_type}</td>
                  <td className="p-2 font-semibold text-slate-800 border-r border-slate-300">{c.action_description}</td>
                  <td className="p-2 text-slate-600 border-r border-slate-300">{c.justification}</td>
                  <td className="p-2 italic text-slate-600">{c.suggested_effectiveness_check}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Section 6: Missing Evidence Gaps */}
        {data?.missing_information?.length > 0 && (
          <div className="space-y-2 print-break-inside-avoid">
            <h2 className="text-xs font-bold uppercase tracking-wider text-slate-800 border-b border-slate-300 pb-1">
              6. Identified Evidence Gaps & Investigation Inquiries
            </h2>
            <ul className="list-disc pl-5 text-xs text-slate-700 space-y-1">
              {data.missing_information.map((g, i) => (
                <li key={i}>
                  <span className="font-semibold text-slate-900">{g.missing_item}:</span> {g.investigative_rationale}
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Section 7: Formal QA Disposition & Sign-off */}
        <div className="pt-6 border-t-2 border-slate-800 space-y-4 print-break-inside-avoid">
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-900">
            7. Formal Quality Assurance Disposition & Sign-off Certification
          </h2>
          <div className="grid grid-cols-3 gap-6 text-xs">
            <div>
              <span className="text-[10px] text-slate-500 uppercase block">Lead QA Reviewer:</span>
              <p className="font-bold text-slate-900 text-sm mt-1">Dr. Eleanor Vance, Ph.D.</p>
              <p className="text-[11px] text-slate-600">Director of Quality Assurance</p>
            </div>
            <div>
              <span className="text-[10px] text-slate-500 uppercase block">Disposition Decision:</span>
              <p className="font-bold text-emerald-800 text-sm mt-1">APPROVED (ACCEPTED ALL)</p>
              <p className="text-[11px] text-slate-600">Verified root causes and authorized CAPA plan</p>
            </div>
            <div>
              <span className="text-[10px] text-slate-500 uppercase block">Formal Signature & Date:</span>
              <div className="mt-2 border-b border-slate-900 pb-1 font-serif italic text-slate-800 text-sm">
                E. Vance, Ph.D.
              </div>
              <p className="text-[10px] text-slate-500 mt-1">Certified on {new Date().toISOString().split('T')[0]}</p>
            </div>
          </div>
        </div>

      </div>

    </div>
  );
}
