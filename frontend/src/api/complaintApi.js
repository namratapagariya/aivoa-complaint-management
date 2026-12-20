import axios from 'axios'
const API_BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const API_BASE_URL = `${API_BASE}/api`;

const client = axios.create({
  baseURL: API_BASE_URL,
})

/**
 * Log or edit a complaint via natural language.
 * complaintId: null for a new complaint (log tool), or an existing id (edit tool)
 */
export async function sendChatMessage(message, complaintId = null) {
  const response = await client.post('/chat', {
    message,
    complaint_id: complaintId,
  })
  return response.data // { reply, complaint }
}

/**
 * Upload a PDF/txt/eml document to extract a new complaint.
 */
export async function uploadComplaintDocument(file) {
  const formData = new FormData()
  formData.append('file', file)

  const response = await client.post('/upload-document', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return response.data // { reply, complaint }
}

/**
 * Fetch a complaint by id.
 */
export async function getComplaint(complaintId) {
  const response = await client.get(`/complaints/${complaintId}`)
  return response.data
}
export async function confirmComplaint(complaintId) {
  const response = await client.patch(`/complaints/${complaintId}/confirm`)
  return response.data // returns the complaint directly, not { reply, complaint }
}