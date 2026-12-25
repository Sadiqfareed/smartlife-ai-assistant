
import { useEffect, useState } from 'react'


import {
  sendChatMessage,
  getMemories,
  createMemory,
  updateMemory,
  deleteMemory,
  getConversations,
  getConversation,
  renameConversation,
  getTasks,
  updateTask,
  deleteConversation
} from './api'


import type {
  ChatResponse,
  Memory,
  MemoryCategory,
  Conversation
} from './api'

import './App.css'

type Task = {
  id: string
  title: string
  description: string | null
  due_date: string | null
  priority: string
  status: 'pending' | 'in_progress' | 'completed'
  created_at: string
}

type ChatMessage = {
  role: 'user' | 'assistant'
  content: string
}

// Group conversations by their last activity date
const getConversationDateGroup = (updatedAt: string): string => {
  const date = new Date(updatedAt)
  const now = new Date()

  const today = new Date(
    now.getFullYear(),
    now.getMonth(),
    now.getDate()
  )

  const yesterday = new Date(today)
  yesterday.setDate(yesterday.getDate() - 1)

  const sevenDaysAgo = new Date(today)
  sevenDaysAgo.setDate(sevenDaysAgo.getDate() - 7)

  if (date >= today) {
    return 'Today'
  }

  if (date >= yesterday && date < today) {
    return 'Yesterday'
  }

  if (date >= sevenDaysAgo && date < yesterday) {
    return 'Previous 7 Days'
  }

  return 'Older'
}

