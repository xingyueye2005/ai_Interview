import type { User, InterviewRecord, InterviewRecordDetail } from '@/types'

// 后端基础地址。
// - 开发环境：由 vite 代理 /agent 到 http://localhost:8000（见 vite.config.ts）
// - 生产环境：前后端同域，直接走根路径
const API_BASE = ''

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(API_BASE + path, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    let msg = `请求失败：${res.status} ${res.statusText}`
    try {
      const err = await res.json()
      if (err && err.detail) msg = String(err.detail)
    } catch {
      /* ignore */
    }
    throw new Error(msg)
  }
  return (await res.json()) as T
}

// ---------------- Auth API（保留 mock，避免影响登录页） ----------------
export const login = async (email: string, _password: string): Promise<{ token: string; user: User }> => {
  // mock：直接返回一个本地登录态
  return {
    token: 'mock-token-' + Date.now(),
    user: { id: '1', email, name: email.split('@')[0] || '面试者' },
  }
}

export const register = async (name: string, email: string): Promise<{ token: string; user: User }> => {
  return {
    token: 'mock-token-' + Date.now(),
    user: { id: Date.now().toString(), email, name },
  }
}

export const sendVerifyCode = async (_email: string): Promise<{ success: boolean; message: string }> => {
  return { success: true, message: '验证码已发送（演示环境未真实发送）' }
}

export const logout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('user')
}

export const getCurrentUser = (): User | null => {
  const userStr = localStorage.getItem('user')
  return userStr ? (JSON.parse(userStr) as User) : null
}

export const isAuthenticated = (): boolean => {
  return !!localStorage.getItem('token')
}

// ---------------- Resume / Interview API（接入真实后端） ----------------

// 后端 agent 路由前缀
const AGENT_PREFIX = '/agent'

export const uploadResume = async (
  file: File
): Promise<{ resumeId: string; filename?: string; preview?: string; parsedData?: { name: string; position: string } }> => {
  const form = new FormData()
  form.append('file', file)
  const res = await fetch(AGENT_PREFIX + '/resume/upload', {
    method: 'POST',
    body: form,
  })
  if (!res.ok) {
    let msg = `简历上传失败：${res.status} ${res.statusText}`
    try {
      const err = await res.json()
      if (err && err.detail) msg = String(err.detail)
    } catch {
      /* ignore */
    }
    throw new Error(msg)
  }
  const data = (await res.json()) as { resumeId: string; filename?: string; preview?: string }
  return data
}

export const startInterview = async (
  resumeId: string
): Promise<{ interviewId: string; firstQuestion: string }> => {
  return await request<{ interviewId: string; firstQuestion: string }>(
    AGENT_PREFIX + '/interview/start',
    { method: 'POST', body: JSON.stringify({ resumeId }) }
  )
}

export const sendAnswer = async (
  interviewId: string,
  answer: string
): Promise<{ nextQuestion: string; isEnd: boolean }> => {
  return await request<{ nextQuestion: string; isEnd: boolean }>(
    AGENT_PREFIX + '/interview/answer',
    { method: 'POST', body: JSON.stringify({ interviewId, answer }) }
  )
}

export const endInterview = async (
  interviewId: string
): Promise<{ score: number; feedback: string }> => {
  return await request<{ score: number; feedback: string }>(
    AGENT_PREFIX + '/interview/end',
    { method: 'POST', body: JSON.stringify({ interviewId }) }
  )
}

// ---------------- Records API ----------------

export const getRecords = async (): Promise<InterviewRecord[]> => {
  // 先尝试后端，失败则回退空数组
  try {
    const res = await request<{ records: InterviewRecord[] }>(AGENT_PREFIX + '/interview/records')
    return res.records
  } catch (err) {
    console.warn('获取记录失败，返回空数组：', err)
    return []
  }
}

export const getRecordDetail = async (id: string): Promise<InterviewRecordDetail> => {
  return await request<InterviewRecordDetail>(AGENT_PREFIX + `/interview/records/${encodeURIComponent(id)}`)
}
