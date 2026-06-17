<template>
  <div class="min-h-screen bg-gray-50">
    <Navbar />
    
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div v-if="!interviewStarted" class="max-w-xl mx-auto">
        <ResumeUpload @upload="handleResumeUpload" />
      </div>
      
      <div v-else class="h-[calc(100vh-160px)]">
        <InterviewChat
          ref="chatComponent"
          :initial-question="currentQuestion"
          @send-answer="handleSendAnswer"
          @end-interview="handleEndInterview"
        />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import Navbar from '@/components/Navbar.vue'
import ResumeUpload from '@/components/ResumeUpload.vue'
import InterviewChat from '@/components/InterviewChat.vue'
import { uploadResume, startInterview, sendAnswer, endInterview } from '@/api'

const interviewStarted = ref(false)
const resumeId = ref('')
const interviewId = ref('')
const currentQuestion = ref('')
const chatComponent = ref<InstanceType<typeof InterviewChat> | null>(null)

const handleResumeUpload = async (file: File) => {
  try {
    const result = await uploadResume(file)
    resumeId.value = result.resumeId
    
    const interviewResult = await startInterview(resumeId.value)
    interviewId.value = interviewResult.interviewId
    currentQuestion.value = interviewResult.firstQuestion
    
    interviewStarted.value = true
  } catch (error) {
    console.error('上传简历失败:', error)
  }
}

const handleSendAnswer = async (answer: string) => {
  try {
    const result = await sendAnswer(interviewId.value, answer)
    chatComponent.value?.receiveNextQuestion(result.nextQuestion, result.isEnd)
  } catch (error) {
    console.error('发送回答失败:', error)
  }
}

const handleEndInterview = async () => {
  try {
    const result = await endInterview(interviewId.value)
    chatComponent.value?.showResult(result.score, result.feedback)
  } catch (error) {
    console.error('结束面试失败:', error)
  }
}
</script>