function App() {
    // --------------------------------------------------
  // Memory management state
  // --------------------------------------------------

  const [memories, setMemories] = useState<Memory[]>([])
  const [memoryLoading, setMemoryLoading] = useState(false)
  const [memoryError, setMemoryError] = useState('')
  const [memorySuccess, setMemorySuccess] = useState('')

  const [memorySearch, setMemorySearch] = useState('')
  const [memoryCategory, setMemoryCategory] = useState('all')

  const [showMemoryForm, setShowMemoryForm] = useState(false)
  const [editingMemoryId, setEditingMemoryId] = useState<string | null>(null)

  const [memoryContent, setMemoryContent] = useState('')
  const [memoryFormCategory, setMemoryFormCategory] =
    useState<MemoryCategory>('preference')

  const [activePage, setActivePage] = useState('Dashboard')
  const [message, setMessage] = useState('')
    // Conversation history
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [conversationSearch, setConversationSearch] = useState('')
  const [conversationsLoading, setConversationsLoading] = useState(false)
  const [conversationError, setConversationError] = useState('')
    // Currently selected conversation
  const [conversationId, setConversationId] = useState<string | null>(null)
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([])
  const [loading, setLoading] = useState(false)
  const [chatError, setChatError] = useState('')

  const [tasks, setTasks] = useState<Task[]>([])

  // --------------------------------------------------
// Retrieve tasks from PostgreSQL
// --------------------------------------------------

const loadTasks = async () => {
  try {
    const response = await getTasks()
    setTasks(response.tasks)
  } catch (error) {
    console.error('Unable to load tasks:', error)
  }
}
  // --------------------------------------------------
  // Retrieve memories from PostgreSQL
  // --------------------------------------------------

  const loadMemories = async () => {
    setMemoryLoading(true)
    setMemoryError('')

    try {
      const response = await getMemories()
      setMemories(response.memories)
    } catch (error) {
      setMemoryError(
        error instanceof Error
          ? error.message
          : 'Unable to load memories.'
      )
    } finally {
      setMemoryLoading(false)
    }
  }

    // Load conversation history from PostgreSQL
  const loadConversations = async () => {
    setConversationsLoading(true)
    setConversationError('')

    try {
      const response = await getConversations()
      setConversations(response)
    } catch (error) {
      setConversationError(
        error instanceof Error
          ? error.message
          : 'Unable to load conversation history.'
      )
    } finally {
      setConversationsLoading(false)
    }
  }

    // Reopen an existing conversation
  const openConversation = async (id: string) => {
    setConversationError('')

    try {
      const response = await getConversation(id)

      setConversationId(response.conversation_id)
      setChatMessages(response.messages)
      setActivePage('AI Assistant')
    } catch (error) {
      setConversationError(
        error instanceof Error
          ? error.message
          : 'Unable to open conversation.'
      )
    }
  }

    // Rename a saved conversation
  const handleRenameConversation = async (id: string, currentTitle: string) => {
    const newTitle = window.prompt('Enter a new conversation title:', currentTitle)

    if (!newTitle || !newTitle.trim()) return

    try {
      await renameConversation(id, newTitle.trim())
      await loadConversations()
    } catch (error) {
      setConversationError(
        error instanceof Error ? error.message : 'Unable to rename conversation.'
      )
    }
  }

  // Delete a saved conversation
  const handleDeleteConversation = async (id: string) => {
    const confirmed = window.confirm('Are you sure you want to delete this conversation?')

    if (!confirmed) return

    try {
      await deleteConversation(id)

      if (conversationId === id) {
        setConversationId(null)
        setChatMessages([])
      }

      await loadConversations()
    } catch (error) {
      setConversationError(
        error instanceof Error ? error.message : 'Unable to delete conversation.'
      )
    }
  }


  // Load memories when the Memory page is opened
  useEffect(() => {
  if (activePage === 'Dashboard' || activePage === 'My Tasks') {
    void loadTasks()
  }

  if (activePage === 'Memory') {
    void loadMemories()
  }

  if (activePage === 'AI Assistant') {
    void loadConversations()
  }
}, [activePage])

    // Load conversation history when AI Assistant opens
  useEffect(() => {
    if (activePage === 'AI Assistant') {
      void loadConversations()
    }
  }, [activePage])

  const navigation = [
    { name: 'Dashboard', icon: '⌂' },
    { name: 'AI Assistant', icon: '✧' },
    { name: 'My Tasks', icon: '☑' },
    { name: 'Study Planner', icon: '▤' },
    { name: 'Documents', icon: '▧' },
    { name: 'Memory', icon: '◈' },
  ]

  const toggleTask = async (id: string) => {
  const task = tasks.find(item => item.id === id)

  if (!task) return

  const newStatus =
    task.status === 'completed' ? 'pending' : 'completed'

  try {
    const updatedTask = await updateTask(id, {
      status: newStatus
    })

    setTasks(current =>
      current.map(item =>
        item.id === id ? updatedTask : item
      )
    )
  } catch (error) {
    console.error('Unable to update task:', error)
    alert('Failed to update task. Please try again.')
  }
}

  const sendMessage = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    const userMessage = message.trim()

    if (!userMessage || loading) return

    setMessage('')
    setChatError('')
    setChatMessages(current => [
      ...current,
      { role: 'user', content: userMessage }
    ])
    setLoading(true)
    setActivePage('AI Assistant')

    try {
      const response: ChatResponse = await sendChatMessage(
        userMessage,
        conversationId ?? undefined
      )

      setConversationId(response.conversation_id)

      setChatMessages(current => [
        ...current,
        { role: 'assistant', content: response.answer }
      ])

      await loadConversations()

    } catch (error) {
      const errorMessage =
        error instanceof Error
          ? error.message
          : 'Something went wrong.'

      setChatError(errorMessage)
    } finally {
      setLoading(false)
    }
  }

  const startNewConversation = () => {
    if (loading) return

    setConversationId(null)
    setChatMessages([])
    setChatError('')
    setMessage('')
  }

  const completedTasks = tasks.filter(
  task => task.status === 'completed'
).length
    // --------------------------------------------------
  // Memory CRUD operations
  // --------------------------------------------------

  const resetMemoryForm = () => {
    setShowMemoryForm(false)
    setEditingMemoryId(null)
    setMemoryContent('')
    setMemoryFormCategory('preference')
  }

  const handleMemorySubmit = async (
    event: React.FormEvent<HTMLFormElement>
  ) => {
    event.preventDefault()

    const content = memoryContent.trim()

    if (!content) return

    setMemoryLoading(true)
    setMemoryError('')
    setMemorySuccess('')

    try {
      if (editingMemoryId) {
        await updateMemory(editingMemoryId, {
          category: memoryFormCategory,
          content
        })

        setMemorySuccess('Memory updated successfully.')
      } else {
        await createMemory(memoryFormCategory, content)

        setMemorySuccess('Memory created successfully.')
      }

      resetMemoryForm()
      await loadMemories()

    } catch (error) {
      setMemoryError(
        error instanceof Error
          ? error.message
          : 'Unable to save memory.'
      )
    } finally {
      setMemoryLoading(false)
    }
  }

  const handleEditMemory = (memory: Memory) => {
    setEditingMemoryId(memory.id)
    setMemoryFormCategory(memory.category)
    setMemoryContent(memory.content)
    setShowMemoryForm(true)
    setMemoryError('')
    setMemorySuccess('')
  }

  const handleDeleteMemory = async (memoryId: string) => {
    const confirmed = window.confirm(
      'Are you sure you want to delete this memory?'
    )

    if (!confirmed) return

    setMemoryLoading(true)
    setMemoryError('')
    setMemorySuccess('')

    try {
      await deleteMemory(memoryId)
      setMemorySuccess('Memory deleted successfully.')
      await loadMemories()
    } catch (error) {
      setMemoryError(
        error instanceof Error
          ? error.message
          : 'Unable to delete memory.'
      )
    } finally {
      setMemoryLoading(false)
    }
  }

  const filteredMemories = memories.filter(memory => {
    const matchesSearch = memory.content
      .toLowerCase()
      .includes(memorySearch.toLowerCase())

    const matchesCategory =
      memoryCategory === 'all' ||
      memory.category === memoryCategory

    return matchesSearch && matchesCategory
  })

  // Filter and group conversations by date
