import { useState, useRef } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { requestStarted, requestFailed, complaintUpdated } from '../store/complaintSlice'
import { sendChatMessage, uploadComplaintDocument } from '../api/complaintApi'

export default function CoPilotChat() {
  const dispatch = useDispatch()
  const complaint = useSelector((state) => state.complaint.complaint)
  const messages = useSelector((state) => state.complaint.messages)
  const loading = useSelector((state) => state.complaint.loading)
  const error = useSelector((state) => state.complaint.error)

  const [input, setInput] = useState('')
  const fileInputRef = useRef(null)

  const complaintId = complaint?.id ?? null

  async function handleSend() {
    const trimmed = input.trim()
    if (!trimmed || loading) return

    dispatch(requestStarted())
    setInput('')

    try {
      const result = await sendChatMessage(trimmed, complaintId)
      dispatch(complaintUpdated(result))
    } catch (err) {
      dispatch(requestFailed(err.message || 'Something went wrong'))
    }
  }

  async function handleFileUpload(e) {
    const file = e.target.files?.[0]
    if (!file) return

    dispatch(requestStarted())

    try {
      const result = await uploadComplaintDocument(file)
      dispatch(complaintUpdated(result))
    } catch (err) {
      dispatch(requestFailed(err.message || 'Failed to process document'))
    } finally {
      e.target.value = '' // allow re-uploading the same filename later
    }
  }

  function handleKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="h-full flex flex-col bg-slate-50">
      <div className="px-6 py-4 border-b border-slate-200 bg-white">
        <h2 className="text-lg font-semibold text-slate-800">AIVOA Co-pilot</h2>
        <p className="text-xs text-slate-500">
          {complaintId ? `Editing complaint #${complaintId}` : 'Describe a complaint to log it'}
        </p>
      </div>

      <div className="flex-1 overflow-y-auto px-6 py-4 space-y-3">
        {messages.length === 0 && (
          <p className="text-sm text-slate-400 italic">
            Try: "Apollo Pharmacy reported discolored capsules in amoxicillin capsules 500mg"
          </p>
        )}

        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[80%] px-4 py-2 rounded-2xl text-sm ${
                msg.role === 'user'
                  ? 'bg-indigo-600 text-white rounded-br-sm'
                  : idx === messages.length - 1 && msg.role !== 'user'
                  ? 'bg-green-50 border border-green-200 text-green-800 rounded-bl-sm'
                  : 'bg-white border border-slate-200 text-slate-800 rounded-bl-sm'
              }`}
            >
              {msg.content}
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex justify-start">
            <div className="max-w-[80%] px-4 py-2 rounded-2xl text-sm bg-white border border-slate-200 text-slate-400 italic">
              Thinking...
            </div>
          </div>
        )}

        {error && (
          <div className="flex justify-start">
            <div className="max-w-[80%] px-4 py-2 rounded-2xl text-sm bg-red-50 border border-red-200 text-red-700">
              {error}
            </div>
          </div>
        )}
      </div>

      <div className="px-6 py-4 border-t border-slate-200 bg-white">
        <div className="flex items-end gap-2">
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            disabled={loading}
            className="shrink-0 px-3 py-2 rounded-lg border border-slate-300 text-slate-500 hover:bg-slate-100 disabled:opacity-50"
            title="Upload complaint document (PDF/txt/eml)"
          >
            📎
          </button>
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.txt,.eml"
            onChange={handleFileUpload}
            className="hidden"
          />

          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            disabled={loading}
            rows={1}
            placeholder="Describe the complaint, or provide an edit..."
            className="flex-1 resize-none px-3 py-2 rounded-lg border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
          />

          <button
            type="button"
            onClick={handleSend}
            disabled={loading || !input.trim()}
            className="shrink-0 px-4 py-2 rounded-lg bg-blue-600 text-white text-sm font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Send
          </button>
        </div>
      </div>
    </div>
  )
}