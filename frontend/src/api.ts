
const API_BASE_URL = 'http://localhost:8000'

// --------------------------------------------------
// Task interfaces
// --------------------------------------------------

export interface Task {
  id: string
  title: string
  description: string | null
  due_date: string | null
  priority: string
  status: 'pending' | 'in_progress' | 'completed'
  created_at: string
}

export interface TaskResponse {
  total: number
  tasks: Task[]
}

// --------------------------------------------------
// Retrieve tasks
// --------------------------------------------------

export async function getTasks(
  status?: Task['status']
): Promise<TaskResponse> {
  const query = status
    ? `?status=${encodeURIComponent(status)}`
    : ''

  const response = await fetch(`${API_BASE_URL}/tasks${query}`)

  if (!response.ok) {
    const error = await response.json().catch(() => null)
    throw new Error(error?.detail || 'Unable to retrieve tasks')
  }

  return response.json()
}
// --------------------------------------------------
// Update task
// --------------------------------------------------

export async function updateTask(
  taskId: string,
  updates: {
    title?: string
    status?: Task['status']
  }
): Promise<Task> {
  const response = await fetch(
    `${API_BASE_URL}/tasks/${encodeURIComponent(taskId)}`,
    {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(updates)
    }
  )

  if (!response.ok) {
    const error = await response.json().catch(() => null)
    throw new Error(error?.detail || 'Unable to update task')
  }

  const data = await response.json()
  return data.task
}

// --------------------------------------------------
// Chat interfaces
// --------------------------------------------------

export interface ChatResponse {
  conversation_id: string
  answer: string
  history: {
    role: 'user' | 'assistant'
    content: string
  }[]
}

// --------------------------------------------------
// Conversation interface
// --------------------------------------------------

export interface Conversation {
  id: string
  title: string
  created_at: string
  updated_at: string
}

// --------------------------------------------------
// Memory interfaces
// --------------------------------------------------

export type MemoryCategory =
  | 'preference'
  | 'project'
  | 'goal'
  | 'learning'
  | 'technical_context'

export interface Memory {
  id: string
  category: MemoryCategory
  content: string
  created_at: string
  updated_at: string
}

export interface MemoryResponse {
  total: number
  memories: Memory[]
}

// --------------------------------------------------
// Send AI chat message
// --------------------------------------------------

export async function sendChatMessage(
  message: string,
  conversationId?: string
): Promise<ChatResponse> {
  const response = await fetch(`${API_BASE_URL}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      message,
      conversation_id: conversationId ?? null
    })
  })

  if (!response.ok) {
    const error = await response.json().catch(() => null)

    throw new Error(
      error?.detail || `Chat request failed: ${response.status}`
    )
  }

  return response.json()
}

// --------------------------------------------------
// Retrieve conversations
// --------------------------------------------------

export async function getConversations(): Promise<Conversation[]> {
  const response = await fetch(`${API_BASE_URL}/conversations`)

  if (!response.ok) {
    throw new Error('Unable to retrieve conversations')
  }

  const data = await response.json()

  return data.conversations
}


// --------------------------------------------------
// Retrieve messages from an existing conversation
// --------------------------------------------------

export async function getConversation(
  conversationId: string
): Promise<{
  conversation_id: string
  messages: {
    role: 'user' | 'assistant'
    content: string
  }[]
}> {
  const response = await fetch(
    `${API_BASE_URL}/conversations/${encodeURIComponent(conversationId)}`
  )

  if (!response.ok) {
    const error = await response.json().catch(() => null)
    throw new Error(error?.detail || 'Unable to retrieve conversation')
  }

  return response.json()
}

// --------------------------------------------------
// Rename a conversation
// --------------------------------------------------

export async function renameConversation(
  conversationId: string,
  title: string
): Promise<Conversation> {
  const response = await fetch(
    `${API_BASE_URL}/conversations/${encodeURIComponent(conversationId)}`,
    {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ title })
    }
  )

  if (!response.ok) {
    const error = await response.json().catch(() => null)
    throw new Error(error?.detail || 'Unable to rename conversation')
  }

  const data = await response.json()
  return data.conversation
}

// --------------------------------------------------
// Delete a conversation
// --------------------------------------------------

export async function deleteConversation(
  conversationId: string
): Promise<void> {
  const response = await fetch(
    `${API_BASE_URL}/conversations/${encodeURIComponent(conversationId)}`,
    {
      method: 'DELETE'
    }
  )

  if (!response.ok) {
    const error = await response.json().catch(() => null)
    throw new Error(error?.detail || 'Unable to delete conversation')
  }
}


// --------------------------------------------------
// Retrieve memories
// --------------------------------------------------

export async function getMemories(
  category?: MemoryCategory
): Promise<MemoryResponse> {
  const query = category
    ? `?category=${encodeURIComponent(category)}`
    : ''

  const response = await fetch(`${API_BASE_URL}/memories${query}`)

  if (!response.ok) {
    const error = await response.json().catch(() => null)
    throw new Error(error?.detail || 'Unable to retrieve memories')
  }

  return response.json()
}

// --------------------------------------------------
// Create memory
// --------------------------------------------------

export async function createMemory(
  category: MemoryCategory,
  content: string
): Promise<Memory> {
  const response = await fetch(`${API_BASE_URL}/memories`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ category, content })
  })

  if (!response.ok) {
    const error = await response.json().catch(() => null)
    throw new Error(error?.detail || 'Unable to create memory')
  }

  const data = await response.json()
  return data.memory
}

// --------------------------------------------------
// Update memory
// --------------------------------------------------

export async function updateMemory(
  memoryId: string,
  updates: {
    category?: MemoryCategory
    content?: string
  }
): Promise<Memory> {
  const response = await fetch(
    `${API_BASE_URL}/memories/${encodeURIComponent(memoryId)}`,
    {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(updates)
    }
  )

  if (!response.ok) {
    const error = await response.json().catch(() => null)
    throw new Error(error?.detail || 'Unable to update memory')
  }

  const data = await response.json()
  return data.memory
}

// --------------------------------------------------
// Delete memory
// --------------------------------------------------

export async function deleteMemory(
  memoryId: string
): Promise<void> {
  const response = await fetch(
    `${API_BASE_URL}/memories/${encodeURIComponent(memoryId)}`,
    {
      method: 'DELETE'
    }
  )

  if (!response.ok) {
    const error = await response.json().catch(() => null)
    throw new Error(error?.detail || 'Unable to delete memory')
  }
}
