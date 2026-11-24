import React, { useState } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { 
  FileText, 
  Search, 
  Filter, 
  Clock, 
  CheckCircle2, 
  AlertCircle, 
  ArrowRight, 
  FolderPlus,
  PlayCircle,
  FlaskConical,
  Layers
} from 'lucide-react';
import { setViewMode, setActiveInvestigation, setSourceDocuments, setCurrentDocumentPages, setActivePageNumber } from '../store/investigationSlice';
import api from '../api/client';

export default function Dashboard({ onNewInvestigation, onLoadDemoScenario }) {
  const dispatch = useDispatch();
  const { investigationList } = useSelector((state) => state.investigation);
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('ALL');

  const filtered = investigationList.filter((inv) => {
    const matchesSearch = 
      (inv.investigation_title || '').toLowerCase().includes(searchTerm.toLowerCase()) ||
      (inv.batch_number || '').toLowerCase().includes(searchTerm.toLowerCase()) ||
      (inv.investigation_id_display || '').toLowerCase().includes(searchTerm.toLowerCase());
    const matchesStatus = statusFilter === 'ALL' || inv.status === statusFilter;
    return matchesSearch && matchesStatus;
  });

  const handleOpenInvestigation = async (invId) => {
    try {
      const res = await api.get(`/investigations/${invId}`);
      dispatch(setActiveInvestigation(res.data.investigation));
      dispatch(setSourceDocuments(res.data.documents || []));
      if (res.data.latest_document_pages && res.data.latest_document_pages.length > 0) {
        dispatch(setCurrentDocumentPages(res.data.latest_document_pages));
        dispatch(setActivePageNumber(1));
      }
      dispatch(setViewMode('workspace'));
    } catch (err) {
      console.error('Failed to load investigation details:', err);
    }
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case 'REVIEWED':
        return (
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800 border border-emerald-200">
            <CheckCircle2 className="w-3 h-3 mr-1" /> Human Reviewed
          </span>
        );
      case 'READY_FOR_REVIEW':
        return (
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-sky-100 text-sky-800 border border-sky-200">
            <Clock className="w-3 h-3 mr-1" /> Ready for Review
          </span>
        );
      case 'ANALYZING':
        return (
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-100 text-amber-800 border border-amber-200 animate-pulse">
            <Layers className="w-3 h-3 mr-1" /> AI Analyzing...
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-slate-100 text-slate-800 border border-slate-300">
            Draft
          </span>
        );
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      
      {/* Overview Metric Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs font-medium text-slate-500 uppercase tracking-wider">Total Investigations</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">{investigationList.length}</p>
          </div>
          <div className="bg-slate-100 p-3 rounded-lg text-slate-600">
            <FileText className="w-6 h-6" />
          </div>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs font-medium text-slate-500 uppercase tracking-wider">Ready for QA Review</p>
            <p className="text-2xl font-bold text-sky-600 mt-1">
              {investigationList.filter(i => i.status === 'READY_FOR_REVIEW').length}
            </p>
          </div>
          <div className="bg-sky-50 p-3 rounded-lg text-sky-600">
            <Clock className="w-6 h-6" />
          </div>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs font-medium text-slate-500 uppercase tracking-wider">Reviewed & Confirmed</p>
            <p className="text-2xl font-bold text-emerald-600 mt-1">
              {investigationList.filter(i => i.status === 'REVIEWED').length}
            </p>
          </div>
          <div className="bg-emerald-50 p-3 rounded-lg text-emerald-600">
            <CheckCircle2 className="w-6 h-6" />
          </div>
        </div>

        <div className="bg-gradient-to-br from-pharma-navy to-slate-800 p-5 rounded-xl text-white shadow-sm flex flex-col justify-between">
          <div>
            <p className="text-xs font-medium text-sky-300 uppercase tracking-wider">Fictional Scenario Demo</p>
            <p className="text-sm font-semibold mt-1">API-X-014 OOS Impurity</p>
          </div>
          <button
            onClick={onLoadDemoScenario}
            className="mt-3 inline-flex items-center space-x-1.5 text-xs bg-sky-500 hover:bg-sky-400 text-white font-medium px-3 py-1.5 rounded-lg transition"
          >
            <PlayCircle className="w-3.5 h-3.5" />
            <span>Launch Quick Demo</span>
          </button>
        </div>
      </div>

      {/* Filter and Table Card */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        
        {/* Table Toolbar */}
        <div className="p-4 border-b border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="relative flex-1 max-w-md">
            <Search className="w-4 h-4 absolute left-3 top-3 text-slate-400" />
            <input
              type="text"
              placeholder="Search by title, batch number, or investigation ID..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-9 pr-4 py-2 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-sky-500"
            />
          </div>

          <div className="flex items-center space-x-2">
            <Filter className="w-4 h-4 text-slate-400" />
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="border border-slate-300 rounded-lg text-sm px-3 py-2 bg-white text-slate-700 focus:outline-none focus:ring-2 focus:ring-sky-500"
            >
              <option value="ALL">All Statuses</option>
              <option value="DRAFT">Draft</option>
              <option value="ANALYZING">Analyzing</option>
              <option value="READY_FOR_REVIEW">Ready for Review</option>
              <option value="REVIEWED">Reviewed</option>
            </select>

            <button
              onClick={onNewInvestigation}
              className="inline-flex items-center space-x-1.5 bg-sky-600 hover:bg-sky-500 text-white text-sm font-medium px-4 py-2 rounded-lg transition"
            >
              <FolderPlus className="w-4 h-4" />
              <span>New RCA</span>
            </button>
          </div>
        </div>

        {/* Table */}
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-sm">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200 text-xs font-semibold text-slate-600 uppercase tracking-wider">
                <th className="px-6 py-3.5">Investigation ID</th>
                <th className="px-6 py-3.5">Investigation Title</th>
                <th className="px-6 py-3.5">Batch / API</th>
                <th className="px-6 py-3.5">Status</th>
                <th className="px-6 py-3.5">Last Updated</th>
                <th className="px-6 py-3.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {filtered.length === 0 ? (
                <tr>
                  <td colSpan="6" className="text-center py-12 text-slate-500">
                    <FlaskConical className="w-10 h-10 mx-auto text-slate-300 mb-2" />
                    <p className="font-medium text-slate-700">No investigations found</p>
                    <p className="text-xs text-slate-400 mt-1">Create a new investigation or load the precomputed synthetic scenario.</p>
                    <button
                      onClick={onLoadDemoScenario}
                      className="mt-4 inline-flex items-center space-x-1.5 bg-sky-50 text-sky-700 hover:bg-sky-100 border border-sky-300 text-xs font-semibold px-3 py-1.5 rounded-lg transition"
                    >
                      <PlayCircle className="w-3.5 h-3.5" />
                      <span>Load Scenario API-X-014</span>
                    </button>
                  </td>
                </tr>
              ) : (
                filtered.map((inv) => (
                  <tr key={inv.id} className="hover:bg-slate-50/80 transition">
                    <td className="px-6 py-4 font-mono font-medium text-sky-700">
                      {inv.investigation_id_display || inv.id.substring(0, 8)}
                    </td>
                    <td className="px-6 py-4">
                      <p className="font-semibold text-slate-900">{inv.investigation_title}</p>
                    </td>
                    <td className="px-6 py-4">
                      <div className="text-xs">
                        <span className="font-mono bg-slate-100 text-slate-700 px-1.5 py-0.5 rounded border border-slate-200">
                          {inv.batch_number || 'N/A'}
                        </span>
                        {inv.api_name && (
                          <span className="ml-2 text-slate-500">{inv.api_name}</span>
                        )}
                      </div>
                    </td>
                    <td className="px-6 py-4">
                      {getStatusBadge(inv.status)}
                    </td>
                    <td className="px-6 py-4 text-xs text-slate-500">
                      {inv.updated_at ? new Date(inv.updated_at).toLocaleDateString() : 'N/A'}
                    </td>
                    <td className="px-6 py-4 text-right">
                      <button
                        onClick={() => handleOpenInvestigation(inv.id)}
                        className="inline-flex items-center space-x-1 text-sky-600 hover:text-sky-800 font-medium text-xs hover:underline"
                      >
                        <span>Open Workspace</span>
                        <ArrowRight className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

      </div>

    </div>
  );
}
