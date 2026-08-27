import { useState } from 'react'
import './App.css'

function App() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(false)

  const executeSimulation = async () => {
    setLoading(true)
    try {
      // AQUÍ: Cambia la parte final de la URL por tu ruta exacta
      const response = await fetch('http://localhost:8000/api/v1/simulations/demo', {
        method: 'POST', // Cambia a 'GET' si tu endpoint usa @app.get
        headers: {
          'Content-Type': 'application/json'
        }
      })

      const result = await response.json()
      setData(result)
    } catch (error) {
      console.error("Connection error:", error)
      setData({ error: "Could not connect to the API. Check the console." })
    }
    setLoading(false)
  }

  return (
    <div style={{ padding: '2rem', fontFamily: 'system-ui, sans-serif', maxWidth: '800px', margin: '0 auto' }}>
      <h1>✈️ Airport Digital Twin</h1>
      <p>Delay Simulator powered by AI and Polars</p>

      <button
        onClick={executeSimulation}
        disabled={loading}
        style={{ padding: '10px 20px', fontSize: '16px', cursor: 'pointer', backgroundColor: '#007bff', color: 'white', border: 'none', borderRadius: '5px' }}
      >
        {loading ? "Calculating predictions..." : "Execute Full Simulation"}
      </button>

      {data && (
        <div style={{ marginTop: '20px', textAlign: 'left', backgroundColor: '#1e1e1e', color: '#00ff00', padding: '15px', borderRadius: '8px', overflowX: 'auto' }}>
          <h3>AI Results:</h3>
          <pre>{JSON.stringify(data, null, 2)}</pre>
        </div>
      )}
    </div>
  )
}

export default App