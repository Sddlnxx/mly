<template>
  <div class="bg-gray-50 min-h-screen">
    <div class="flex h-screen">
      <!-- 最左侧功能栏 -->
      <div class="w-20 bg-white border-r border-gray-200 flex flex-col">
        <div class="flex flex-col items-center gap-4 py-6 flex-1">
          <!-- Logo -->
          <div class="w-[4.8rem] h-[4.8rem] mb-2">
            <img 
              src="https://static.readdy.ai/image/f101521a532d07b220895d5bc2100863/4c05adbf2b194de3e81c18dd729979ce.png" 
              alt="logo" 
              class="w-full h-full object-contain"
            >
          </div>

          <!-- 导航按钮组 -->
          <router-link 
            to="/major" 
            class="w-12 h-12 bg-white rounded-xl flex items-center justify-center cursor-pointer hover:bg-gray-50"
          >
            <i class="ri-message-3-line text-gray-600 text-xl"></i>
          </router-link>

          <div class="w-12 h-12 bg-primary rounded-xl flex items-center justify-center cursor-pointer border-l-2 border-primary bg-blue-50">
            <i class="ri-body-scan-line text-white text-xl"></i>
          </div>

          <router-link 
            to="/medical"
            class="w-12 h-12 bg-white rounded-xl flex items-center justify-center cursor-pointer hover:bg-gray-50"
          >
            <i class="ri-book-2-line text-gray-600 text-xl"></i>
          </router-link>

          <router-link 
            to="/health" 
            class="w-12 h-12 bg-white rounded-xl flex items-center justify-center cursor-pointer hover:bg-gray-50"
          >
            <i class="ri-restaurant-2-line text-gray-600 text-xl"></i>
          </router-link>
        </div>
        <!-- 结束：3D模型与问答两栏容器 -->
        </div>
      </div>

      <!-- 主内容区域 -->
      <div class="flex-1 flex flex-col">
        <!-- 顶部标题栏 - 与Major.vue一致 -->
        <div class="bg-white border-b border-gray-200 px-6 py-4 flex items-center">
          <!-- 系统标题 -->
          <div class="flex items-center gap-2">
            <h1 class="text-2xl font-extrabold text-gray-900">灵枢问答</h1>
          </div>
          
          <!-- 中间导航菜单（仅管理员显示） -->
          <div class="flex items-center gap-1 ml-8" v-if="authStore.isAdmin">
              <router-link 
                to="/documents" 
                class="flex items-center gap-2 px-3 py-2 text-sm rounded-lg transition-colors"
                :class="$route.path === '/documents' ? 'bg-primary text-white' : 'text-gray-600 hover:bg-gray-100'"
              >
                <i class="ri-folder-line"></i>
                <span>文档管理</span>
              </router-link>
              <router-link 
                to="/upload" 
                class="flex items-center gap-2 px-3 py-2 text-sm rounded-lg transition-colors"
                :class="$route.path === '/upload' ? 'bg-primary text-white' : 'text-gray-600 hover:bg-gray-100'"
              >
                <i class="ri-upload-line"></i>
                <span>上传文档</span>
              </router-link>
              <router-link 
                to="/stats" 
                class="flex items-center gap-2 px-3 py-2 text-sm rounded-lg transition-colors"
                :class="$route.path === '/stats' ? 'bg-primary text-white' : 'text-gray-600 hover:bg-gray-100'"
              >
                <i class="ri-bar-chart-line"></i>
                <span>系统状态</span>
              </router-link>
              <router-link 
                to="/admin" 
                class="flex items-center gap-2 px-3 py-2 text-sm rounded-lg transition-colors"
                :class="$route.path === '/admin' ? 'bg-primary text-white' : 'text-gray-600 hover:bg-gray-100'"
              >
                <i class="ri-settings-line"></i>
                <span>管理后台</span>
              </router-link>
          </div>
          
          <!-- 右侧用户信息 -->
          <div class="flex items-center gap-3 ml-auto">
            <div class="text-sm text-gray-600">
              <span v-if="authStore.isAdmin" class="px-2 py-1 bg-yellow-100 text-yellow-700 rounded-full text-xs mr-2">管理员</span>
              {{ authStore.user?.username }}
            </div>
            <div class="w-8 h-8 bg-primary rounded-full flex items-center justify-center relative group">
              <i class="ri-user-line text-white text-sm"></i>
              <!-- 用户下拉菜单 -->
              <div class="absolute top-full right-0 mt-2 w-48 bg-white rounded-lg shadow-lg border opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-200 z-50">
                <div class="p-3 border-b">
                  <div class="font-medium text-gray-900">{{ authStore.user?.username || '用户' }}</div>
                  <div class="text-sm text-gray-500">{{ authStore.user?.email || '' }}</div>
                  <div v-if="authStore.isAdmin" class="text-xs text-yellow-600 mt-1">
                    <i class="ri-star-line mr-1"></i>管理员权限
                  </div>
                </div>
                <div class="py-1">
                  <router-link 
                    v-if="authStore.isAdmin" 
                    to="/admin" 
                    class="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                  >
                    <i class="ri-settings-line"></i>
                    管理后台
                  </router-link>
                  <button 
                    @click="logout" 
                    class="w-full flex items-center gap-2 text-left px-4 py-2 text-sm text-red-600 hover:bg-red-50"
                  >
                    <i class="ri-logout-box-line"></i>
                    退出登录
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 3D模型内容区域 -->
        <div class="flex-1">
        <!-- 左侧3D人体模型区域 -->
        <div class="flex-1 bg-white border-r border-gray-200 flex flex-col">
          <!-- 顶部控制栏 -->
          <div class="border-b border-gray-200 p-4">
            <div class="flex items-center justify-between">
              <h2 class="text-lg font-semibold text-gray-900">身体检测</h2>
              <button 
                @click="resetModel"
                class="px-3 py-1.5 text-sm text-gray-600 bg-gray-100 rounded-lg hover:bg-gray-200 whitespace-nowrap"
              >
                <i class="ri-refresh-line mr-1"></i>重置视角
              </button>
            </div>
          </div>

          <!-- 3D模型显示区域 -->
          <div class="flex-1 flex items-center justify-center p-8">
            <div class="relative">
              <div class="human-figure" ref="humanModel">
                <!-- 身体部位点位 -->
                <div 
                  v-for="part in bodyParts" 
                  :key="part.name"
                  class="body-part" 
                  :class="{ active: selectedPart === part.name }"
                  :style="{ top: part.top, left: part.left }"
                  @click="selectBodyPart(part.name)"
                ></div>
              </div>
            </div>
          </div>

          <!-- 底部信息栏 -->
          <div class="border-t border-gray-200 p-4">
            <div class="text-center">
              <p class="text-sm text-gray-600 mb-2">点击身体部位进行检测咨询</p>
              <div class="flex items-center justify-center gap-4 text-xs text-gray-500">
                <span>当前选中：<span class="text-primary font-medium">{{ selectedPart || '无' }}</span></span>
                <span>|</span>
                <span>可旋转查看</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 右侧AI问答区域 -->
        <div class="flex-1 flex flex-col">
          <!-- 顶部标题栏 -->
          <div class="bg-white border-b border-gray-200 px-6 py-4">
            <div class="flex items-center justify-between">
              <div class="flex items-center gap-3">
                <h1 class="text-lg font-semibold text-gray-900">健康咨询</h1>
                <span v-if="selectedPart" class="text-sm text-gray-500">- {{ selectedPart }}检测</span>
              </div>
              <div class="flex items-center gap-3">
                <div class="w-8 h-8 bg-primary rounded-full flex items-center justify-center">
                  <i class="ri-user-line text-white text-sm"></i>
                </div>
              </div>
            </div>
          </div>

          <!-- 对话内容区域 -->
          <div class="flex-1 overflow-y-auto p-6" ref="chatContent">
            <div class="max-w-4xl ml-4 mr-auto space-y-6">
              <!-- AI 初始回复 -->
              <div class="flex items-start gap-4">
                <div class="w-10 h-10 bg-primary rounded-full flex items-center justify-center flex-shrink-0">
                  <i class="ri-robot-line text-white"></i>
                </div>
                <div class="flex-1">
                  <div class="bg-white rounded-2xl rounded-tl-md p-4 shadow-sm border border-gray-100">
                    <p class="text-gray-800 leading-relaxed">
                      您好！我是您的健康检测助手。请点击左侧人体模型的相应部位，我将为您提供该部位的健康检测指导和专业建议。您也可以直接描述您的症状或疑问。
                    </p>
                    <div class="flex items-center justify-between mt-3">
                      <span class="text-xs text-gray-500">{{ formatTime(new Date()) }}</span>
                      <button class="w-6 h-6 flex items-center justify-center text-gray-400 hover:text-primary">
                        <i class="ri-volume-up-line text-sm"></i>
                      </button>
                    </div>
                  </div>
                </div>
              </div>

              <!-- 聊天消息 -->
              <div 
                v-for="(message, index) in messages" 
                :key="index"
                class="flex items-start gap-4"
                :class="message.type === 'user' ? 'justify-end' : ''"
              >
                <!-- AI消息头像 -->
                <div 
                  v-if="message.type === 'ai'"
                  class="w-10 h-10 bg-primary rounded-full flex items-center justify-center flex-shrink-0"
                >
                  <i class="ri-robot-line text-white"></i>
                </div>

                <!-- 消息内容 -->
                <div class="flex-1 max-w-lg" :class="message.type === 'user' ? 'order-first' : ''">
                  <div 
                    class="rounded-2xl p-4 shadow-sm border"
                    :class="message.type === 'user' 
                      ? 'bg-primary text-white rounded-tr-md border-primary' 
                      : 'bg-white rounded-tl-md border-gray-100'"
                  >
                    <p class="leading-relaxed" v-html="formatMessage(message.text)"></p>
                    <div 
                      class="flex items-center justify-between mt-3"
                      :class="message.type === 'user' ? 'text-blue-100' : 'text-gray-500'"
                    >
                      <span class="text-xs">{{ formatTime(message.time) }}</span>
                      <button 
                        v-if="message.type === 'ai'"
                        class="w-6 h-6 flex items-center justify-center text-gray-400 hover:text-primary"
                      >
                        <i class="ri-volume-up-line text-sm"></i>
                      </button>
                    </div>
                  </div>
                </div>

                <!-- 用户消息头像 -->
                <div 
                  v-if="message.type === 'user'"
                  class="w-10 h-10 bg-gray-200 rounded-full flex items-center justify-center flex-shrink-0"
                >
                  <i class="ri-user-line text-gray-600"></i>
                </div>
              </div>

              <!-- 加载状态 -->
              <div v-if="sending" class="flex items-start gap-4">
                <div class="w-10 h-10 bg-primary rounded-full flex items-center justify-center flex-shrink-0">
                  <i class="ri-robot-line text-white"></i>
                </div>
                <div class="flex-1">
                  <div class="bg-white rounded-2xl rounded-tl-md p-4 shadow-sm border border-gray-100">
                    <div class="flex items-center gap-2">
                      <div class="w-2 h-2 bg-primary rounded-full animate-bounce"></div>
                      <div class="w-2 h-2 bg-primary rounded-full animate-bounce" style="animation-delay: 0.1s"></div>
                      <div class="w-2 h-2 bg-primary rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
                      <span class="text-gray-500 text-sm ml-2">AI正在分析中...</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 底部输入区域 -->
          <div class="bg-white border-t border-gray-200 p-4">
            <div class="max-w-4xl mx-auto relative">
              <div class="flex items-end gap-3">
                <button class="w-8 h-8 flex items-center justify-center text-gray-400 hover:text-primary">
                  <i class="ri-brain-line"></i>
                </button>
                
                <div class="flex-1 relative">
                  <textarea
                    v-model="inputMessage"
                    @keydown.ctrl.enter="sendMessage"
                    :placeholder="selectedPart ? `请输入关于${selectedPart}的问题...` : '请输入您的问题或点击左侧身体部位...'"
                    class="w-full px-4 py-3 pr-12 bg-gray-50 border border-gray-200 rounded-2xl focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent resize-none text-sm min-h-[44px] max-h-[96px] overflow-y-auto"
                    rows="1"
                    :disabled="sending"
                    @input="adjustTextarea"
                  ></textarea>
                  <div class="absolute right-3 flex items-center gap-2 h-full">
                    <button class="w-8 h-8 flex items-center justify-center text-gray-400 hover:text-primary">
                      <i class="ri-add-line"></i>
                    </button>
                  </div>
                </div>

                <button @click="startVoiceRecognition" class="w-8 h-8 flex items-center justify-center text-gray-400 hover:text-primary">
                  <i class="ri-mic-line"></i>
                </button>
                
                <button 
                  @click="sendMessage"
                  :disabled="!inputMessage.trim() || sending"
                  class="w-8 h-8 bg-primary text-white flex items-center justify-center hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed rounded-lg"
                >
                  <i class="ri-send-plane-line"></i>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, nextTick, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../stores/auth'
