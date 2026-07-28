import { createSlice } from '@reduxjs/toolkit'

const initialState = {
  complaint: null,       // the current complaint object (form fields + risk_assessment)
  messages: [],          // chat_history for the co-pilot panel
  loading: false,
  error: null,
}

const complaintSlice = createSlice({
  name: 'complaint',
  initialState,
  reducers: {
    requestStarted(state) {
      state.loading = true
      state.error = null
    },
    requestFailed(state, action) {
      state.loading = false
      state.error = action.payload
    },
    complaintUpdated(state, action) {
      // action.payload is the ChatResponse: { reply, complaint }
      state.loading = false
      state.complaint = action.payload.complaint
      state.messages = action.payload.complaint.chat_history || []
    },
    complaintReset(state) {
      state.complaint = null
      state.messages = []
      state.error = null
      },
    complaintConfirmed(state, action) {
      state.loading = false
      state.complaint = action.payload
    },
    
  },
})

export const { requestStarted, requestFailed, complaintUpdated, complaintReset, complaintConfirmed } = complaintSlice.actions
export default complaintSlice.reducer