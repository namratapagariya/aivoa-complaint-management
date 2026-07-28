import ComplaintForm from './components/ComplaintForm'
import CoPilotChat from './components/CoPilotChat'

function App() {
  return (
    <div className="h-screen flex flex-col bg-slate-100">
      <header className="px-6 py-4 bg-white border-b border-slate-200 shadow-sm">
        <h1 className="text-xl font-bold text-indigo-600">AIVOA Complaint Management System</h1>
      </header>

      <div className="flex-1 flex overflow-hidden p-4 gap-4">
        <div className="w-1/2 rounded-xl border border-slate-200 bg-white overflow-hidden shadow-sm">
          <ComplaintForm />
        </div>
        <div className="w-1/2 rounded-xl border border-slate-200 bg-white overflow-hidden shadow-sm">
          <CoPilotChat />
        </div>
      </div>
    </div>
  )
}

export default App