import { useRouter } from 'vue-router'

export default {
  name: 'ThreeDModel',
  setup() {
    const authStore = useAuthStore()
    const router = useRouter()
    
    // 身体部位数据
    const bodyParts = ref([
      { name: '头部', top: '30px', left: '90px' },
      { name: '胸部', top: '110px', left: '90px' },
      { name: '腹部', top: '150px', left: '90px' },
      { name: '左臂', top: '120px', left: '60px' },
      { name: '右臂', top: '120px', left: '120px' },
      { name: '左腿', top: '260px', left: '75px' },
      { name: '右腿', top: '260px', left: '105px' }
    ])

    // 身体部位对应的咨询内容
    const partResponses = {
      '头部': '您选择了头部检测。我可以为您提供关于头痛、眩晕、记忆力、睡眠质量等方面的健康咨询。请告诉我您的具体症状或疑问。',
      '胸部': '您选择了胸部检测。我可以为您提供关于心率、血压、呼吸、胸闷等心肺功能方面的健康咨询。请描述您的具体情况。',
      '腹部': '您选择了腹部检测。我可以为您提供关于消化系统、腹痛、肠胃健康等方面的专业建议。请告诉我您的症状。',
      '左臂': '您选择了左臂检测。我可以为您提供关于肌肉酸痛、关节活动、血液循环等方面的健康指导。',
      '右臂': '您选择了右臂检测。我可以为您提供关于肌肉酸痛、关节活动、血液循环等方面的健康指导。',
      '左腿': '您选择了左腿检测。我可以为您提供关于腿部肌肉、关节健康、血液循环等方面的专业建议。',
      '右腿': '您选择了右腿检测。我可以为您提供关于腿部肌肉、关节健康、血液循环等方面的专业建议。'
    }

    // 状态
    const selectedPart = ref('')
    const messages = ref([])
    const inputMessage = ref('')
    const sending = ref(false)
    const chatContent = ref(null)
    const humanModel = ref(null)

    // 生成会话ID
    const generateSessionId = () => {
      return 'body_check_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9)
    }

    const sessionId = ref(generateSessionId())

    // 选择身体部位
    const selectBodyPart = (partName) => {
      selectedPart.value = partName
      const response = partResponses[partName]
      addAIMessage(response)
    }

    // 重置模型
    const resetModel = () => {
      selectedPart.value = ''
      ElMessage.success('视角已重置')
    }

    // 添加AI消息
    const addAIMessage = (message) => {
      const aiMessage = {
        type: 'ai',
        text: message,
        time: new Date()
      }
      messages.value.push(aiMessage)
      scrollToBottom()
    }

    // 发送消息
    const sendMessage = async () => {
      if (!inputMessage.value.trim() || sending.value) return

      const message = inputMessage.value.trim()
      inputMessage.value = ''

      // 添加用户消息
      const userMessage = {
        type: 'user',
        text: message,
        time: new Date()
      }
      messages.value.push(userMessage)
      
      sending.value = true
      scrollToBottom()

      try {
        // 构建包含身体部位信息的问题
        const contextMessage = selectedPart.value 
          ? `关于${selectedPart.value}的问题：${message}` 
          : message

        const response = await fetch('http://localhost:8000/ask', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${authStore.token}`
          },
          body: JSON.stringify({
            question: contextMessage,
            session_id: sessionId.value,
            use_uploaded_docs: true
          })
        })

        if (!response.ok) {
          throw new Error('网络请求失败')
        }

        const result = await response.json()

        // 添加AI回复
        const aiMessage = {
          type: 'ai',
          text: result.answer,
          time: new Date(),
          source: result.source,
          message: result.message
        }
        messages.value.push(aiMessage)
        
      } catch (error) {
        console.error('发送消息失败:', error)
        ElMessage.error('发送消息失败，请重试')
        
        const errorMessage = {
          type: 'ai',
          text: '抱歉，服务暂时不可用，请稍后重试。如果您正在咨询具体身体部位的问题，建议您咨询专业医生。',
          time: new Date()
        }
        messages.value.push(errorMessage)
      } finally {
        sending.value = false
        scrollToBottom()
      }
    }

    // 工具函数
    const scrollToBottom = () => {
      nextTick(() => {
        if (chatContent.value) {
          chatContent.value.scrollTop = chatContent.value.scrollHeight
        }
      })
    }

    const adjustTextarea = (event) => {
      const textarea = event.target
      textarea.style.height = 'auto'
      textarea.style.height = Math.min(textarea.scrollHeight, 96) + 'px'
    }

    const formatMessage = (text) => {
      return text
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/\n/g, '<br>')
    }

    const formatTime = (time) => {
      return time.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
    }

    // 语音识别（Web Speech API）
    const startVoiceRecognition = () => {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
      if (!SpeechRecognition) {
        ElMessage.warning('当前浏览器不支持语音识别，请使用Chrome浏览器')
        return
      }
      
      try {
        const recognition = new SpeechRecognition()
        recognition.lang = 'zh-CN'
        recognition.interimResults = false
        recognition.continuous = false
        recognition.maxAlternatives = 1
        
        recognition.onstart = () => {
          ElMessage.info('开始语音识别，请说话...')
        }
        
        recognition.onresult = (event) => {
          if (event.results.length > 0) {
            const text = event.results[0][0].transcript
            inputMessage.value = text
            ElMessage.success('语音识别完成')
          }
        }
        
        recognition.onerror = (event) => {
          console.error('语音识别错误:', event.error)
          if (event.error === 'not-allowed') {
            ElMessage.error('请允许麦克风权限')
          } else if (event.error === 'no-speech') {
            ElMessage.warning('没有检测到语音，请重试')
          } else {
            ElMessage.error('语音识别失败，请重试')
          }
        }
        
        recognition.onend = () => {
          console.log('语音识别结束')
        }
        
        recognition.start()
      } catch (error) {
        console.error('启动语音识别失败:', error)
        ElMessage.error('启动语音识别失败')
      }
    }

    const logout = async () => {
      await authStore.logout()
      router.push('/login')
    }

    return {
      bodyParts,
      selectedPart,
      messages,
      inputMessage,
      sending,
      chatContent,
      humanModel,
      selectBodyPart,
      resetModel,
      sendMessage,
      adjustTextarea,
      formatMessage,
      formatTime,
      startVoiceRecognition,
      logout,
      authStore
    }
  }
}
</script>

<style scoped>
/* 人体模型样式 */
.human-model {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 50%;
  position: relative;
}

/* 身体部位点样式 */
.body-part {
  position: absolute;
  width: 20px;
  height: 20px;
  background: rgba(59, 130, 246, 0.8);
  border: 2px solid white;
  border-radius: 50%;
  cursor: pointer;
  transition: all 0.3s ease;
}

.body-part:hover {
  background: rgba(59, 130, 246, 1);
  transform: scale(1.2);
}

.body-part.active {
  background: #EF4444;
  transform: scale(1.3);
  box-shadow: 0 0 20px rgba(239, 68, 68, 0.5);
}

/* 人体图形样式 */
.human-figure {
  width: 200px;
  height: 350px;
  background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 350"><defs><linearGradient id="bodyGrad" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" style="stop-color:%23E3F2FD;stop-opacity:1" /><stop offset="100%" style="stop-color:%23BBDEFB;stop-opacity:1" /></linearGradient></defs><ellipse cx="100" cy="50" rx="30" ry="40" fill="url(%23bodyGrad)" stroke="%233B82F6" stroke-width="2"/><ellipse cx="100" cy="130" rx="35" ry="50" fill="url(%23bodyGrad)" stroke="%233B82F6" stroke-width="2"/><ellipse cx="100" cy="220" rx="32" ry="45" fill="url(%23bodyGrad)" stroke="%233B82F6" stroke-width="2"/><ellipse cx="65" cy="140" rx="15" ry="35" fill="url(%23bodyGrad)" stroke="%233B82F6" stroke-width="2"/><ellipse cx="135" cy="140" rx="15" ry="35" fill="url(%23bodyGrad)" stroke="%233B82F6" stroke-width="2"/><ellipse cx="80" cy="285" rx="12" ry="40" fill="url(%23bodyGrad)" stroke="%233B82F6" stroke-width="2"/><ellipse cx="120" cy="285" rx="12" ry="40" fill="url(%23bodyGrad)" stroke="%233B82F6" stroke-width="2"/></svg>') center/contain no-repeat;
  position: relative;
  margin: 0 auto;
  border: 2px solid #E5E7EB;
  border-radius: 16px;
  background-color: #F8FAFC;
}

/* 动画 */
@keyframes bounce {
  0%, 20%, 53%, 80%, 100% {
    transform: translate3d(0,0,0);
  }
  40%, 43% {
    transform: translate3d(0, -8px, 0);
  }
  70% {
    transform: translate3d(0, -4px, 0);
  }
  90% {
    transform: translate3d(0, -2px, 0);
  }
}

.animate-bounce {
  animation: bounce 1s infinite;
}

/* 滚动条样式 */
::-webkit-scrollbar {
  width: 6px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
}

::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}
</style>
