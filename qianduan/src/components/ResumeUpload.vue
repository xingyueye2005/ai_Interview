<template>
  <div class="bg-white rounded-xl shadow-lg p-8">
    <h3 class="text-xl font-semibold text-gray-800 mb-6">上传简历</h3>
    
    <div 
      class="border-2 border-dashed border-gray-300 rounded-lg p-12 text-center hover:border-secondary transition-colors cursor-pointer"
      @dragover.prevent
      @drop.prevent="handleDrop"
      @click="triggerFileInput"
    >
      <input 
        ref="fileInput"
        type="file" 
        accept=".pdf,.doc,.docx"
        @change="handleFileSelect"
        class="hidden"
      />
      
      <div v-if="!selectedFile">
        <div class="text-5xl mb-4">📄</div>
        <p class="text-gray-600 mb-2">拖拽文件到这里或点击上传</p>
        <p class="text-gray-400 text-sm">支持 PDF、DOC、DOCX 格式</p>
      </div>
      
      <div v-else class="text-left">
        <div class="flex items-center justify-between bg-gray-50 p-4 rounded-lg">
          <div class="flex items-center">
            <span class="text-3xl mr-3">📄</span>
            <div>
              <p class="font-medium text-gray-800">{{ selectedFile.name }}</p>
              <p class="text-gray-500 text-sm">{{ formatFileSize(selectedFile.size) }}</p>
            </div>
          </div>
          <button 
            @click.stop="removeFile"
            class="text-red-500 hover:text-red-700"
          >
            ✕
          </button>
        </div>
      </div>
    </div>
    
    <button
      v-if="selectedFile"
      @click="handleUpload"
      :disabled="uploading"
      class="w-full mt-6 bg-gradient-to-r from-primary to-secondary text-white py-3 px-6 rounded-lg font-medium hover:opacity-90 transition-opacity disabled:opacity-50"
    >
      {{ uploading ? '上传中...' : '开始面试' }}
    </button>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const emit = defineEmits<{
  upload: [file: File]
}>()

const fileInput = ref<HTMLInputElement | null>(null)
const selectedFile = ref<File | null>(null)
const uploading = ref(false)

const triggerFileInput = () => {
  fileInput.value?.click()
}

const handleFileSelect = (e: Event) => {
  const target = e.target as HTMLInputElement
  if (target.files && target.files[0]) {
    selectedFile.value = target.files[0]
  }
}

const handleDrop = (e: DragEvent) => {
  if (e.dataTransfer?.files && e.dataTransfer.files[0]) {
    selectedFile.value = e.dataTransfer.files[0]
  }
}

const removeFile = () => {
  selectedFile.value = null
  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

const handleUpload = async () => {
  if (selectedFile.value) {
    uploading.value = true
    emit('upload', selectedFile.value)
  }
}

const formatFileSize = (bytes: number) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(2) + ' MB'
}
</script>
