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
  Search,
  Layers,
  FileCode,
  Eye,
  Trash2
} from 'lucide-react';
import api from '../api/client';
import { 
  setSourceDocuments, 
  setActiveDocumentId, 
  setCurrentDocumentPages, 
  setActivePageNumber 
} from '../store/investigationSlice';

export default function LeftPanel() {
  const dispatch = useDispatch();
  const { 
    activeInvestigation, 
    sourceDocuments, 
    activeDocumentId,
    currentDocumentPages, 
    activePageNumber,
    selectedEvidenceId 
  } = useSelector((state) => state.investigation);

  const [inputMode, setInputMode] = useState('pdf'); // 'pdf', 'text', 'email'
  const [pastedText, setPastedText] = useState('');
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState(null);

  // Determine current active document object
  const activeDoc = sourceDocuments.find(d => d.id === activeDocumentId) || sourceDocuments[0] || null;

  // Sync active document id and load pages on change or load
  useEffect(() => {
    if (sourceDocuments.length > 0 && activeInvestigation?.id) {
      const targetDoc = sourceDocuments.find(d => d.id === activeDocumentId) || sourceDocuments[0];
      if (targetDoc) {
        if (!activeDocumentId || activeDocumentId !== targetDoc.id) {
          dispatch(setActiveDocumentId(targetDoc.id));
        }
        if (targetDoc.pages && targetDoc.pages.length > 0) {
          dispatch(setCurrentDocumentPages(targetDoc.pages));
        } else {
          api.get(`/investigations/${activeInvestigation.id}/documents/${targetDoc.id}/pages`)
            .then((res) => {
              if (res.data && res.data.length > 0) {
                dispatch(setCurrentDocumentPages(res.data));
              }
            })
            .catch((err) => console.error('Failed to load document pages:', err));
        }
      }
    }
  }, [activeDocumentId, sourceDocuments, activeInvestigation?.id, dispatch]);

  const handleSelectDocument = async (doc) => {
    if (!doc || !activeInvestigation) return;
    dispatch(setActiveDocumentId(doc.id));
    dispatch(setActivePageNumber(1));
    if (doc.pages && doc.pages.length > 0) {
      dispatch(setCurrentDocumentPages(doc.pages));
    } else {
      try {
        const res = await api.get(`/investigations/${activeInvestigation.id}/documents/${doc.id}/pages`);
        dispatch(setCurrentDocumentPages(res.data || []));
      } catch (err) {
        console.error('Failed to load document pages:', err);
      }
    }
  };

  const handleFileUpload = async (e) => {
    const fileList = e.target.files;
    if (!fileList || fileList.length === 0 || !activeInvestigation) return;

    const files = Array.from(fileList);
    setIsUploading(true);
    setUploadError(null);

    try {
      // Support sequential or multi-file uploads without replacing existing docs
      for (const file of files) {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('source_type', file.name.toLowerCase().endsWith('.pdf') ? 'pdf' : 'text');

        await api.post(`/investigations/${activeInvestigation.id}/documents`, formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        });
      }

      // Fetch updated investigation with all documents preserved
      const invRes = await api.get(`/investigations/${activeInvestigation.id}`);
      const updatedDocs = invRes.data.documents || [];
      dispatch(setSourceDocuments(updatedDocs));

      // Automatically select and preview the most recently uploaded document
      if (updatedDocs.length > 0) {
        const latestDoc = updatedDocs[updatedDocs.length - 1];
        handleSelectDocument(latestDoc);
      }
    } catch (err) {
      console.error('File upload failed:', err);
      setUploadError(err.response?.data?.detail || 'Failed to upload document(s).');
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
      await api.post(`/investigations/${activeInvestigation.id}/documents`, formData);
      const invRes = await api.get(`/investigations/${activeInvestigation.id}`);
      const updatedDocs = invRes.data.documents || [];
      dispatch(setSourceDocuments(updatedDocs));

      if (updatedDocs.length > 0) {
        const latestDoc = updatedDocs[updatedDocs.length - 1];
        handleSelectDocument(latestDoc);
      }
      setPastedText('');
    } catch (err) {
      console.error('Failed to submit text:', err);
      setUploadError(err.response?.data?.detail || 'Failed to submit text.');
    } finally {
      setIsUploading(false);
    }
  };

  const handleDeleteDocument = async (docId, e) => {
    if (e) e.stopPropagation();
    if (!activeInvestigation?.id || !docId) return;

    try {
      await api.delete(`/investigations/${activeInvestigation.id}/documents/${docId}`);
      const updatedDocs = sourceDocuments.filter(d => d.id !== docId);
      dispatch(setSourceDocuments(updatedDocs));

      if (activeDocumentId === docId) {
        if (updatedDocs.length > 0) {
          handleSelectDocument(updatedDocs[0]);
        } else {
          dispatch(setActiveDocumentId(null));
          dispatch(setCurrentDocumentPages([]));
          dispatch(setActivePageNumber(1));
        }
      }
    } catch (err) {
      console.error('Failed to delete document:', err);
      setUploadError('Failed to remove document.');
    }
  };

  const handleEvidenceClick = (ev) => {
    // Find matching document by ID or filename
    const targetDoc = sourceDocuments.find(d => d.id === ev.document_id || d.filename === ev.filename);
    if (targetDoc) {
      handleSelectDocument(targetDoc);
    }
    dispatch(setActivePageNumber(ev.page_number || 1));
  };

  // Find active page content
  const activePage = currentDocumentPages.find(p => p.page_number === activePageNumber) || currentDocumentPages[0];

  return (
    <div className="h-full flex flex-col bg-white border-r border-slate-200">
      
      {/* Panel Header */}
      <div className="p-3.5 border-b border-slate-200 bg-slate-50 flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <Layers className="w-4 h-4 text-sky-600" />
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-700">Source Dossier</h2>
        </div>
        {sourceDocuments.length > 0 && (
          <span className="text-[11px] bg-sky-100 text-sky-800 px-2 py-0.5 rounded font-mono font-semibold">
            {sourceDocuments.length} Attached Doc{sourceDocuments.length > 1 ? 's' : ''}
          </span>
        )}
      </div>

      {/* 1. Ingestion Input Area (Tabs + Upload Box / Textarea + Button) */}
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
          <div className="mt-2.5">
            <label className="border-2 border-dashed border-slate-300 hover:border-sky-500 rounded-lg p-3.5 flex flex-col items-center justify-center cursor-pointer bg-slate-50/50 hover:bg-sky-50/30 transition text-center">
              <UploadCloud className="w-6 h-6 text-sky-600 mb-1" />
              <span className="text-xs font-semibold text-slate-700">Attach PDF Document(s)</span>
              <span className="text-[10px] text-slate-400 mt-0.5">Supports multi-file selection & sequential uploads (Max 25MB)</span>
              <input 
                type="file" 
                multiple
                accept=".pdf,.txt" 
                onChange={handleFileUpload} 
                className="hidden" 
                disabled={isUploading}
              />
            </label>
          </div>
        ) : (
          <div className="mt-2.5 space-y-2">
            <textarea
              rows={3}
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
              {isUploading ? 'Ingesting Content...' : 'Attach Ingested Text'}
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

      {/* 2. Attached Documents List (Directly Below Ingestion Button, with Remove Button) */}
      {sourceDocuments.length > 0 && (
        <div className="px-3 py-2.5 bg-slate-50 border-b border-slate-200">
          <div className="flex items-center justify-between mb-1.5">
            <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">
              Attached Documents ({sourceDocuments.length})
            </span>
            <span className="text-[9px] text-slate-400">Click to preview</span>
          </div>
          <div className="space-y-1.5 max-h-40 overflow-y-auto pr-0.5">
            {sourceDocuments.map((doc) => {
              const isSelected = (activeDoc?.id === doc.id);
              return (
                <div
                  key={doc.id}
                  onClick={() => handleSelectDocument(doc)}
                  className={`w-full text-left px-2.5 py-1.5 rounded-lg border text-xs cursor-pointer transition flex items-center justify-between group ${
                    isSelected 
                      ? 'bg-sky-50 border-sky-400 ring-1 ring-sky-300 text-sky-950 font-medium' 
                      : 'bg-white border-slate-200 hover:border-slate-300 hover:bg-slate-100/60 text-slate-700'
                  }`}
                >
                  <div className="flex items-center space-x-2 min-w-0 flex-1">
                    {doc.file_type === 'email' ? (
                      <Mail className={`w-3.5 h-3.5 flex-shrink-0 ${isSelected ? 'text-sky-600' : 'text-slate-400'}`} />
                    ) : (
                      <FileText className={`w-3.5 h-3.5 flex-shrink-0 ${isSelected ? 'text-sky-600' : 'text-slate-400'}`} />
                    )}
                    <div className="truncate">
                      <span className="truncate block font-semibold text-[11px]">{doc.filename}</span>
                      <span className="text-[10px] text-slate-500 block">
                        {doc.total_pages || doc.pages?.length || 1} pg{(doc.total_pages || doc.pages?.length || 1) > 1 ? 's' : ''}
                      </span>
                    </div>
                  </div>
                  
                  <div className="flex items-center space-x-1.5 flex-shrink-0 ml-2">
                    {doc.is_scanned_ocr ? (
                      <span className="text-[9px] px-1.5 py-0.5 rounded font-bold bg-amber-100 text-amber-800">
                        OCR
                      </span>
                    ) : doc.file_type === 'pdf' ? (
                      <span className="text-[9px] px-1.5 py-0.5 rounded font-bold bg-emerald-100 text-emerald-800">
                        Native PDF
                      </span>
                    ) : (
                      <span className="text-[9px] px-1.5 py-0.5 rounded font-bold bg-slate-100 text-slate-700">
                        {doc.file_type === 'email' ? 'Email' : 'Text'}
                      </span>
                    )}
                    
                    {/* Remove Document Button */}
                    <button
                      onClick={(e) => handleDeleteDocument(doc.id, e)}
                      className="p-1 hover:bg-rose-100 text-slate-400 hover:text-rose-600 rounded transition opacity-80 group-hover:opacity-100"
                      title="Remove document from dossier"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Document Page Viewer & Evidence Navigation */}
      <div className="flex-1 overflow-y-auto p-3.5 space-y-3">
        {activeDoc && currentDocumentPages.length > 0 ? (
          <div>
            {/* Page Pagination & Active Document Indicator */}
            <div className="flex items-center justify-between pb-2 mb-2 border-b border-slate-200 text-xs">
              <div className="min-w-0 pr-2">
                <span className="font-semibold text-slate-800 block truncate text-[11px]">
                  {activeDoc.filename}
                </span>
                <span className="text-[10px] text-slate-500">
                  Page {activePageNumber} of {currentDocumentPages.length}
                </span>
              </div>
              <div className="flex items-center space-x-1 flex-shrink-0">
                <button
                  onClick={() => dispatch(setActivePageNumber(Math.max(1, activePageNumber - 1)))}
                  disabled={activePageNumber <= 1}
                  className="p-1 rounded hover:bg-slate-200 disabled:opacity-40"
                  title="Previous Page"
                >
                  <ChevronLeft className="w-4 h-4 text-slate-600" />
                </button>
                <button
                  onClick={() => dispatch(setActivePageNumber(Math.min(currentDocumentPages.length, activePageNumber + 1)))}
                  disabled={activePageNumber >= currentDocumentPages.length}
                  className="p-1 rounded hover:bg-slate-200 disabled:opacity-40"
                  title="Next Page"
                >
                  <ChevronRight className="w-4 h-4 text-slate-600" />
                </button>
              </div>
            </div>

            {/* Page Content Display */}
            <div className="bg-slate-50 p-3 rounded-lg border border-slate-200 text-xs font-mono whitespace-pre-wrap text-slate-800 leading-relaxed max-h-[440px] overflow-y-auto">
              {activePage?.text || "No text on this page."}
            </div>

            {/* Extracted Evidence References */}
            {activeInvestigation?.current_data?.evidence && activeInvestigation.current_data.evidence.length > 0 && (
              <div className="mt-4 pt-3 border-t border-slate-200">
                <p className="text-[11px] font-bold text-slate-600 uppercase tracking-wider mb-2">
                  Traceable Evidence Snippets
                </p>
                <div className="space-y-1.5">
                  {activeInvestigation.current_data.evidence.map((ev) => {
                    const isSelected = selectedEvidenceId === ev.evidence_id;
                    const isForActiveDoc = (ev.document_id === activeDoc?.id || ev.filename === activeDoc?.filename);
                    return (
                      <div
                        key={ev.evidence_id}
                        onClick={() => handleEvidenceClick(ev)}
                        className={`p-2 rounded border text-xs cursor-pointer transition ${
                          isSelected 
                            ? 'bg-amber-50 border-amber-300 ring-2 ring-amber-400' 
                            : isForActiveDoc 
                              ? 'bg-white border-slate-200 hover:border-sky-300' 
                              : 'bg-slate-50 border-slate-200 hover:border-slate-300 opacity-80'
                        }`}
                      >
                        <div className="flex items-center justify-between mb-1">
                          <span className="font-semibold text-sky-800 font-mono text-[10px] truncate max-w-[200px]">
                            {ev.filename || 'Dossier'} • Pg {ev.page_number}
                          </span>
                          <span className="text-[9px] px-1.5 py-0.2 rounded font-bold bg-emerald-100 text-emerald-800 flex-shrink-0 ml-1">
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
            <p className="text-[11px] text-slate-400 mt-1">Upload one or more PDFs or paste incident text above.</p>
          </div>
        )}
      </div>

    </div>
  );
}
