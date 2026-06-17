<template>
  <nav class="bg-gradient-to-r from-primary to-secondary shadow-lg">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex justify-between h-16">
        <div class="flex items-center">
          <h1 class="text-white text-xl font-bold">AI 模拟面试</h1>
        </div>
        <div class="flex items-center space-x-4">
          <router-link 
            to="/" 
            class="text-white hover:text-gray-200 px-3 py-2 rounded-md text-sm font-medium transition-colors"
          >
            首页
          </router-link>
          <router-link 
            to="/interview" 
            class="text-white hover:text-gray-200 px-3 py-2 rounded-md text-sm font-medium transition-colors"
          >
            模拟面试
          </router-link>
          <router-link 
            to="/records" 
            class="text-white hover:text-gray-200 px-3 py-2 rounded-md text-sm font-medium transition-colors"
          >
            面试记录
          </router-link>
          
          <div class="flex items-center space-x-2 text-white">
            <span class="text-sm">欢迎，{{ currentUser?.name || '用户' }}</span>
            <button 
              @click="handleLogout"
              class="bg-white/20 hover:bg-white/30 text-white px-4 py-2 rounded-lg transition-colors"
            >
              退出
            </button>
          </div>
        </div>
      </div>
    </div>
  </nav>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { logout, getCurrentUser } from '@/api'
import type { User } from '@/types'

const router = useRouter()
const currentUser = ref<User | null>(null)

onMounted(() => {
  currentUser.value = getCurrentUser()
})

const handleLogout = () => {
  logout()
  router.push('/login')
}
</script>
