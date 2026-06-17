export interface User {
  id: string
  email: string
  name: string
}

export interface InterviewRecord {
  id: string
  date: string
  score: number
  title: string
}

export interface InterviewRecordDetail {
  id: string
  date: string
  score: number
  conversation: Message[]
  feedback: string
}

export interface Message {
  role: 'ai' | 'user'
  content: string
  timestamp: string
}
