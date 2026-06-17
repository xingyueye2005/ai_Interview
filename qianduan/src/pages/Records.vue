<template>
  <div class="min-h-screen bg-gray-50">
    <Navbar />
    
    <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <h1 class="text-3xl font-bold text-gray-800 mb-8">面试记录</h1>
      
      <div v-if="loading" class="text-center py-12">
        <div class="animate-pulse text-gray-500">加载中...</div>
      </div>
      
      <div v-else-if="selectedRecord" class="space-y-6">
        <button
          @click="selectedRecord = null"
          class="flex items-center text-secondary hover:underline"
        >
          ← 返回列表
        </button>
        
        <div class="bg-white rounded-xl shadow-lg p-8">
          <div class="flex justify-between items-start mb-6">
            <div>
              <h2 class="text-2xl font-bold text-gray-800">{{ selectedRecord.title }}</h2>
              <p class="text-gray-500 mt-1">{{ selectedRecord.date }}</p>
            </div>
            <div 
              :class="[
                'px-6 py-3 rounded-lg text-white font-bold text-2xl',
                getScoreColor(selectedRecord.score)
              ]"
            >
              {{ selectedRecord.score }}/100
            </div>
          </div>
          
          <div class="bg-gray-50 rounded-lg p-6 mb-6">
            <h3 class="font-semibold text-gray-800 mb-3">面试官评价</h3>
            <p class="text-gray-600">{{ selectedRecord.feedback }}</p>
          </div>
          
          <div>
            <h3 class="font-semibold text-gray-800 mb-4">面试对话</h3>
            <div class="space-y-4">
              <div 
                v-for="(message, index) in selectedRecord.conversation" 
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
            </div>
          </div>
        </div>
      </div>
      
      <div v-else-if="records.length > 0" class="space-y-4">
        <div 
          v-for="record in records" 
          :key="record.id"
          @click="viewRecord(record)"
          class="bg-white rounded-xl shadow-lg p-6 cursor-pointer hover:shadow-xl transition-shadow"
        >
          <div class="flex justify-between items-center">
            <div>
              <h3 class="text-xl font-semibold text-gray-800">{{ record.title }}</h3>
              <p class="text-gray-500 mt-1">{{ record.date }}</p>
            </div>
            <div 
              :class="[
                'px-4 py-2 rounded-lg text-white font-bold',
                getScoreColor(record.score)
              ]"
            >
              {{ record.score }}
            </div>
          </div>
        </div>
      </div>
      
      <div v-else class="text-center py-16">
        <div class="text-6xl mb-4">📝</div>
        <h3 class="text-xl font-semibold text-gray-800 mb-2">还没有面试记录</h3>
        <p class="text-gray-500 mb-6">开始你的第一次模拟面试吧！</p>
        <router-link
          to="/interview"
          class="inline-block bg-gradient-to-r from-primary to-secondary text-white px-8 py-3 rounded-lg font-semibold hover:opacity-90 transition-opacity"
        >
          开始面试
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import Navbar from '@/components/Navbar.vue'
import { getRecords, getRecordDetail } from '@/api'
import type { InterviewRecord, InterviewRecordDetail } from '@/types'

const records = ref<InterviewRecord[]>([])
const selectedRecord = ref<InterviewRecordDetail | null>(null)
const loading = ref(false)

const loadRecords = async () => {
  loading.value = true
  try {
    records.value = await getRecords()
  } catch (error) {
    console.error('加载记录失败:', error)
  } finally {
    loading.value = false
  }
}

const viewRecord = async (record: InterviewRecord) => {
  try {
    const detail = await getRecordDetail(record.id)
    selectedRecord.value = detail
  } catch (error) {
    console.error('加载详情失败:', error)
  }
}

const getScoreColor = (score: number) => {
  if (score >= 80) return 'bg-green-500'
  if (score >= 60) return 'bg-yellow-500'
  return 'bg-red-500'
}

onMounted(() => {
  loadRecords()
})
</script>
