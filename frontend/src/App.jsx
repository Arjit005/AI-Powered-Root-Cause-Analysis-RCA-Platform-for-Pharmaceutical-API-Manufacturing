import React, { useEffect, useState } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import Navbar from './components/Navbar';
import Dashboard from './components/Dashboard';
import Workspace from './components/Workspace';
import ReviewSignoffModal from './components/ReviewSignoffModal';
import api from './api/client';
import { 
  setInvestigationList, 
  setActiveInvestigation, 
  setLLMStatus, 
  setViewMode,
  setSourceDocuments,
  setCurrentDocumentPages,
  setActivePageNumber
} from './store/investigationSlice';
import { PlusCircle, X, FlaskConical } from 'lucide-react';

export default function App() {
  const dispatch = useDispatch();
  const { viewMode, activeInvestigation } = useSelector((state) => state.investigation);

  const [isNewModalOpen, setIsNewModalOpen] = useState(false);
  const [isCreating, setIsCreating] = useState(false);
  const [createError, setCreateError] = useState(null);
  const [newTitle, setNewTitle] = useState('Out-of-Specification Impurity Investigation');
  const [newBatch, setNewBatch] = useState('API-X-014');
  const [newApiName, setNewApiName] = useState('Fictional API-X');

  // Load initial data
  const refreshData = async () => {
    try {
      const [listRes, statusRes] = await Promise.all([
        api.get('/investigations'),
        api.get('/llm/status')
      ]);
      dispatch(setInvestigationList(listRes.data));
      dispatch(setLLMStatus(statusRes.data));

      // If active investigation is set, refresh it
      if (activeInvestigation?.id) {
        const activeRes = await api.get(`/investigations/${activeInvestigation.id}`);
        dispatch(setActiveInvestigation(activeRes.data.investigation));
        dispatch(setSourceDocuments(activeRes.data.documents || []));
        if (activeRes.data.latest_document_pages && activeRes.data.latest_document_pages.length > 0) {
          dispatch(setCurrentDocumentPages(activeRes.data.latest_document_pages));
          dispatch(setActivePageNumber(1));
        }
      } else if (listRes.data.length > 0 && !activeInvestigation) {
        // Automatically select first investigation
        const firstRes = await api.get(`/investigations/${listRes.data[0].id}`);
        dispatch(setActiveInvestigation(firstRes.data.investigation));
        dispatch(setSourceDocuments(firstRes.data.documents || []));
        if (firstRes.data.latest_document_pages && firstRes.data.latest_document_pages.length > 0) {
          dispatch(setCurrentDocumentPages(firstRes.data.latest_document_pages));
          dispatch(setActivePageNumber(1));
        }
      }
    } catch (err) {
      console.error('Failed to load initial data:', err);
    }
  };

  useEffect(() => {
    refreshData();
  }, []);

  const handleCreateInvestigation = async (e) => {
    e.preventDefault();
    if (isCreating) return;
    setIsCreating(true);
    setCreateError(null);
    try {
      const formData = new FormData();
      formData.append('title', newTitle);
      formData.append('batch_number', newBatch);
      formData.append('api_name', newApiName);

      const res = await api.post('/investigations', formData);
      dispatch(setActiveInvestigation(res.data));
      dispatch(setSourceDocuments([]));
      dispatch(setCurrentDocumentPages([]));
      dispatch(setViewMode('workspace'));
      setIsNewModalOpen(false);
      // Update list in background without overwriting activeInvestigation with stale closure
      api.get('/investigations').then((listRes) => {
        dispatch(setInvestigationList(listRes.data));
      }).catch(() => {});
    } catch (err) {
      console.error('Failed to create investigation:', err);
      setCreateError(err.response?.data?.detail || err.message || 'Failed to create investigation.');
    } finally {
      setIsCreating(false);
    }
  };

  const handleLoadDemoScenario = async () => {
    try {
      // Create scenario investigation
      const formData = new FormData();
      formData.append('title', 'OOS Impurity-D Investigation — Batch API-X-014');
      formData.append('batch_number', 'API-X-014');
      formData.append('api_name', 'Fictional API-X (Synthetic Intermediate)');

      const res = await api.post('/investigations', formData);
      const invId = res.data.id;

      // Ingest synthetic incident text
      const syntheticDossier = `QUALITY CONTROL ANALYTICAL LABORATORY - INVESTIGATION DOSSIER
Batch API-X-014 exhibited Impurity-D at 0.28% w/w by HPLC assay, exceeding release specification limit of <= 0.15% w/w.
Reagent Lot RM-4091 (Anhydrous Acetonitrile) showed Karl Fischer moisture of 0.42% w/w prior to charging, while incoming raw material specification is <= 0.05% w/w.
Secondary crystallization reactor R-202 jacket cooling valve CV-12 experienced pneumatic seal hesitation during cooling ramp, extending holding time by 45 minutes at 65°C.
Operator handover sheet notes nitrogen purge header line valve NV-04 was left in cracked bypass during solvent transfer drum hookup.`;

      const docFormData = new FormData();
      docFormData.append('raw_text', syntheticDossier);
      docFormData.append('source_type', 'text');
      await api.post(`/investigations/${invId}/documents`, docFormData);

      // Trigger analysis
      await api.post(`/investigations/${invId}/analysis-runs`);

      // Refresh and switch to workspace
      await refreshData();
      const activeRes = await api.get(`/investigations/${invId}`);
      dispatch(setActiveInvestigation(activeRes.data.investigation));
      dispatch(setSourceDocuments(activeRes.data.documents || []));
      dispatch(setViewMode('workspace'));
    } catch (err) {
      console.error('Failed to load demo scenario:', err);
    }
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-100">
      <Navbar 
        onNewInvestigation={() => setIsNewModalOpen(true)}
        onLoadDemoScenario={handleLoadDemoScenario}
      />

      <main className="flex-1 flex flex-col">
        {viewMode === 'dashboard' ? (
          <Dashboard 
            onNewInvestigation={() => setIsNewModalOpen(true)}
            onLoadDemoScenario={handleLoadDemoScenario}
          />
        ) : (
          <Workspace />
        )}
      </main>

      <ReviewSignoffModal />

      {/* New Investigation Modal */}
      {isNewModalOpen && (
        <div className="fixed inset-0 z-50 bg-slate-900/50 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl shadow-xl max-w-md w-full p-6 space-y-4 animate-scale-up">
            <div className="flex items-center justify-between pb-2 border-b border-slate-200">
              <div className="flex items-center space-x-2">
                <FlaskConical className="w-5 h-5 text-sky-600" />
                <h3 className="font-bold text-slate-900 text-sm">New RCA Investigation</h3>
              </div>
              <button onClick={() => setIsNewModalOpen(false)} className="text-slate-400 hover:text-slate-600">
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleCreateInvestigation} className="space-y-3 text-xs">
              <div>
                <label className="font-semibold text-slate-700 block mb-1">Investigation Title</label>
                <input
                  type="text"
                  required
                  value={newTitle}
                  onChange={(e) => setNewTitle(e.target.value)}
                  className="w-full p-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-sky-500"
                />
              </div>

              <div>
                <label className="font-semibold text-slate-700 block mb-1">API / Drug Substance Name</label>
                <input
                  type="text"
                  required
                  value={newApiName}
                  onChange={(e) => setNewApiName(e.target.value)}
                  className="w-full p-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-sky-500"
                />
              </div>

              <div>
                <label className="font-semibold text-slate-700 block mb-1">Batch Number</label>
                <input
                  type="text"
                  required
                  value={newBatch}
                  onChange={(e) => setNewBatch(e.target.value)}
                  className="w-full p-2 border border-slate-300 rounded-lg font-mono focus:ring-2 focus:ring-sky-500"
                />
              </div>

              {createError && (
                <div className="p-2.5 bg-red-50 border border-red-200 text-red-700 rounded-lg text-xs">
                  {createError}
                </div>
              )}

              <div className="pt-3 flex justify-end space-x-2">
                <button
                  type="button"
                  disabled={isCreating}
                  onClick={() => setIsNewModalOpen(false)}
                  className="px-4 py-2 border border-slate-300 rounded-lg text-slate-700 hover:bg-slate-50 font-semibold disabled:opacity-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isCreating}
                  className="px-4 py-2 bg-sky-600 hover:bg-sky-500 text-white rounded-lg font-bold disabled:opacity-60"
                >
                  {isCreating ? 'Creating...' : 'Create Investigation'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
