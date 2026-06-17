<template>
  <div class="bg-white rounded-xl shadow-lg flex flex-col h-full">
    <div class="border-b border-gray-200 p-4">
      <h3 class="text-xl font-semibold text-gray-800">面试进行中</h3>
      <p class="text-gray-500 text-sm">请认真回答每一个问题</p>
    </div>
    
    <div class="flex-1 overflow-y-auto p-6 space-y-4" ref="messagesContainer">
      <div 
        v-for="(message, index) in messages" 
        :key="index"
        :class="['flex', message.role === 'ai' ? 'justify-start' : 'justify-end']"
      >
        <div 
          :class="[
            'max-w-[70%] p-4 rounded-lg',
            message.role === 'ai' 
              ? 'bg-gray-100 text-gray-800 rounded-tl-none' 
              : 'bg-gradient-to-r from-primary to-secondary text-white rounded-tr-none'
          ]"
        >
          <p>{{ message.content }}</p>
          <p 
            :class="['text-xs mt-2', message.role === 'ai' ? 'text-gray-500' : 'text-white/70']"
          >
            {{ message.timestamp }}
          </p>
        </div>
      </div>
      
      <div v-if="waiting" class="flex justify-start">
        <div class="bg-gray-100 text-gray-800 p-4 rounded-lg rounded-tl-none">
          <span class="animate-pulse">AI 面试官正在思考...</span>
        </div>
      </div>
    </div>
    
    <div v-if="!interviewEnded" class="border-t border-gray-200 p-4">
      <div class="flex gap-3">
        <textarea
          v-model="inputMessage"
          placeholder="请输入你的回答..."
          class="flex-1 min-w-0 border border-gray-300 bg-white text-gray-800 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
          rows="2"
          @keydown.ctrl.enter.prevent="sendMessage"
        ></textarea>
        <button
          @click="sendMessage"
          :disabled="waiting || !inputMessage.trim()"
          class="bg-gradient-to-r from-primary to-secondary text-white px-6 py-3 rounded-lg font-medium hover:opacity-90 transition-opacity disabled:opacity-50"
        >
          发送
        </button>
      </div>
      <p class="text-gray-400 text-xs mt-2">按 Ctrl+Enter 快速发送</p>
    </div>
    
    <div v-else class="border-t border-gray-200 p-4">
      <div class="bg-green-50 border border-green-200 rounded-lg p-6 text-center">
        <div class="text-4xl mb-4">🎉</div>
        <h4 class="text-xl font-semibold text-green-800 mb-2">面试已完成！</h4>
        <p class="text-green-600 mb-4">你的得分：<span class="text-3xl font-bold">{{ finalScore }}</span>/100</p>
        <p class="text-gray-600 mb-6">{{ finalFeedback }}</p>
        <button
          @click="viewRecords"
          class="bg-gradient-to-r from-primary to-secondary text-white px-8 py-3 rounded-lg font-medium hover:opacity-90 transition-opacity"
        >
          查看面试记录
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import type { Message } from '@/types'

const props = defineProps<{
  initialQuestion: string
}>()

const emit = defineEmits<{
  sendAnswer: [answer: string]
  endInterview: []
}>()

const router = useRouter()

const messages = ref<Message[]>([])
const inputMessage = ref('')
const waiting = ref(false)
const interviewEnded = ref(false)
const finalScore = ref(0)
const finalFeedback = ref('')
const messagesContainer = ref<HTMLDivElement | null>(null)

// 注意：getCurrentTime 必须放在 watch 之前，因为下方 watch 使用了 immediate: true
const getCurrentTime = () => {
  const now = new Date()
  return `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}`
}

watch(() => props.initialQuestion, (newQuestion) => {
  if (newQuestion) {
    messages.value = [{
      role: 'ai',
      content: newQuestion,
      timestamp: getCurrentTime()
    }]
  }
}, { immediate: true })

const scrollToBottom = () => {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

watch(messages, () => {
  scrollToBottom()
}, { deep: true })

const sendMessage = async () => {
  if (!inputMessage.value.trim() || waiting.value || interviewEnded.value) return
  
  const userAnswer = inputMessage.value.trim()
  
  messages.value.push({
    role: 'user',
    content: userAnswer,
    timestamp: getCurrentTime()
  })
  
  inputMessage.value = ''
  waiting.value = true
  
  emit('sendAnswer', userAnswer)
}

const receiveNextQuestion = (question: string, isEnd: boolean) => {
  waiting.value = false
  
  if (isEnd) {
    endTheInterview()
  } else {
    messages.value.push({
      role: 'ai',
      content: question,
      timestamp: getCurrentTime()
    })
  }
}

const endTheInterview = async () => {
  waiting.value = true
  emit('endInterview')
}

const showResult = (score: number, feedback: string) => {
  waiting.value = false
  interviewEnded.value = true
  finalScore.value = score
  finalFeedback.value = feedback
}

const viewRecords = () => {
  router.push('/records')
}

defineExpose({
  receiveNextQuestion,
  showResult
})
</script>
