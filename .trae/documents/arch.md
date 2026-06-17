## 1. Architecture Design
```mermaid
graph TD
    Frontend[Vue3 前端] --> API[后端 API 预留位置]
    Frontend --> Storage[本地存储]
```

## 2. Technology Description
- 前端: Vue@3 + TypeScript + tailwindcss@3 + vite + vue-router
- 初始化工具: vite-init
- 后端: 预留 API 位置（用户后续实现
- 数据库: 待确定

## 3. Route Definitions
| Route | Purpose |
|-------|---------|
| /login | 登录页面 |
| / | 首页 |
| /interview | 模拟面试页面 |
| /records | 面试记录页面 |

## 4. API Definitions
### 4.1 Auth API
```typescript
// POST /api/auth/login
Request: { email: string; password: string }
Response: { token: string; user: User }
```

### 4.2 Resume API
```typescript
// POST /api/resume/upload
Request: FormData { file: File
Response: { resumeId: string; parsedData: any }
```

### 4.3 Interview API
```typescript
// POST /api/interview/start
Request: { resumeId: string }
Response: { interviewId: string; firstQuestion: string }

// POST /api/interview/answer
Request: { interviewId: string; answer: string }
Response: { nextQuestion: string; isEnd: boolean }

// POST /api/interview/end
Request: { interviewId: string }
Response: { score: number; feedback: string }
```

### 4.4 Records API
```typescript
// GET /api/records
Response: InterviewRecord[]

// GET /api/records/:id
Response: InterviewRecordDetail
```

### 4.5 Type Definitions
```typescript
interface User {
  id: string
  email: string
  name: string
}

interface InterviewRecord {
  id: string
  date: string
  score: number
  title: string
}

interface InterviewRecordDetail {
  id: string
  date: string
  score: number
  conversation: Message[]
  feedback: string
}

interface Message {
  role: 'ai' | 'user'
  content: string
  timestamp: string
}
```

## 5. Project Structure
```
qianduan/
├── src/
│   ├── components/
│   │   ├── Navbar.vue
│   │   ├── InterviewChat.vue
│   │   └── ResumeUpload.vue
│   ├── pages/
│   │   ├── Login.vue
│   │   ├── Home.vue
│   │   ├── Interview.vue
│   │   └── Records.vue
│   ├── router/
│   │   └── index.ts
│   ├── api/
│   │   └── index.ts
│   ├── types/
│   │   └── index.ts
│   ├── App.vue
│   └── main.ts
├── package.json
├── vite.config.ts
└── tailwind.config.js
```

