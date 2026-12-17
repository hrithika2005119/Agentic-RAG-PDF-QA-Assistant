
import { useState, useEffect } from 'react'
import './App.css'

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'

function App() {
  const [selectedFile, setSelectedFile] = useState(null)
  const [isUploading, setIsUploading] = useState(false)
  const [uploadMessage, setUploadMessage] = useState('')
  const [uploadError, setUploadError] = useState('')
  const [chunksIndexed, setChunksIndexed] = useState(null)

  const [question, setQuestion] = useState('')
  const [isAsking, setIsAsking] = useState(false)
  const [askError, setAskError] = useState('')

  const [conversations, setConversations] = useState([])
  const [isLoadingHistory, setIsLoadingHistory] = useState(false)
  const [activeConversationId, setActiveConversationId] = useState(null)
  const [messages, setMessages] = useState([])

  // Load conversation history
  async function refreshConversations() {
    try {
      const response = await fetch(`${API}/conversations`)
      const data = await response.json()

      if (!response.ok) {
        throw new Error('Failed to load conversations.')
      }

      setConversations(data.conversations || [])
    } catch (error) {
      console.error('History refresh error:', error)
    }
  }

  useEffect(() => {
    async function fetchConversations() {
      setIsLoadingHistory(true)

      try {
        const response = await fetch(`${API}/conversations`)
        const data = await response.json()

        if (!response.ok) {
          throw new Error('Failed to load chat history.')
        }

        setConversations(data.conversations || [])
      } catch (error) {
        console.error('Chat history error:', error)
      } finally {
        setIsLoadingHistory(false)
      }
    }

    fetchConversations()
  }, [])

  // Select PDF file
  function handleFileChange(event) {
    const file = event.target.files[0]
    if (!file) return

    if (file.type !== 'application/pdf') {
      alert('Please select a PDF file.')
      event.target.value = ''
      return
    }

    if (file.size > 20 * 1024 * 1024) {
      alert('File size must be below 20 MB.')
      event.target.value = ''
      return
    }

    setSelectedFile(file)
    setUploadMessage('')
    setUploadError('')
  }

  // Upload PDF
  async function handleUpload() {
    if (!selectedFile) {
      setUploadError('Please select a PDF first.')
      return
    }

    setIsUploading(true)
    setUploadMessage('')
    setUploadError('')

    const formData = new FormData()
    formData.append('file', selectedFile)

    try {
      const response = await fetch(`${API}/upload`, {
        method: 'POST',
        body: formData,
      })

      const data = await response.json()

      if (!response.ok || data.error) {
        throw new Error(
          data.detail || data.error || 'Upload failed.'
        )
      }

      setChunksIndexed(data.chunks_indexed)
      setActiveConversationId(data.conversation_id)
      setMessages([])

      await refreshConversations()
      setUploadMessage(data.message)
    } catch (error) {
      setUploadError(error.message)
    } finally {
      setIsUploading(false)
    }
  }

  // Ask question
  async function handleAsk() {
    if (!question.trim()) {
      setAskError('Please enter a question.')
      return
    }

    setIsAsking(true)
    setAskError('')

    try {
      const response = await fetch(
        `${API}/ask?question=${encodeURIComponent(question)}`,
        { method: 'POST' }
      )

      const data = await response.json()

      if (!response.ok || data.error) {
        throw new Error(
          data.error || data.detail || 'Failed to get an answer.'
        )
      }

      setMessages(previous => [
        ...previous,
        { role: 'user', content: question },
        {
          role: 'assistant',
          content: data.answer,
          sources: data.sources || [],
        },
      ])

      setQuestion('')
    } catch (error) {
      setAskError(error.message)
    } finally {
      setIsAsking(false)
    }
  }

  // Open previous conversation
  async function handleOpenConversation(conversationId) {
    try {
      const response = await fetch(
        `${API}/conversations/${conversationId}`
      )

      const data = await response.json()

      if (!response.ok || data.error) {
        throw new Error(
          data.error || 'Unable to open conversation.'
        )
      }

      setActiveConversationId(conversationId)
      setMessages(data.messages || [])
      setAskError('')
      setUploadMessage('Document ready')
    } catch (error) {
      console.error('Open conversation error:', error)
    }
  }

  // Delete conversation
  async function handleDeleteConversation(conversationId) {
    const confirmed = window.confirm(
      'Are you sure you want to delete this conversation?'
    )

    if (!confirmed) return

    try {
      const response = await fetch(
        `${API}/conversations/${conversationId}`,
        { method: 'DELETE' }
      )

      const data = await response.json()

      if (!response.ok || data.error) {
        throw new Error(
          data.error || 'Failed to delete conversation.'
        )
      }

      if (activeConversationId === conversationId) {
        handleNewChat()
      }

      await refreshConversations()
    } catch (error) {
      alert(error.message)
    }
  }

  // Start new chat
  function handleNewChat() {
    setActiveConversationId(null)
    setSelectedFile(null)
    setUploadMessage('')
    setUploadError('')
    setChunksIndexed(null)
    setQuestion('')
    setAskError('')
    setMessages([])
  }

  // Scroll to upload section
  function scrollToUpload() {
    document.getElementById('upload-section')?.scrollIntoView({
      behavior: 'smooth',
    })
  }

  const documentReady = Boolean(
    uploadMessage || activeConversationId
  )

  return (
    <div className="app-shell">

      {/* Top Header */}
      <header className="topbar">
        <a className="topbar-brand" href="#home">
          <span className="brand-icon">P</span>
          <span>Paper<span>Mind</span></span>
        </a>

        <nav className="topbar-nav">
          <a href="#home">⌂ Home</a>
          <a href="#how-it-works">♧ How It Works</a>
          <a href="#features">✦ Features</a>
        </nav>
      </header>

      {/* Dashboard Body */}
      <div className="dashboard-body">

        {/* Sidebar */}
        <aside className="sidebar">

          <button
            className="new-chat-button"
            onClick={handleNewChat}
          >
            <span>＋</span> New Chat
          </button>

          {/* Chat History */}
          <div className="history-section">

            <div className="history-heading">
              <h3>
                <span>◷</span> CHAT HISTORY
              </h3>
            </div>

            {isLoadingHistory && (
              <p className="empty-history">
                Loading history...
              </p>
            )}

            {!isLoadingHistory && conversations.length === 0 && (
              <p className="empty-history">
                No conversations yet.
              </p>
            )}

            {conversations.map((conversation) => (
              <div
                className="conversation-item"
                key={conversation.id}
              >
                <button
                  className="conversation-open"
                  onClick={() =>
                    handleOpenConversation(conversation.id)
                  }
                >
                  <span className="chat-history-icon">💬</span>

                  <span className="conversation-title">
                    {conversation.title}
                  </span>

                  
                </button>

                <button
                  className="delete-chat"
                  onClick={() =>
                    handleDeleteConversation(conversation.id)
                  }
                  title="Delete chat"
                  aria-label="Delete chat"
                >
                  🗑
                </button>
              </div>
            ))}

          </div>
        </aside>

        {/* Main Content */}
        <main className="dashboard-main">

          {/* Welcome Hero */}
          <section className="dashboard-hero" id="home">

            <div className="hero-content">

              <span className="tagline">
                WELCOME TO PAPERMIND
              </span>

              <h1>
                Welcome to PaperMind!
                <br />
                <span>Your documents, made easier.</span>
              </h1>

              <p>
                Your AI-powered PDF assistant is here.
                Upload your documents, ask questions and
                discover answers effortlessly.
              </p>

              <button
                className="hero-welcome-button"
                onClick={scrollToUpload}
              >
                Get Started →
              </button>

            </div>

            <div className="hero-illustration">

              <div className="hero-document document-one">
                <span /><span /><span /><i>✦</i>
              </div>

              <div className="hero-document document-two">
                <span /><span /><span />
              </div>

              <div className="hero-robot">

                <div className="robot-antenna" />

                <div className="robot-head">
                  <div className="robot-face">⌣</div>
                </div>

                <div className="robot-body">
                  <span className="robot-book">P</span>
                </div>

                <div className="robot-arm arm-left" />
                <div className="robot-arm arm-right" />

              </div>

              <span className="hero-star star-one">✦</span>
              <span className="hero-star star-two">✧</span>

            </div>
          </section>

          {/* Upload and Chat Workspace */}
          <section className="workspace" id="upload-section">

            {/* Upload Panel */}
            <div className="upload-card">

              <div className="panel-heading">

                <span className="panel-icon upload-panel-icon">
                  ⇧
                </span>

                <div>
                  <h2>Upload Your Document</h2>
                  <p>
                    Choose a PDF file to start your conversation.
                  </p>
                </div>

              </div>

              <div className="upload-drop-area">

                <div className="pdf-icon">
                  <span>PDF</span>
                </div>

                <p className="drop-primary">
                  Drag &amp; drop your PDF here
                </p>

                <p className="drop-or">or</p>

                <label
                  htmlFor="pdf-upload"
                  className="upload-button"
                >
                  <span>▰</span> Choose PDF
                </label>

                <input
                  id="pdf-upload"
                  type="file"
                  accept=".pdf,application/pdf"
                  onChange={handleFileChange}
                  hidden
                />

              </div>

              {selectedFile && (
                <div className="selected-file">

                  <div className="selected-file-icon">
                    PDF
                  </div>

                  <div className="selected-file-info">
                    <p>{selectedFile.name}</p>

                    <small>
                      {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB
                    </small>
                  </div>

                  <span className="file-check">✓</span>

                </div>
              )}

              {documentReady && !selectedFile && (
                <div className="selected-file">

                  <div className="selected-file-icon">
                    PDF
                  </div>

                  <div className="selected-file-info">
                    <p>Document uploaded</p>

                    <small>
                      {chunksIndexed ?? 'Ready to chat'}
                    </small>
                  </div>

                  <span className="file-check">✓</span>

                </div>
              )}

              {selectedFile && (
                <button
                  className="upload-submit"
                  onClick={handleUpload}
                  disabled={isUploading}
                >
                  {isUploading
                    ? 'Uploading...'
                    : '➤ Upload Document'}
                </button>
              )}

              {uploadMessage && (
                <p className="upload-message">
                  <span>✓</span> {uploadMessage}
                </p>
              )}

              {uploadError && (
                <p className="upload-error">
                  {uploadError}
                </p>
              )}

              <p className="upload-note">
                ✦ &nbsp; PDF files only · Maximum size: 20 MB
              </p>

            </div>

            {/* Chat Panel */}
            <div className="chat-card">

              <div className="chat-panel-header">

                <span className="panel-icon chat-panel-icon">
                  •••
                </span>

                <div>
                  <h2>Chat with PaperMind</h2>
                  <p>
                    Ask anything about your document.
                  </p>
                </div>

                {documentReady && (
                  <span className="document-status">
                    <i /> Document Ready
                  </span>
                )}

              </div>

              {(documentReady || activeConversationId) ? (
                <>

                  {/* Chat Messages */}
                  <div className="chat-messages">

                    {messages.map((message, index) => (

                      <div
                        className={`chat-message ${
                          message.role === 'user'
                            ? 'user-message'
                            : 'bot-message'
                        }`}
                        key={message.id || index}
                      >

                        {/* Separate User and Bot Avatars */}
                        <div
                          className={`message-avatar ${
                            message.role === 'user'
                              ? 'user-avatar'
                              : 'bot-avatar'
                          }`}
                        >
                          {message.role === 'user' ? '👤' : '🤖'}
                        </div>

                        <div className="message-content">

                          <strong>
                            {message.role === 'user'
                              ? 'You'
                              : 'PaperMind'}
                          </strong>

                          <p>{message.content}</p>

                          {message.sources?.length > 0 && (
                            <div className="sources-area">

                              <strong className="sources-title">
                                ▣ &nbsp; Sources ({message.sources.length})
                              </strong>

                              <div className="sources-grid">

                                {message.sources.map(
                                  (source, sourceIndex) => (

                                    <div
                                      className="source-item"
                                      key={sourceIndex}
                                    >

                                      <strong>
                                        ▤ &nbsp; Page {source.page}
                                      </strong>

                                      <p>{source.text}</p>

                                    </div>

                                  )
                                )}

                              </div>
                            </div>
                          )}

                        </div>
                      </div>

                    ))}

                  </div>

                  {/* Question Input */}
                  <div className="question-box">

                    <span className="question-sparkle">✦</span>

                    <input
                      type="text"
                      placeholder="Ask a question about your document..."
                      value={question}
                      onChange={event =>
                        setQuestion(event.target.value)
                      }
                      onKeyDown={event => {
                        if (event.key === 'Enter' && !isAsking) {
                          handleAsk()
                        }
                      }}
                    />

                    <button
                      onClick={handleAsk}
                      disabled={isAsking}
                    >
                      {isAsking ? '...' : '➤'}
                    </button>

                  </div>

                  {askError && (
                    <p className="upload-error">
                      {askError}
                    </p>
                  )}

                </>
              ) : (

                <div className="chat-empty-state">

                  <span>•••</span>

                  <h3>Your AI assistant is ready</h3>

                  <p>
                    Upload a PDF to start asking questions
                    and exploring your document.
                  </p>

                </div>

              )}

            </div>
          </section>

          {/* How It Works */}
          <section
            className="how-it-works"
            id="how-it-works"
          >

            <div className="how-intro">
              <h2>How It Works?</h2>
              <p>Get started in just 3 simple steps.</p>
            </div>

            <div className="how-step">
              <span className="step-number">1</span>
              <span className="step-icon">▤</span>
              <strong>Upload<br />Your PDF</strong>
            </div>

            <span className="step-arrow">→</span>

            <div className="how-step">
              <span className="step-number">2</span>
              <span className="step-icon">▤</span>
              <strong>Ask<br />Questions</strong>
            </div>

            <span className="step-arrow">→</span>

            <div className="how-step">
              <span className="step-number">3</span>
              <span className="step-icon success-icon">✓</span>
              <strong>Get Accurate<br />Answers</strong>
            </div>

            <button
              className="how-cta"
              onClick={scrollToUpload}
            >
              Get Started <span>→</span>
            </button>

          </section>

          {/* PaperMind Features */}
          <section className="features-section" id="features">

            <div className="features-heading">
              <span className="tagline">FEATURES</span>
              <h2>Explore PaperMind</h2>
              <p>
                Everything you need to understand your PDFs, in one place.
              </p>
            </div>

            <div className="features-grid">

              <div className="feature-card">
                <div className="feature-icon">📄</div>
                <h3>PDF Upload</h3>
                <p>Upload and process your PDF documents easily.</p>
              </div>

              <div className="feature-card">
                <div className="feature-icon">🧠</div>
                <h3>Smart Search</h3>
                <p>Find relevant information from your documents.</p>
              </div>

              <div className="feature-card">
                <div className="feature-icon">💬</div>
                <h3>AI Chat</h3>
                <p>Ask questions and get answers in natural language.</p>
              </div>

              <div className="feature-card">
                <div className="feature-icon">📚</div>
                <h3>Chat History</h3>
                <p>Access your previous document conversations.</p>
              </div>

            </div>
          </section>

          {/* Footer */}
          <footer className="dashboard-footer">
            PaperMind · Your documents, made easier.
          </footer>

        </main>
      </div>
    </div>
  )
}

export default App
