import React, { useState } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { ShieldCheck, X, CheckCircle2, AlertTriangle } from 'lucide-react';
import { setReviewModalOpen, setActiveInvestigation } from '../store/investigationSlice';
import api from '../api/client';

export default function ReviewSignoffModal() {
  const dispatch = useDispatch();
  const { activeInvestigation, isReviewModalOpen } = useSelector((state) => state.investigation);

  const [reviewerName, setReviewerName] = useState('Dr. Eleanor Vance, Ph.D.');
  const [reviewerRole, setReviewerRole] = useState('Director of Quality Assurance');
  const [decision, setDecision] = useState('ACCEPTED_ALL');
  const [comments, setComments] = useState('Confirmed root-cause mechanism. CAPA plans reviewed and approved for plant execution.');
  const [isSubmitting, setIsSubmitting] = useState(false);

  if (!isReviewModalOpen || !activeInvestigation) return null;

  const handleSubmitReview = async () => {
    setIsSubmitting(true);
    try {
      const payload = {
        reviewer_name: reviewerName,
        reviewer_role: reviewerRole,
        decision: decision,
        comments: comments
      };
      await api.post(`/investigations/${activeInvestigation.id}/review-decisions`, payload);
      
      // Refresh active investigation
      const res = await api.get(`/investigations/${activeInvestigation.id}`);
      dispatch(setActiveInvestigation(res.data.investigation));
      dispatch(setReviewModalOpen(false));
    } catch (err) {
      console.error('Sign-off submission failed:', err);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl border border-slate-200 shadow-2xl max-w-lg w-full overflow-hidden animate-scale-up">
        
        {/* Modal Header */}
        <div className="bg-pharma-navy text-white p-5 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <ShieldCheck className="w-5 h-5 text-emerald-400" />
            <h3 className="font-bold text-sm">Quality Assurance Formal Disposition</h3>
          </div>
          <button 
            onClick={() => dispatch(setReviewModalOpen(false))}
            className="text-slate-400 hover:text-white transition"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Body */}
        <div className="p-6 space-y-4 text-xs">
          <div className="bg-slate-50 p-3 rounded-lg border border-slate-200">
            <p className="font-semibold text-slate-800">
              Investigation: {activeInvestigation.investigation_title}
            </p>
            <p className="text-slate-500 font-mono text-[11px] mt-0.5">
              Batch: {activeInvestigation.batch_number || 'N/A'} • ID: {activeInvestigation.investigation_id_display || activeInvestigation.id.slice(0, 8)}
            </p>
          </div>

          <div>
            <label className="font-semibold text-slate-700 block mb-1">Lead Investigator Name</label>
            <input
              type="text"
              value={reviewerName}
              onChange={(e) => setReviewerName(e.target.value)}
              className="w-full p-2 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-sky-500"
            />
          </div>

          <div>
            <label className="font-semibold text-slate-700 block mb-1">Professional Role / Title</label>
            <input
              type="text"
              value={reviewerRole}
              onChange={(e) => setReviewerRole(e.target.value)}
              className="w-full p-2 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-sky-500"
            />
          </div>

          <div>
            <label className="font-semibold text-slate-700 block mb-1">QA Disposition Decision</label>
            <select
              value={decision}
              onChange={(e) => setDecision(e.target.value)}
              className="w-full p-2 border border-slate-300 rounded-lg text-xs bg-white text-slate-800 focus:ring-2 focus:ring-sky-500"
            >
              <option value="ACCEPTED_ALL">Approved — Investigation & CAPA Accepted</option>
              <option value="PARTIAL_MODIFICATIONS">Conditional Approval — Requires Minor CAPA Follow-up</option>
              <option value="REJECTED">Rejected — Investigation Incomplete / Re-test Required</option>
            </select>
          </div>

          <div>
            <label className="font-semibold text-slate-700 block mb-1">Investigator Justification & Review Notes</label>
            <textarea
              rows={3}
              value={comments}
              onChange={(e) => setComments(e.target.value)}
              className="w-full p-2.5 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-sky-500"
            />
          </div>

          <div className="bg-amber-50 p-2.5 rounded-lg border border-amber-200 text-amber-800 text-[11px] flex items-start space-x-2">
            <AlertTriangle className="w-4 h-4 flex-shrink-0 mt-0.5 text-amber-600" />
            <span>
              Formal QA sign-off permanently records the investigation disposition and marks root-cause hypotheses as Human Confirmed in the audit trail.
            </span>
          </div>
        </div>

        {/* Modal Footer */}
        <div className="p-4 bg-slate-50 border-t border-slate-200 flex items-center justify-end space-x-2">
          <button
            onClick={() => dispatch(setReviewModalOpen(false))}
            className="px-4 py-2 border border-slate-300 text-slate-700 rounded-lg text-xs font-semibold hover:bg-white transition"
          >
            Cancel
          </button>
          <button
            onClick={handleSubmitReview}
            disabled={isSubmitting}
            className="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-bold transition flex items-center space-x-1"
          >
            <CheckCircle2 className="w-4 h-4" />
            <span>{isSubmitting ? 'Recording Disposition...' : 'Confirm QA Disposition'}</span>
          </button>
        </div>

      </div>
    </div>
  );
}
