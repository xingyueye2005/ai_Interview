<template>
  <div class="min-h-screen bg-gray-50">
    <Navbar />
    
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <!-- Hero Section -->
      <div class="text-center mb-16">
        <h1 class="text-5xl font-bold text-gray-800 mb-6">
          提升你的面试能力
        </h1>
        <p class="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
          使用 AI 技术模拟真实面试场景，上传你的简历，让 AI 面试官为你提供专业的面试体验和反馈
        </p>
        <router-link
          to="/interview"
          class="inline-block bg-gradient-to-r from-primary to-secondary text-white px-10 py-4 rounded-lg font-semibold text-lg hover:opacity-90 transition-opacity shadow-lg"
        >
          开始模拟面试
        </router-link>
      </div>
      
      <!-- Features Section -->
      <div class="grid md:grid-cols-3 gap-8 mb-16">
        <div class="bg-white rounded-xl shadow-lg p-8 text-center hover:shadow-xl transition-shadow">
          <div class="text-5xl mb-6">🤖</div>
          <h3 class="text-xl font-semibold text-gray-800 mb-4">AI 智能面试</h3>
          <p class="text-gray-600">
            基于你的简历，AI 面试官会提出针对性的问题，模拟真实面试场景
          </p>
        </div>
        
        <div class="bg-white rounded-xl shadow-lg p-8 text-center hover:shadow-xl transition-shadow">
          <div class="text-5xl mb-6">📊</div>
          <h3 class="text-xl font-semibold text-gray-800 mb-4">详细评分</h3>
          <p class="text-gray-600">
            面试结束后获得专业评分和详细反馈，帮助你了解自己的优缺点
          </p>
        </div>
        
        <div class="bg-white rounded-xl shadow-lg p-8 text-center hover:shadow-xl transition-shadow">
          <div class="text-5xl mb-6">📝</div>
          <h3 class="text-xl font-semibold text-gray-800 mb-4">历史记录</h3>
          <p class="text-gray-600">
            保存所有面试记录，随时回顾查看，见证自己的进步
          </p>
        </div>
      </div>
      
      <!-- How It Works -->
      <div class="bg-white rounded-xl shadow-lg p-8 mb-16">
        <h2 class="text-3xl font-bold text-gray-800 text-center mb-10">使用流程</h2>
        <div class="grid md:grid-cols-4 gap-6">
          <div class="text-center">
            <div class="w-16 h-16 bg-gradient-to-r from-primary to-secondary rounded-full flex items-center justify-center text-white text-2xl font-bold mx-auto mb-4">1</div>
            <h4 class="font-semibold text-gray-800 mb-2">登录账号</h4>
            <p class="text-gray-600 text-sm">注册并登录你的账号</p>
          </div>
          <div class="text-center">
            <div class="w-16 h-16 bg-gradient-to-r from-primary to-secondary rounded-full flex items-center justify-center text-white text-2xl font-bold mx-auto mb-4">2</div>
            <h4 class="font-semibold text-gray-800 mb-2">上传简历</h4>
            <p class="text-gray-600 text-sm">上传你的个人简历</p>
          </div>
          <div class="text-center">
            <div class="w-16 h-16 bg-gradient-to-r from-primary to-secondary rounded-full flex items-center justify-center text-white text-2xl font-bold mx-auto mb-4">3</div>
            <h4 class="font-semibold text-gray-800 mb-2">开始面试</h4>
            <p class="text-gray-600 text-sm">与 AI 面试官进行对话</p>
          </div>
          <div class="text-center">
            <div class="w-16 h-16 bg-gradient-to-r from-primary to-secondary rounded-full flex items-center justify-center text-white text-2xl font-bold mx-auto mb-4">4</div>
            <h4 class="font-semibold text-gray-800 mb-2">查看反馈</h4>
            <p class="text-gray-600 text-sm">获得评分和建议</p>
          </div>
        </div>
      </div>
      
      <!-- Quick Actions -->
      <div class="text-center">
        <router-link
          to="/records"
          class="inline-block border-2 border-primary text-primary px-8 py-3 rounded-lg font-semibold hover:bg-primary hover:text-white transition-colors"
        >
          查看面试记录
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import Navbar from '@/components/Navbar.vue'
</script>