const filteredConversations = conversations.filter(conversation =>
  conversation.title
    .toLowerCase()
    .includes(conversationSearch.trim().toLowerCase())
)

const conversationGroups = [
  'Today',
  'Yesterday',
  'Previous 7 Days',
  'Older'
].map(group => ({
  title: group,
  conversations: filteredConversations.filter(
    conversation =>
      getConversationDateGroup(conversation.updated_at) === group
  )
})).filter(group => group.conversations.length > 0)

  const memoryCategories: MemoryCategory[] = [
    'preference',
    'project',
    'goal',
    'learning',
    'technical_context'
  ]

  return (
    <div className="app-layout">

      {/* Sidebar */}

      <aside className="sidebar">

        <div className="brand">
          <div className="brand-logo">S</div>
          <div>
            <h2>SmartLife</h2>
            <span>AI Assistant</span>
          </div>
        </div>

        <div className="sidebar-section">
          <p className="sidebar-label">WORKSPACE</p>

          {navigation.map(item => (
            <button
              key={item.name}
              className={`nav-item ${activePage === item.name ? 'active' : ''}`}
              onClick={() => setActivePage(item.name)}
            >
              <span className="nav-icon">{item.icon}</span>
              {item.name}
            </button>
          ))}
        </div>

        <div className="sidebar-bottom">

          <button
            className={`nav-item ${activePage === 'Settings' ? 'active' : ''}`}
            onClick={() => setActivePage('Settings')}
          >
            <span className="nav-icon">⚙</span>
            Settings
          </button>

          <div className="profile">
            <div className="avatar">F</div>
            <div>
              <strong>My Workspace</strong>
              <span>Personal Account</span>
            </div>
          </div>

        </div>
      </aside>

      {/* Main Content */}

      <main className="main-content">

        <header className="topbar">
          <div>
            <span className="breadcrumb">Workspace /</span>
            <strong>{activePage}</strong>
          </div>

          <div className="topbar-right">
            <span className="online-status">
              <span className="status-dot"></span>
              Local AI
            </span>

            <button className="notification-button" aria-label="Notifications">
              ♧
            </button>

            <div className="avatar small-avatar">F</div>
          </div>
        </header>

        {/* Dashboard */}

        {activePage === 'Dashboard' && (

          <div className="dashboard">

            <section className="welcome-section">
              <div>
                <span className="eyebrow">YOUR PERSONAL AI WORKSPACE</span>
                <h1>Welcome back!</h1>
                <p>
                  Your ideas, tasks and learning journey — all in one place.
                </p>
              </div>

              <div className="welcome-decoration">✧</div>
            </section>

            {/* Statistics */}

            <section className="stats-grid">

              <div className="stat-card">
                <div className="stat-icon purple">☑</div>
                <span>My Tasks</span>
                <h2>{tasks.length}</h2>
                <small>{completedTasks} completed</small>
              </div>

              <div className="stat-card">
                <div className="stat-icon blue">✧</div>
                <span>AI Assistant</span>
                <h2>Ready</h2>
                <small>Local AI workspace</small>
              </div>

              <div className="stat-card">
                <div className="stat-icon orange">▤</div>
                <span>Study Planner</span>
                <h2>Active</h2>
                <small>Keep learning every day</small>
              </div>

              <div className="stat-card">
                <div className="stat-icon green">◈</div>
                <span>Personal Memory</span>
                <h2>Enabled</h2>
                <small>Persistent memory system</small>
              </div>

            </section>

            {/* Dashboard Grid */}

            <section className="content-grid">

              <div className="panel tasks-panel">

                <div className="panel-heading">
                  <div>
                    <h3>My Tasks</h3>
                    <p>Keep track of your priorities</p>
                  </div>

                  <button
                    className="text-button"
                    onClick={() => setActivePage('My Tasks')}
                  >
                    View all →
                  </button>
                </div>

                <div className="task-list">

                  {tasks.map(task => (
                    <label className="task-row" key={task.id}>
                      <input
                      type="checkbox"
                      checked={task.status === 'completed'}
                      onChange={() => toggleTask(task.id)}
                      />

                      <span className={task.status === 'completed' ? 'task-done' : ''}>
                        {task.title}
                      </span>

                      <span className={`priority ${task.priority.toLowerCase()}`}>
                        {task.priority}
                      </span>

                    </label>
                  ))}

                </div>
              </div>

              {/* Assistant Preview */}

              <div className="panel assistant-panel">

                <div className="assistant-heading">
                  <div className="assistant-icon">✧</div>

                  <div>
                    <h3>SmartLife AI</h3>
                    <p>Your intelligent personal assistant</p>
                  </div>
                </div>

                <div className="assistant-message">
                  Hello! I'm your SmartLife assistant. What would you like
                  to work on today?
                </div>

                <form className="chat-input" onSubmit={sendMessage}>

                  <input
                    value={message}
                    onChange={event => setMessage(event.target.value)}
                    placeholder="Ask me anything..."
                    disabled={loading}
                  />

                  <button
                    type="submit"
                    aria-label="Send message"
                    disabled={loading || !message.trim()}
                  >
                    ↑
                  </button>

                </form>

                <small className="assistant-note">
                  Powered by your local Qwen3 model
                </small>

              </div>

              {/* Study Planner */}

              <div className="panel study-panel">

                <div className="panel-heading">
                  <div>
                    <h3>Learning & Development</h3>
                    <p>Your personal learning space</p>
                  </div>

                  <span className="study-icon">▤</span>
                </div>

                <div className="study-content">
                  <strong>Continue your journey</strong>

                  <p>
                    Build skills, explore ideas and achieve your goals.
                  </p>

                  <button onClick={() => setActivePage('Study Planner')}>
                    Open Study Planner →
                  </button>
                </div>

              </div>

              {/* Memory */}

              <div className="panel memory-panel">

                <div className="panel-heading">
                  <div>
                    <h3>Personal Memory</h3>
                    <p>Your assistant remembers useful context</p>
                  </div>

                  <span className="memory-icon">◈</span>
                </div>

                <div className="memory-content">
                  <span className="memory-tag">PREFERENCE</span>

                  <p>
                    Practical Python examples and step-by-step instructions.
                  </p>

                  <button onClick={() => setActivePage('Memory')}>
                    Manage memories →
                  </button>
                </div>

              </div>

            </section>

            <footer className="dashboard-footer">
              SmartLife AI Assistant · Your personal productivity workspace
            </footer>

          </div>
        )}

        {/* AI Assistant */}

        {activePage === 'AI Assistant' && (

          <section className="chat-page">

            <div className="chat-page-header">
              <h1>AI Assistant</h1>
              <p>Chat with your personal SmartLife AI assistant.</p>
            </div>

<div className="conversation-layout">

  {/* Conversation History Sidebar */}
  <aside className="conversation-sidebar">

    <h3>Chat History</h3>

    <input
  type="text"
  className="conversation-search"
  placeholder="Search conversations..."
  value={conversationSearch}
  onChange={event => setConversationSearch(event.target.value)}
/>

    {conversationsLoading && (
      <p className="conversation-empty">Loading conversations...</p>
    )}

    {conversationError && (
      <p className="conversation-empty">{conversationError}</p>
    )}

    {!conversationsLoading && conversations.length === 0 && (
      <p className="conversation-empty">
        No previous conversations yet.
      </p>
    )}

    <div className="conversation-list">

{conversationGroups.map(group => (
  <div className="conversation-group" key={group.title}>
    <h4 className="conversation-group-title">
      {group.title}
    </h4>

    {group.conversations.map(conversation => (
      <div
        key={conversation.id}
        className={`conversation-item ${
          conversationId === conversation.id ? 'active' : ''
        }`}
        onClick={() => void openConversation(conversation.id)}
      >
        <div className="conversation-item-title">
          {conversation.title}
          </div>

        <div className="conversation-item-date">
          {new Date(conversation.updated_at).toLocaleString([], {
            hour: '2-digit',minute: '2-digit',day: '2-digit',month: 'short'
          })}
          </div>
<div
  className="conversation-menu"
  onClick={event => event.stopPropagation()}
>
  <details>
    <summary
      className="conversation-menu-trigger"
      aria-label="Conversation options"
    >
      ⋯
    </summary>

    <div className="conversation-menu-dropdown">
      <button
  onClick={event => {
    event.currentTarget
      .closest('details')
      ?.removeAttribute('open');

    void handleRenameConversation(
      conversation.id,
      conversation.title
    );
  }}
>
  Rename
</button>

      <button
  className="conversation-menu-delete"
  onClick={event => {
    event.currentTarget
      .closest('details')
      ?.removeAttribute('open');

    void handleDeleteConversation(conversation.id);
  }}
>
  Delete
</button>
      </div>
          </details>
    </div>
  </div>
    ))}
  </div>
))}

    </div>

  </aside>

  {/* Main Chat Area */}
  <div className="conversation-main">

    <div className="chat-workspace">

              <div className="chat-toolbar">

                <div className="chat-toolbar-info">

                  <div className="assistant-icon">✧</div>

                  <div>
                    <h3>SmartLife AI · Qwen3</h3>
                    <p>Running locally with Ollama</p>
                  </div>

                </div>

                <button
                  className="chat-new-button"
                  onClick={startNewConversation}
                  disabled={loading}
                >
                  + New chat
                </button>

              </div>

              <div className="chat-messages">

                {chatMessages.length === 0 && (

                  <div className="chat-empty-state">
                    <div className="placeholder-icon">✧</div>

                    <h2>How can I help you today?</h2>

                    <p>
                      Ask questions, manage tasks, plan your learning,
                      or discuss your projects.
                    </p>
                  </div>

                )}

                {chatMessages.map((chatMessage, index) => (

                  <div
                    key={index}
                    className={`chat-message ${chatMessage.role}`}
                  >

                    <div className="chat-message-avatar">
                      {chatMessage.role === 'user' ? 'F' : '✧'}
                    </div>

                    <div className="chat-message-content">
                      {chatMessage.content}
                    </div>

                  </div>

                ))}

                {loading && (
                  <div className="chat-loading">
                    SmartLife is thinking...
                  </div>
                )}

              </div>

              {chatError && (
                <div className="chat-error" role="alert">
                  {chatError}
                </div>
              )}

              <div className="chat-composer">

                <form onSubmit={sendMessage}>

                  <input
                    value={message}
                    onChange={event => setMessage(event.target.value)}
                    placeholder="Message SmartLife AI..."
                    disabled={loading}
                  />

                  <button
                    className="chat-send-button"
                    type="submit"
                    disabled={loading || !message.trim()}
                    aria-label="Send message"
                  >
                    ↑
                  </button>

                </form>

                <small className="chat-disclaimer">
                  SmartLife AI · Local Qwen3 model · Your personal assistant
                </small>

              </div> {/* chat-composer */}

            </div> {/* chat-workspace */}

          </div>  {/* conversation-main */}

        </div> {/* conversation-layout */}
            
        </section>

      )}


        {/* Memory Management */}

        {activePage === 'Memory' && (

          <section className="memory-management">

            <div className="memory-page-header">
              <div>
                <h1>Personal Memory</h1>
                <p>Manage what SmartLife remembers about you.</p>
              </div>

              <button
                className="memory-add-button"
                onClick={() => {
                  resetMemoryForm()
                  setShowMemoryForm(true)
                  setMemoryError('')
                  setMemorySuccess('')
                }}
              >
                + Add Memory
              </button>
            </div>

            {/* Statistics */}

            <div className="memory-stat-card">
              <span>Total Saved Memories</span>
              <h2>{memories.length}</h2>
              <small>Your persistent personal knowledge</small>
            </div>

            {/* Search and Filter */}

            <div className="memory-controls">

              <input
                type="search"
                placeholder="Search your memories..."
                value={memorySearch}
                onChange={event => setMemorySearch(event.target.value)}
              />

              <select
                value={memoryCategory}
                onChange={event => setMemoryCategory(event.target.value)}
              >
                <option value="all">All Categories</option>

                {memoryCategories.map(category => (
                  <option key={category} value={category}>
                    {category.replace('_', ' ')}
                  </option>
                ))}

              </select>

            </div>

            {/* Notifications */}

            {memoryError && (
              <div className="memory-error" role="alert">
                {memoryError}
              </div>
            )}

            {memorySuccess && (
              <div className="memory-success" role="status">
                {memorySuccess}
              </div>
            )}

            {/* Add / Edit Form */}

            {showMemoryForm && (

              <form
                className="memory-form"
                onSubmit={handleMemorySubmit}
              >

                <h3>
                  {editingMemoryId ? 'Edit Memory' : 'Add New Memory'}
                </h3>

                <label htmlFor="memory-category">
                  Category
                </label>

                <select
                  id="memory-category"
                  value={memoryFormCategory}
                  onChange={event =>
                    setMemoryFormCategory(
                      event.target.value as MemoryCategory
                    )
                  }
                >
                  {memoryCategories.map(category => (
                    <option key={category} value={category}>
                      {category.replace('_', ' ')}
                    </option>
                  ))}
                </select>

                <label htmlFor="memory-content">
                  Memory Content
                </label>

                <textarea
                  id="memory-content"
                  value={memoryContent}
                  onChange={event => setMemoryContent(event.target.value)}
                  placeholder="Enter information SmartLife should remember..."
                  rows={4}
                  required
                />

                <div className="memory-form-actions">

                  <button
                    type="submit"
                    disabled={memoryLoading || !memoryContent.trim()}
                  >
                    {memoryLoading
                      ? 'Saving...'
                      : editingMemoryId
                        ? 'Update Memory'
                        : 'Save Memory'}
                  </button>

                  <button
                    type="button"
                    className="memory-cancel-button"
                    onClick={resetMemoryForm}
                  >
                    Cancel
                  </button>

                </div>

              </form>

            )}

            {/* Memory List */}

            <div className="memory-list">

              <div className="memory-list-heading">
                <h2>Saved Memories</h2>
                <span>{filteredMemories.length} memories</span>
              </div>

              {memoryLoading && memories.length === 0 && (
                <p className="memory-empty">
                  Loading memories...
                </p>
              )}

              {!memoryLoading && filteredMemories.length === 0 && (
                <div className="memory-empty">
                  <div className="placeholder-icon">◈</div>
                  <h3>No memories found</h3>
                  <p>
                    Try another search or add a new memory.
                  </p>
                </div>
              )}

              {filteredMemories.map(memory => (

                <article className="memory-card" key={memory.id}>

                  <div className="memory-card-content">

                    <span className="memory-tag">
                      {memory.category.replace('_', ' ')}
                    </span>

                    <p>{memory.content}</p>

                    <small>
                      Updated: {new Date(memory.updated_at).toLocaleDateString()}
                    </small>

                  </div>

                  <div className="memory-card-actions">

                    <button
                      onClick={() => handleEditMemory(memory)}
                    >
                      Edit
                    </button>

                    <button
                      className="memory-delete-button"
                      onClick={() => handleDeleteMemory(memory.id)}
                    >
                      Delete
                    </button>

                  </div>

                </article>

              ))}

            </div>

          </section>

        )}

        {/* Other Placeholder Pages */}

        {activePage !== 'Dashboard' &&
          activePage !== 'AI Assistant' &&
          activePage !== 'Memory' && (

          <section className="placeholder-page">

            <div className="placeholder-icon">✧</div>

            <h1>{activePage}</h1>

            <p>
              Your {activePage.toLowerCase()} workspace will be developed
              in the next steps.
            </p>

            <button onClick={() => setActivePage('Dashboard')}>
              ← Back to Dashboard
            </button>

            </section>
          )}

      </main>
    </div>
  )
}

export default App