import { useDispatch, useSelector } from 'react-redux'
import { useState } from 'react'
import { complaintReset, complaintConfirmed } from '../store/complaintSlice'
import { confirmComplaint } from '../api/complaintApi'

function FormField({ label, value }) {
  return (
    <div>
      <label className="block text-xs font-medium text-slate-500 mb-1">{label}</label>
      <div className="w-full px-3 py-2 rounded-lg border border-slate-200 bg-slate-50 text-sm text-slate-800 min-h-[38px] flex items-center">
        {value || <span className="text-slate-300">—</span>}
      </div>
    </div>
  )
}

function SectionCard({ title, children }) {
  return (
    <div className="mb-5 rounded-xl border border-slate-200 p-4">
      <h3 className="text-sm font-semibold text-slate-700 mb-3">{title}</h3>
      <div className="grid grid-cols-2 gap-3">{children}</div>
    </div>
  )
}

const SEVERITY_STYLES = {
  Minor: 'bg-yellow-100 text-yellow-800',
  Major: 'bg-orange-100 text-orange-800',
  Critical: 'bg-red-100 text-red-800',
}

function RiskAssessmentPanel({ risk }) {
  const severityClass = SEVERITY_STYLES[risk?.severity] || 'bg-slate-100 text-slate-500'

  return (
    <div className="rounded-xl border border-slate-200 p-4">
      <h3 className="text-sm font-semibold text-slate-700 mb-3">AI Co-pilot Risk Assessment</h3>
      <div className="grid grid-cols-3 gap-3 mb-3">
        <div className="rounded-lg bg-slate-50 p-3">
          <p className="text-xs text-slate-500 mb-1">Severity</p>
          <span className={`inline-block px-2 py-0.5 rounded-full text-xs font-semibold ${severityClass}`}>
            {risk?.severity || '—'}
          </span>
        </div>
        <div className="rounded-lg bg-slate-50 p-3">
          <p className="text-xs text-slate-500 mb-1">Next Action</p>
          <p className="text-sm text-slate-800">{risk?.next_action || '—'}</p>
        </div>
        <div className="rounded-lg bg-slate-50 p-3">
          <p className="text-xs text-slate-500 mb-1">Root Cause Hint</p>
          <p className="text-sm text-slate-800">{risk?.root_cause_hint || '—'}</p>
        </div>
      </div>

      <div className="rounded-lg bg-slate-50 p-3 mb-3">
        <p className="text-xs text-slate-500 mb-1">Reasoning</p>
        <p className="text-sm text-slate-800">{risk?.reasoning || '—'}</p>
      </div>

      <div className="rounded-lg bg-indigo-50 border border-indigo-100 p-3 mb-3">
        <p className="text-xs text-indigo-500 mb-1 font-medium">CAPA Recommendation</p>
        <p className="text-sm text-indigo-900">{risk?.capa_recommendation || '—'}</p>
      </div>

      <div className="grid grid-cols-2 gap-3">
        <div className="rounded-lg bg-slate-50 p-3">
          <p className="text-xs text-slate-500 mb-1">Missing Fields</p>
          <p className="text-sm text-slate-800">
            {risk?.completeness_status && risk.completeness_status !== 'complete'
              ? risk.completeness_status
              : 'None — complaint is complete'}
          </p>
        </div>
        <div className="rounded-lg bg-slate-50 p-3">
          <p className="text-xs text-slate-500 mb-1">Summary</p>
          <p className="text-sm text-slate-800">{risk?.summary || '—'}</p>
        </div>
      </div>
    </div>
  )
}

export default function ComplaintForm() {
  const dispatch = useDispatch()
  const complaint = useSelector((state) => state.complaint.complaint)
  const [confirming, setConfirming] = useState(false)
  const [confirmError, setConfirmError] = useState(null)

  const isSubmitted = complaint?.status === 'Submitted'
  const c = complaint || {} // always render fields, values default to empty

  function handleReset() {
    dispatch(complaintReset())
  }

  async function handleSaveComplaint() {
    if (!complaint?.id) return
    setConfirming(true)
    setConfirmError(null)
    try {
      const updated = await confirmComplaint(complaint.id)
      dispatch(complaintConfirmed(updated))
    } catch (err) {
      setConfirmError(err.message || 'Failed to save complaint')
    } finally {
      setConfirming(false)
    }
  }

  return (
    <div className="h-full flex flex-col bg-white">
      <div className="flex-1 overflow-y-auto p-6">
        <div className="flex items-center justify-between mb-1">
          <h2 className="text-lg font-semibold text-slate-800">Log Customer Complaint</h2>
          <span
            className={`px-2 py-0.5 rounded-full text-xs font-medium ${
              isSubmitted
                ? 'bg-green-100 text-green-700'
                : complaint
                ? 'bg-purple-100 text-purple-700'
                : 'bg-slate-100 text-slate-400'
            }`}
          >
            {isSubmitted ? 'Submitted' : complaint ? 'Auto-filled by AI' : 'Awaiting input'}
          </span>
        </div>
        <p className="text-xs text-slate-400 mb-4">AI will auto-fill and update the details.</p>
        {c.is_duplicate && (
          <div className="mb-4 rounded-lg bg-amber-50 border border-amber-200 px-3 py-2 text-xs text-amber-800">
            ⚠️ Possible duplicate of complaint #{c.duplicate_of_id}
          </div>
        )}
        <SectionCard title="Origin & Customer Details">
          <FormField label="Complaint Source" value={c.complaint_source} />
          <FormField label="Customer Name" value={c.customer_name} />
          <FormField label="Country" value={c.country} />
        </SectionCard>

        <SectionCard title="Product & Batch Identification">
          <FormField label="Product Name" value={c.product_name} />
          <FormField label="Strength / Grade" value={c.product_strength} />
          <FormField label="Dosage Form" value={c.dosage_form} />
          <FormField label="Batch / Lot Number" value={c.batch_number} />
          <FormField label="Manufacturing Date" value={c.manufacturing_date} />
          <FormField label="Expiry Date" value={c.expiry_date} />
        </SectionCard>

        <SectionCard title="Complaint Details">
          <FormField label="Complaint Type" value={c.complaint_type} />
          <FormField label="Priority" value={c.priority} />
          <FormField label="Date Received" value={c.date_received} />
          <FormField label="Affected Quantity" value={c.affected_quantity} />
          <FormField label="Unit" value={c.unit} />
          <div className="col-span-2">
            <FormField label="Complaint Description" value={c.complaint_description} />
          </div>
        </SectionCard>

        <RiskAssessmentPanel risk={c.risk_assessment} />
      </div>

      <div className="px-6 py-4 border-t border-slate-200 bg-white">
        {confirmError && <p className="text-xs text-red-600 mb-2">{confirmError}</p>}
        <div className="flex gap-3">
          <button
            type="button"
            onClick={handleReset}
            className="flex-1 px-4 py-2 rounded-lg border border-slate-300 text-slate-600 text-sm font-medium hover:bg-slate-50"
          >
            Reset Form
          </button>
          <button
            type="button"
            onClick={handleSaveComplaint}
            disabled={!complaint || confirming || isSubmitted}
            className="flex-1 px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isSubmitted ? 'Complaint Saved' : confirming ? 'Saving...' : 'Save Complaint'}
          </button>
        </div>
      </div>
    </div>
  )
}