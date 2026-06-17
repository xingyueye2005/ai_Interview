<template>
  <div class="min-h-screen bg-gradient-to-br from-primary to-secondary flex items-center justify-center p-4">
    <div class="bg-white rounded-2xl shadow-2xl p-8 w-full max-w-md">
      <div class="text-center mb-8">
        <div class="text-6xl mb-4">🎯</div>
        <h1 class="text-3xl font-bold text-gray-800">AI 模拟面试</h1>
        <p class="text-gray-500 mt-2">提升你的面试能力，拿下理想 offer</p>
      </div>
      
      <!-- 切换标签 -->
      <div class="flex mb-6 border-b border-gray-200">
        <button
          @click="isLogin = true"
          :class="[
            'flex-1 py-3 font-medium transition-colors',
            isLogin 
              ? 'text-primary border-b-2 border-primary' 
              : 'text-gray-500 hover:text-gray-700'
          ]"
        >
          登录
        </button>
        <button
          @click="isLogin = false"
          :class="[
            'flex-1 py-3 font-medium transition-colors',
            !isLogin 
              ? 'text-primary border-b-2 border-primary' 
              : 'text-gray-500 hover:text-gray-700'
          ]"
        >
          注册
        </button>
      </div>
      
      <!-- 登录表单 -->
      <form v-if="isLogin" @submit.prevent="handleLogin" class="space-y-6">
        <div>
          <label class="block text-gray-700 font-medium mb-2">邮箱</label>
          <input
            v-model="email"
            type="email"
            required
            placeholder="请输入你的邮箱"
            class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-secondary focus:border-transparent transition-all"
          />
        </div>
        
        <div>
          <label class="block text-gray-700 font-medium mb-2">密码</label>
          <input
            v-model="password"
            type="password"
            required
            placeholder="请输入你的密码"
            class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-secondary focus:border-transparent transition-all"
          />
        </div>
        
        <div class="flex items-center justify-between">
          <label class="flex items-center">
            <input type="checkbox" v-model="rememberMe" class="mr-2" />
            <span class="text-gray-600 text-sm">记住我</span>
          </label>
          <a href="#" class="text-secondary text-sm hover:underline">忘记密码？</a>
        </div>
        
        <button
          type="submit"
          :disabled="loading"
          class="w-full bg-gradient-to-r from-primary to-secondary text-white py-3 rounded-lg font-semibold hover:opacity-90 transition-opacity disabled:opacity-50"
        >
          {{ loading ? '登录中...' : '登录' }}
        </button>
      </form>
      
      <!-- 注册表单 -->
      <form v-else @submit.prevent="handleRegister" class="space-y-6">
        <div>
          <label class="block text-gray-700 font-medium mb-2">姓名</label>
          <input
            v-model="name"
            type="text"
            required
            placeholder="请输入你的姓名"
            class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-secondary focus:border-transparent transition-all"
          />
        </div>
        
        <div>
          <label class="block text-gray-700 font-medium mb-2">邮箱</label>
          <div class="flex space-x-3">
            <input
              v-model="registerEmail"
              type="email"
              required
              placeholder="请输入你的邮箱"
              class="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-secondary focus:border-transparent transition-all"
            />
          </div>
        </div>
        
        <div>
          <label class="block text-gray-700 font-medium mb-2">验证码</label>
          <div class="flex space-x-3">
            <input
              v-model="verifyCode"
              type="text"
              required
              placeholder="请输入验证码"
              maxlength="6"
              class="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-secondary focus:border-transparent transition-all"
            />
            <button
              type="button"
              @click="sendVerifyCode"
              :disabled="countdown > 0 || !registerEmail || sendingCode"
              class="px-4 py-3 bg-gradient-to-r from-primary to-secondary text-white rounded-lg font-medium hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed whitespace-nowrap"
            >
              {{ countdown > 0 ? `${countdown}s后重试` : (sendingCode ? '发送中...' : '获取验证码') }}
            </button>
          </div>
        </div>
        
        <div>
          <label class="block text-gray-700 font-medium mb-2">密码</label>
          <input
            v-model="registerPassword"
            type="password"
            required
            placeholder="请设置你的密码"
            class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-secondary focus:border-transparent transition-all"
          />
        </div>
        
        <div>
          <label class="block text-gray-700 font-medium mb-2">确认密码</label>
          <input
            v-model="confirmPassword"
            type="password"
            required
            placeholder="请再次输入密码"
            class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-secondary focus:border-transparent transition-all"
          />
        </div>
        
        <button
          type="submit"
          :disabled="loading"
          class="w-full bg-gradient-to-r from-primary to-secondary text-white py-3 rounded-lg font-semibold hover:opacity-90 transition-opacity disabled:opacity-50"
        >
          {{ loading ? '注册中...' : '注册' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { login, register, sendVerifyCode as sendVerifyCodeApi } from '@/api'

const router = useRouter()

const isLogin = ref(true)
const email = ref('')
const password = ref('')
const rememberMe = ref(false)
const name = ref('')
const registerEmail = ref('')
const registerPassword = ref('')
const confirmPassword = ref('')
const verifyCode = ref('')
const loading = ref(false)
const sendingCode = ref(false)
const countdown = ref(0)
let countdownTimer: number | null = null

const handleLogin = async () => {
  loading.value = true
  try {
    const result = await login(email.value, password.value)
    localStorage.setItem('token', result.token)
    localStorage.setItem('user', JSON.stringify(result.user))
    router.push('/')
  } catch (error) {
    console.error('登录失败:', error)
    alert('登录失败，请检查邮箱和密码')
  } finally {
    loading.value = false
  }
}

const handleRegister = async () => {
  if (registerPassword.value !== confirmPassword.value) {
    alert('两次输入的密码不一致')
    return
  }
  
  if (!verifyCode.value) {
    alert('请输入验证码')
    return
  }
  
  loading.value = true
  try {
    const result = await register(name.value, registerEmail.value, registerPassword.value, verifyCode.value)
    localStorage.setItem('token', result.token)
    localStorage.setItem('user', JSON.stringify(result.user))
    alert('注册成功！')
    router.push('/')
  } catch (error) {
    console.error('注册失败:', error)
    alert('注册失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

const sendVerifyCode = async () => {
  if (!registerEmail.value) {
    alert('请先输入邮箱')
    return
  }
  
  // 简单的邮箱格式验证
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!emailRegex.test(registerEmail.value)) {
    alert('请输入有效的邮箱地址')
    return
  }
  
  sendingCode.value = true
  try {
    await sendVerifyCodeApi(registerEmail.value)
    alert('验证码已发送，请查收邮件')
    startCountdown()
  } catch (error) {
    console.error('发送验证码失败:', error)
    alert('发送验证码失败，请稍后重试')
  } finally {
    sendingCode.value = false
  }
}

const startCountdown = () => {
  countdown.value = 60
  countdownTimer = window.setInterval(() => {
    countdown.value--
    if (countdown.value <= 0) {
      if (countdownTimer) {
        clearInterval(countdownTimer)
        countdownTimer = null
      }
    }
  }, 1000)
}

onUnmounted(() => {
  if (countdownTimer) {
    clearInterval(countdownTimer)
    countdownTimer = null
  }
})
</script>
