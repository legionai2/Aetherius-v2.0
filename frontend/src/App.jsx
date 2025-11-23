import { useState, useEffect, useRef } from 'react'
import './App.css'

const API_URL = 'http://localhost:5000/api'

function App() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [activeTab, setActiveTab] = useState('chat')
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const sendMessage = async (e) => {
    e.preventDefault()
    if (!input.trim() || loading) return

    const userMessage = input.trim()
    setInput('')
    setMessages(prev => [...prev, { role: 'user', content: userMessage }])
    setLoading(true)

    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userMessage })
      })

      const data = await response.json()
      setMessages(prev => [...prev, { role: 'assistant', content: data.response }])
    } catch (error) {
      setMessages(prev => [...prev, { 
        role: 'assistant', 
        content: '⚠️ Error connecting to JARVIS. Is the server running?' 
      }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen jarvis-gradient">
      <header className="border-b border-jarvis-blue/20 backdrop-blur-sm">
        <div className="container mx-auto px-4 py-4">
          <h1 className="text-3xl font-bold glow-text text-jarvis-blue">
            ⚡ JARVIS
          </h1>
          <p className="text-gray-400 text-sm">Personal AI Assistant</p>
        </div>
      </header>

      <nav className="border-b border-jarvis-blue/10">
        <div className="container mx-auto px-4">
          <div className="flex space-x-4 overflow-x-auto">
            {['chat', 'tasks', 'notes', 'weather', 'habits'].map(tab => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`px-4 py-3 capitalize whitespace-nowrap ${
                  activeTab === tab 
                    ? 'border-b-2 border-jarvis-blue text-jarvis-blue' 
                    : 'text-gray-400 hover:text-gray-200'
                }`}
              >
                {tab}
              </button>
            ))}
          </div>
        </div>
      </nav>

      <main className="container mx-auto px-4 py-6">
        {activeTab === 'chat' && (
          <div className="max-w-4xl mx-auto">
            <div className="jarvis-card rounded-lg p-4 mb-4 h-[60vh] overflow-y-auto">
              {messages.length === 0 && (
                <div className="text-center text-gray-400 mt-20">
                  <p className="text-xl mb-2">👋 Good day, Sir</p>
                  <p>How may I be of assistance?</p>
                </div>
              )}
              
              {messages.map((msg, idx) => (
                <div key={idx} className={`mb-4 ${msg.role === 'user' ? 'text-right' : ''}`}>
                  <div className={`inline-block max-w-[80%] p-3 rounded-lg ${
                    msg.role === 'user' 
                      ? 'bg-jarvis-blue/20 text-white' 
                      : 'bg-gray-800/50 text-gray-100'
                  }`}>
                    <p className="whitespace-pre-wrap">{msg.content}</p>
                  </div>
                </div>
              ))}
              
              {loading && (
                <div className="text-left">
                  <div className="inline-block bg-gray-800/50 p-3 rounded-lg">
                    <div className="flex space-x-2">
                      <div className="w-2 h-2 bg-jarvis-blue rounded-full animate-bounce"></div>
                      <div className="w-2 h-2 bg-jarvis-blue rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
                      <div className="w-2 h-2 bg-jarvis-blue rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                    </div>
                  </div>
                </div>
              )}
              
              <div ref={messagesEndRef} />
            </div>

            <form onSubmit={sendMessage} className="jarvis-card rounded-lg p-4">
              <div className="flex gap-2">
                <input
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  placeholder="Type your message..."
                  className="flex-1 bg-gray-900/50 border border-jarvis-blue/30 rounded-lg px-4 py-3 text-white focus:outline-none focus:border-jarvis-blue"
                  disabled={loading}
                />
                <button
                  type="submit"
                  disabled={loading || !input.trim()}
                  className="bg-jarvis-blue hover:bg-jarvis-blue/80 disabled:bg-gray-600 disabled:cursor-not-allowed px-6 py-3 rounded-lg font-medium transition-colors"
                >
                  Send
                </button>
              </div>
            </form>
          </div>
        )}

        {activeTab !== 'chat' && (
          <div className="jarvis-card rounded-lg p-8 text-center">
            <p className="text-gray-400 text-lg">
              {activeTab.charAt(0).toUpperCase() + activeTab.slice(1)} module coming soon...
            </p>
            <p className="text-sm text-gray-500 mt-2">
              This feature is currently under development
            </p>
          </div>
        )}
      </main>
    </div>
  )
}

export default App
