<template>
  <div class="bg-gray-50 min-h-screen">
    <div class="flex h-screen">
      <!-- 左侧导航栏 -->
      <div class="w-20 bg-white border-r border-gray-200 flex flex-col">
        <div class="flex flex-col items-center gap-4 py-6 flex-1">
          <div class="w-[4.8rem] h-[4.8rem] mb-2">
            <img src="https://static.readdy.ai/image/f101521a532d07b220895d5bc2100863/4c05adbf2b194de3e81c18dd729979ce.png" alt="logo" class="w-full h-full object-contain" />
          </div>
          <router-link to="/major" class="w-12 h-12 bg-white rounded-xl flex items-center justify-center hover:bg-gray-50">
            <i class="ri-message-3-line text-gray-600 text-xl"></i>
          </router-link>
          <router-link to="/3dmodel" class="w-12 h-12 bg-white rounded-xl flex items-center justify-center hover:bg-gray-50">
            <i class="ri-body-scan-line text-gray-600 text-xl"></i>
          </router-link>
          <div class="w-12 h-12 bg-primary rounded-xl flex items-center justify-center">
            <i class="ri-book-2-line text-white text-xl"></i>
          </div>
          <router-link to="/health" class="w-12 h-12 bg-white rounded-xl flex items-center justify-center hover:bg-gray-50">
            <i class="ri-restaurant-2-line text-gray-600 text-xl"></i>
          </router-link>
        </div>
      </div>

      <!-- 右侧 主内容：标题 + 搜索对话 -->
      <div class="flex-1 flex flex-col bg-gray-50">
        <!-- 顶部白色标题栏，与现有设计一致 -->
        <div class="bg-white border-b border-gray-200 px-6 py-4">
          <h1 class="text-2xl font-extrabold text-gray-900">灵枢药典・智通百药</h1>
        </div>

        <div class="flex-1 overflow-y-auto p-4">
          <div class="max-w-4xl mx-auto space-y-6">
            <!-- 欢迎提示卡片 -->
            <div class="flex gap-4">
              <div class="w-8 h-8 rounded-lg bg-primary flex items-center justify-center flex-shrink-0">
                <i class="ri-robot-line text-white"></i>
              </div>
              <div class="flex-1 bg-white rounded-2xl p-6 shadow-sm">
                <p class="text-gray-900 mb-4">您好，我是您的智能药典助手。我可以为您：</p>
                <div class="grid grid-cols-2 gap-4">
                  <div class="p-4 rounded-xl border border-gray-100 hover:border-primary cursor-pointer">
                    <div class="w-10 h-10 rounded-lg bg-blue-100 flex items-center justify-center mb-3">
                      <i class="ri-medicine-bottle-line text-primary"></i>
                    </div>
                    <h3 class="text-sm font-medium text-gray-900 mb-1">药品信息查询</h3>
                    <p class="text-xs text-gray-600">查询药品的功效、用法用量、禁忌等</p>
                  </div>
                  <div class="p-4 rounded-xl border border-gray-100 hover:border-primary cursor-pointer">
                    <div class="w-10 h-10 rounded-lg bg-green-100 flex items-center justify-center mb-3">
                      <i class="ri-heart-pulse-line text-green-600"></i>
                    </div>
                    <h3 class="text-sm font-medium text-gray-900 mb-1">症状用药指导</h3>
                    <p class="text-xs text-gray-600">根据症状推荐合适的用药方案</p>
                  </div>
                </div>
              </div>
            </div>

            <!-- 对话列表区域（演示） -->
            <div class="flex gap-4 justify-end pl-32">
              <div class="flex-1 bg-primary/5 rounded-2xl p-6">
                <p class="text-gray-900">请问复方丹参片的主要功效是什么？</p>
              </div>
              <div class="w-8 h-8 rounded-lg bg-gray-100 flex items-center justify-center flex-shrink-0">
                <i class="ri-user-line text-gray-600"></i>
              </div>
            </div>
          </div>
        </div>

        <!-- 底部输入栏：文本 + 语音 + 发送 -->
        <div class="p-4 bg-white border-t border-gray-200">
          <div class="flex gap-2 max-w-4xl mx-auto">
            <input v-model="query" type="text" placeholder="请输入您的问题..." class="flex-1 h-12 px-4 rounded-xl bg-gray-50 border-none text-sm" />
            <button @click="startVoiceRecognition" class="w-12 h-12 bg-gray-50 rounded-xl flex items-center justify-center hover:bg-gray-100">
              <i class="ri-mic-line text-gray-600"></i>
            </button>
            <button @click="send" class="w-12 h-12 bg-primary rounded-xl flex items-center justify-center text-white">
              <i class="ri-send-plane-line"></i>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'

export default {
  name: 'Medical',
  setup() {
    const query = ref('')

    const startVoiceRecognition = () => {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
      if (!SpeechRecognition) {
        alert('当前浏览器不支持语音识别，请使用Chrome浏览器')
        return
      }
      
      try {
        const recognition = new SpeechRecognition()
        recognition.lang = 'zh-CN'
        recognition.interimResults = false
        recognition.continuous = false
        recognition.maxAlternatives = 1
        
        recognition.onstart = () => {
          console.log('开始语音识别...')
        }
        
        recognition.onresult = (event) => {
          if (event.results.length > 0) {
            const text = event.results[0][0].transcript
            query.value = text
            console.log('语音识别完成:', text)
          }
        }
        
        recognition.onerror = (event) => {
          console.error('语音识别错误:', event.error)
          if (event.error === 'not-allowed') {
            alert('请允许麦克风权限')
          } else {
            alert('语音识别失败，请重试')
          }
        }
        
        recognition.start()
      } catch (error) {
        console.error('启动语音识别失败:', error)
        alert('启动语音识别失败')
      }
    }

    const send = () => {
      if (!query.value.trim()) return
      // 这里后续可接入后端 /ask 药典问答
      query.value = ''
    }

    return { query, startVoiceRecognition, send }
  }
}
</script>

<style scoped>
@import url('https://cdnjs.cloudflare.com/ajax/libs/remixicon/4.6.0/remixicon.min.css');
</style>


