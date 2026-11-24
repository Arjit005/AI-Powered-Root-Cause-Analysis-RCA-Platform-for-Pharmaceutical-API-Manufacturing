import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  investigationList: [],
  activeInvestigation: null,
  sourceDocuments: [],
  currentDocumentPages: [],
  activeDocumentId: null,
  activePageNumber: 1,
  selectedEvidenceId: null,
  currentRun: null,
  isAnalyzing: false,
  llmStatus: null,
  viewMode: 'workspace', // 'dashboard' or 'workspace'
  activeTab: 'details', // 'details', '5whys', 'fishbone', 'hypotheses', 'capa'
  isReviewModalOpen: false,
  notification: null
};

export const investigationSlice = createSlice({
  name: 'investigation',
  initialState,
  reducers: {
    setInvestigationList: (state, action) => {
      state.investigationList = action.payload;
    },
    setActiveInvestigation: (state, action) => {
      state.activeInvestigation = action.payload;
    },
    updateInvestigationField: (state, action) => {
      const { fieldPath, value } = action.payload;
      if (!state.activeInvestigation) return;
      if (!state.activeInvestigation.current_data) {
        state.activeInvestigation.current_data = {};
      }
      
      const parts = fieldPath.split('.');
      let target = state.activeInvestigation.current_data;
      for (let i = 0; i < parts.length - 1; i++) {
        if (!target[parts[i]]) target[parts[i]] = {};
        target = target[parts[i]];
      }
      target[parts[parts.length - 1]] = value;

      // Keep top-level activeInvestigation in sync for batch_number, api_name, and title
      if (fieldPath === 'product_batch.batch_number') {
        state.activeInvestigation.batch_number = value;
      } else if (fieldPath === 'product_batch.api_name') {
        state.activeInvestigation.api_name = value;
      } else if (fieldPath === 'investigation_title') {
        state.activeInvestigation.investigation_title = value;
      }

      // Update provenance
      if (!state.activeInvestigation.current_data.field_provenances) {
        state.activeInvestigation.current_data.field_provenances = {};
      }
      const existing = state.activeInvestigation.current_data.field_provenances[fieldPath] || {};
      state.activeInvestigation.current_data.field_provenances[fieldPath] = {
        ...existing,
        field_path: fieldPath,
        current_user_value: value,
        is_user_modified: true,
        provenance: 'USER_EDITED',
        last_modified_at: new Date().toISOString()
      };
    },
    setSourceDocuments: (state, action) => {
      state.sourceDocuments = action.payload || [];
      if (action.payload && action.payload.length > 0) {
        const exists = action.payload.some(d => d.id === state.activeDocumentId);
        if (!exists) {
          state.activeDocumentId = action.payload[0].id;
        }
      } else {
        state.activeDocumentId = null;
      }
    },
    setActiveDocumentId: (state, action) => {
      state.activeDocumentId = action.payload;
    },
    setCurrentDocumentPages: (state, action) => {
      state.currentDocumentPages = action.payload;
    },
    setActivePageNumber: (state, action) => {
      state.activePageNumber = action.payload;
    },
    setSelectedEvidenceId: (state, action) => {
      state.selectedEvidenceId = action.payload;
    },
    setCurrentRun: (state, action) => {
      state.currentRun = action.payload;
      if (action.payload && (action.payload.status === 'PROCESSING' || action.payload.status === 'QUEUED')) {
        state.isAnalyzing = true;
      } else {
        state.isAnalyzing = false;
      }
    },
    setLLMStatus: (state, action) => {
      state.llmStatus = action.payload;
    },
    setViewMode: (state, action) => {
      state.viewMode = action.payload;
    },
    setActiveTab: (state, action) => {
      state.activeTab = action.payload;
    },
    setReviewModalOpen: (state, action) => {
      state.isReviewModalOpen = action.payload;
    },
    setHypothesisReviewStatus: (state, action) => {
      const { hypothesisId, status } = action.payload;
      if (!state.activeInvestigation?.current_data?.root_cause_hypotheses) return;
      if (status === 'REJECTED') {
        // Discard / remove rejected hypothesis completely from the investigation
        state.activeInvestigation.current_data.root_cause_hypotheses = 
          state.activeInvestigation.current_data.root_cause_hypotheses.filter(h => h.hypothesis_id !== hypothesisId);
      } else {
        const hyp = state.activeInvestigation.current_data.root_cause_hypotheses.find(h => h.hypothesis_id === hypothesisId);
        if (hyp) {
          hyp.human_review_status = status;
        }
      }
    },
    setCAPAReviewStatus: (state, action) => {
      const { capaId, status } = action.payload;
      if (!state.activeInvestigation?.current_data?.capa_recommendations) return;
      if (status === 'REJECTED') {
        // Discard / remove rejected CAPA recommendation completely from the investigation
        state.activeInvestigation.current_data.capa_recommendations = 
          state.activeInvestigation.current_data.capa_recommendations.filter(c => c.capa_id !== capaId);
      } else {
        const capa = state.activeInvestigation.current_data.capa_recommendations.find(c => c.capa_id === capaId);
        if (capa) {
          capa.review_status = status;
        }
      }
    },
    removeFiveWhysStep: (state, action) => {
      const stepId = action.payload;
      if (!state.activeInvestigation?.current_data?.five_whys) return;
      state.activeInvestigation.current_data.five_whys = 
        state.activeInvestigation.current_data.five_whys.filter(w => (w.step_id || w.sequence_number) !== stepId);
    },
    removeFishboneFactor: (state, action) => {
      const factorId = action.payload;
      if (!state.activeInvestigation?.current_data?.fishbone?.factors) return;
      state.activeInvestigation.current_data.fishbone.factors = 
        state.activeInvestigation.current_data.fishbone.factors.filter(f => f.factor_id !== factorId);
    },
    setNotification: (state, action) => {
      state.notification = action.payload;
    },
    clearNotification: (state) => {
      state.notification = null;
    }
  }
});

export const {
  setInvestigationList,
  setActiveInvestigation,
  updateInvestigationField,
  setSourceDocuments,
  setActiveDocumentId,
  setCurrentDocumentPages,
  setActivePageNumber,
  setSelectedEvidenceId,
  setCurrentRun,
  setLLMStatus,
  setViewMode,
  setActiveTab,
  setReviewModalOpen,
  setHypothesisReviewStatus,
  setCAPAReviewStatus,
  removeFiveWhysStep,
  removeFishboneFactor,
  setNotification,
  clearNotification
} = investigationSlice.actions;

export default investigationSlice.reducer;
