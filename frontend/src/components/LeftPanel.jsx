import React, { useState, useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { 
  UploadCloud, 
  FileText, 
  Mail, 
  ChevronLeft, 
  ChevronRight, 
  CheckCircle2, 
  AlertTriangle,
  FileCheck,
  Search
} from 'lucide-react';
import api from '../api/client';
import { setSourceDocuments, setCurrentDocumentPages, setActivePageNumber } from '../store/investigationSlice';

export default function LeftPanel() {
  const dispatch = useDispatch();
  const { 
    activeInvestigation, 
    sourceDocuments, 
    currentDocumentPages, 
    activePageNumber,
    selectedEvidenceId 
  } = useSelector((state) => state.investigation);

  const [inputMode, setInputMode] = useState('pdf'); // 'pdf', 'text', 'email'
  const [pastedText, setPastedText] = useState('');
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState(null);

  // Automatically fetch pages if not loaded but documents exist
  useEffect(() => {
    if (currentDocumentPages.length === 0 && sourceDocuments.length > 0 && activeInvestigation?.id) {
      const firstDoc = sourceDocuments[0];
      if (firstDoc.pages && firstDoc.pages.length > 0) {
        dispatch(setCurrentDocumentPages(firstDoc.pages));
        dispatch(setActivePageNumber(1));
      } else if (firstDoc.id) {
        api.get(`/investigations/${activeInvestigation.id}/documents/${firstDoc.id}/pages`)
          .then((res) => {
            if (res.data && res.data.length > 0) {
              dispatch(setCurrentDocumentPages(res.data));
              dispatch(setActivePageNumber(1));
            }
          })
          .catch((err) => console.error('Failed to load document pages:', err));
      }
    }
  }, [sourceDocuments, currentDocumentPages.length, activeInvestigation?.id, dispatch]);

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file || !activeInvestigation) return;

    const formData = new FormData();
    formData.append('file', file);
    formData.append('source_type', file.name.endsWith('.pdf') ? 'pdf' : 'text');

    setIsUploading(true);
    setUploadError(null);

    try {
      const res = await api.post(`/investigations/${activeInvestigation.id}/documents`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      // Fetch updated investigation documents
      const invRes = await api.get(`/investigations/${activeInvestigation.id}`);
      dispatch(setSourceDocuments(invRes.data.documents || []));
      
      // Load pages
      if (res.data.pages && res.data.pages.length > 0) {
        dispatch(setCurrentDocumentPages(res.data.pages));
        dispatch(setActivePageNumber(1));
      }
    } catch (err) {
      console.error('File upload failed:', err);
      setUploadError(err.response?.data?.detail || 'Failed to upload document.');
    } finally {
      setIsUploading(false);
      if (e.target) e.target.value = '';
    }
  };

  const handlePastedSubmit = async () => {
    if (!pastedText.trim() || !activeInvestigation) return;

    const formData = new FormData();
    formData.append('raw_text', pastedText);
    formData.append('source_type', inputMode);

    setIsUploading(true);
    setUploadError(null);

    try {
      const res = await api.post(`/investigations/${activeInvestigation.id}/documents`, formData);
      const invRes = await api.get(`/investigations/${activeInvestigation.id}`);
      dispatch(setSourceDocuments(invRes.data.documents || []));
      if (res.data.pages && res.data.pages.length > 0) {
        dispatch(setCurrentDocumentPages(res.data.pages));
        dispatch(setActivePageNumber(1));
      }
      setPastedText('');
    } catch (err) {
      console.error('Failed to submit text:', err);
      setUploadError(err.response?.data?.detail || 'Failed to submit text.');
    } finally {
      setIsUploading(false);
    }
  };

  // Find active page content
  const activePage = currentDocumentPages.find(p => p.page_number === activePageNumber);

  return (
    <div className="h-full flex flex-col bg-white border-r border-slate-200">
      
      {/* Panel Header */}
      <div className="p-3.5 border-b border-slate-200 bg-slate-50 flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <FileText className="w-4 h-4 text-sky-600" />
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-700">Source Dossier</h2>
        </div>
        {sourceDocuments.length > 0 && (
          <span className="text-[11px] bg-sky-100 text-sky-800 px-2 py-0.5 rounded font-mono font-semibold">
            {sourceDocuments.length} Source{sourceDocuments.length > 1 ? 's' : ''}
          </span>
        )}
      </div>

      {/* Uploaded Documents List / Switcher */}
      {sourceDocuments.length > 0 && (
        <div className="px-3 py-2 bg-slate-100/80 border-b border-slate-200">
          <div className="flex items-center justify-between mb-1">
            <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">
              Ingested Sources
            </span>
          </div>
          <div className="flex flex-wrap gap-1.5">
            {sourceDocuments.map((doc) => (
              <button
                key={doc.id}
                onClick={async () => {
                  if (doc.pages && doc.pages.length > 0) {
                    dispatch(setCurrentDocumentPages(doc.pages));
                    dispatch(setActivePageNumber(1));
                  } else {
                    try {
                      const res = await api.get(`/investigations/${activeInvestigation.id}/documents/${doc.id}/pages`);
                      dispatch(setCurrentDocumentPages(res.data));
                      dispatch(setActivePageNumber(1));
                    } catch (err) {
                      console.error('Failed to switch document:', err);
                    }
                  }
                }}
                className="px-2 py-0.5 rounded text-[11px] font-medium bg-white border border-slate-300 hover:border-sky-500 hover:text-sky-700 text-slate-700 flex items-center space-x-1 transition shadow-2xs"
              >
                <FileText className="w-3 h-3 text-slate-400" />
                <span className="truncate max-w-[140px]">{doc.filename}</span>
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Mode Selection Tabs (if no document or adding new) */}
      <div className="p-3 border-b border-slate-200 bg-white">
        <div className="flex space-x-1 bg-slate-100 p-1 rounded-lg text-xs font-medium">
          <button
            onClick={() => setInputMode('pdf')}
            className={`flex-1 py-1 rounded flex items-center justify-center space-x-1 transition ${
              inputMode === 'pdf' ? 'bg-white text-sky-700 shadow-sm font-semibold' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <UploadCloud className="w-3.5 h-3.5" />
            <span>PDF Upload</span>
          </button>
          <button
            onClick={() => setInputMode('text')}
            className={`flex-1 py-1 rounded flex items-center justify-center space-x-1 transition ${
              inputMode === 'text' ? 'bg-white text-sky-700 shadow-sm font-semibold' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <FileText className="w-3.5 h-3.5" />
            <span>Pasted Text</span>
          </button>
          <button
            onClick={() => setInputMode('email')}
            className={`flex-1 py-1 rounded flex items-center justify-center space-x-1 transition ${
              inputMode === 'email' ? 'bg-white text-sky-700 shadow-sm font-semibold' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <Mail className="w-3.5 h-3.5" />
            <span>Email</span>
          </button>
        </div>

        {/* Upload Input Area */}
        {inputMode === 'pdf' ? (
          <div className="mt-3">
            <label className="border-2 border-dashed border-slate-300 hover:border-sky-500 rounded-lg p-4 flex flex-col items-center justify-center cursor-pointer bg-slate-50/50 hover:bg-sky-50/30 transition text-center">
              <UploadCloud className="w-7 h-7 text-sky-600 mb-1" />
              <span className="text-xs font-semibold text-slate-700">Drag & drop or browse PDF</span>
              <span className="text-[10px] text-slate-400 mt-0.5">BMR, Analytical Report, Deviation Log (Max 25MB)</span>
              <input 
                type="file" 
                accept=".pdf,.txt" 
                onChange={handleFileUpload} 
                className="hidden" 
                disabled={isUploading}
              />
            </label>
          </div>
        ) : (
          <div className="mt-3 space-y-2">
            <textarea
              rows={4}
              placeholder={inputMode === 'email' ? 'Paste incident notification email thread here...' : 'Paste laboratory test notes or operator observation log...'}
              value={pastedText}
              onChange={(e) => setPastedText(e.target.value)}
              className="w-full text-xs p-2.5 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-sky-500"
            />
            <button
              onClick={handlePastedSubmit}
              disabled={isUploading || !pastedText.trim()}
              className="w-full py-1.5 bg-sky-600 hover:bg-sky-500 text-white text-xs font-semibold rounded-lg transition disabled:opacity-50"
            >
              {isUploading ? 'Ingesting Content...' : 'Ingest Incident Text'}
            </button>
          </div>
        )}

        {uploadError && (
          <div className="mt-2 p-2 bg-rose-50 border border-rose-200 rounded text-[11px] text-rose-700 flex items-center space-x-1">
            <AlertTriangle className="w-3.5 h-3.5 flex-shrink-0" />
            <span>{uploadError}</span>
          </div>
        )}
      </div>

      {/* Document Page Viewer & Evidence Navigation */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {currentDocumentPages.length > 0 ? (
          <div>
            {/* Page Pagination Controls */}
            <div className="flex items-center justify-between pb-2 mb-2 border-b border-slate-200 text-xs">
              <span className="font-semibold text-slate-700">
                Page {activePageNumber} of {currentDocumentPages.length}
              </span>
              <div className="flex items-center space-x-1">
                <button
                  onClick={() => dispatch(setActivePageNumber(Math.max(1, activePageNumber - 1)))}
                  disabled={activePageNumber <= 1}
                  className="p-1 rounded hover:bg-slate-200 disabled:opacity-40"
                >
                  <ChevronLeft className="w-4 h-4 text-slate-600" />
                </button>
                <button
                  onClick={() => dispatch(setActivePageNumber(Math.min(currentDocumentPages.length, activePageNumber + 1)))}
                  disabled={activePageNumber >= currentDocumentPages.length}
                  className="p-1 rounded hover:bg-slate-200 disabled:opacity-40"
                >
                  <ChevronRight className="w-4 h-4 text-slate-600" />
                </button>
              </div>
            </div>

            {/* Page Content Display */}
            <div className="bg-slate-50 p-3 rounded-lg border border-slate-200 text-xs font-mono whitespace-pre-wrap text-slate-800 leading-relaxed max-h-[500px] overflow-y-auto">
              {activePage?.text || "No text on this page."}
            </div>

            {/* Extracted Evidence References for this Page */}
            {activeInvestigation?.current_data?.evidence && (
              <div className="mt-4 pt-3 border-t border-slate-200">
                <p className="text-[11px] font-bold text-slate-600 uppercase tracking-wider mb-2">
                  Traceable Evidence Snippets
                </p>
                <div className="space-y-1.5">
                  {activeInvestigation.current_data.evidence.map((ev) => {
                    const isSelected = selectedEvidenceId === ev.evidence_id;
                    return (
                      <div
                        key={ev.evidence_id}
                        onClick={() => dispatch(setActivePageNumber(ev.page_number))}
                        className={`p-2 rounded border text-xs cursor-pointer transition ${
                          isSelected 
                            ? 'bg-amber-50 border-amber-300 ring-2 ring-amber-400' 
                            : 'bg-white border-slate-200 hover:border-sky-300'
                        }`}
                      >
                        <div className="flex items-center justify-between mb-1">
                          <span className="font-semibold text-sky-800 font-mono text-[10px]">
                            Page {ev.page_number} • {ev.source_location || 'Dossier'}
                          </span>
                          <span className="text-[9px] px-1.5 py-0.2 rounded font-bold bg-emerald-100 text-emerald-800">
                            {ev.evidence_type}
                          </span>
                        </div>
                        <p className="text-slate-700 italic">"{ev.supporting_text}"</p>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
          </div>
        ) : (
          <div className="h-64 flex flex-col items-center justify-center text-center text-slate-400">
            <FileCheck className="w-8 h-8 text-slate-300 mb-2" />
            <p className="text-xs font-medium">No document ingested yet</p>
            <p className="text-[11px] text-slate-400 mt-1">Upload a PDF or paste text above to extract evidence.</p>
          </div>
        )}
      </div>

    </div>
  );
}
