
import { useState } from "react"

function App() {
  const [message, setMessage] = useState("")

  async function checkBackend() {
    try {
      const response = await fetch("http://127.0.0.1:8000/")
      const data = await response.json()

      setMessage(data.message)
    } catch {
  setMessage("Backend connection failed!")
}
  }

  return (
    <div className="min-h-screen bg-slate-900 flex items-center justify-center">
      <div className="bg-white rounded-2xl p-10 text-center shadow-xl">
        <h1 className="text-3xl font-bold text-blue-600">
          Incubyte Event Booking Project
        </h1>

        <button
          onClick={checkBackend}
          className="mt-6 bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700"
        >
          Check Backend Connection
        </button>

        <p className="mt-6 text-gray-600">
          {message}
        </p>
      </div>
    </div>
  )
}

export default App
