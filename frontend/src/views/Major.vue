<template>
  <div class="bg-gray-50 min-h-screen">
    <div class="flex h-screen overflow-hidden">
      <!-- 最左侧功能栏 -->
      <div class="w-20 bg-white border-r border-gray-200 flex flex-col z-10">
        <div class="flex flex-col items-center gap-4 py-6 flex-1">
          <!-- Logo -->
          <div class="w-[4.8rem] h-[4.8rem] mb-2">
            <img 
              src="https://static.readdy.ai/image/f101521a532d07b220895d5bc2100863/4c05adbf2b194de3e81c18dd729979ce.png"
              alt="logo" 
              class="w-full h-full object-contain"
            >
          </div>

          <!-- 导航按钮 -->
          <div class="w-12 h-12 bg-primary rounded-xl flex items-center justify-center cursor-pointer">
            <i class="ri-message-3-line text-white text-xl"></i>
          </div>
          <router-link 
            to="/3dmodel" 
            class="w-12 h-12 bg-white rounded-xl flex items-center justify-center cursor-pointer hover:bg-gray-50"
          >
            <i class="ri-body-scan-line text-gray-600 text-xl"></i>
          </router-link>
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
      </div>

      <!-- 右侧主体区域 -->
      <div class="flex-1 flex overflow-hidden relative">
        <!-- 主内容区域 -->
        <div 
          class="flex-1 flex flex-col overflow-hidden main-content transition-all duration-300 ease-in-out" 
          :style="{ marginRight: historyPanelWidth }"
        >
          <!-- 顶部标题栏 - 整合原本导航栏功能 -->
          <div class="bg-white border-b border-gray-200 px-6 py-4 flex items-center">
            <!-- 展开/收起箭头按钮 -->
            <button 
              @click="toggleHistory"
              class="w-8 h-8 flex items-center justify-center text-gray-400 hover:text-gray-600 transition-colors mr-2"
            >
              <i :class="historyIconClass" class="text-lg"></i>
            </button>
            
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

          <!-- 对话内容区域 -->
          <div class="flex-1 overflow-y-auto p-6" ref="chatContainer">
            <div class="chat-container space-y-6 max-w-4xl mx-auto">
              <!-- 欢迎消息 -->
              <div v-if="!currentSessionId" class="text-center py-12">
                <h2 class="text-2xl font-bold text-gray-800 mb-4">👋 欢迎使用灵枢AI医疗助手</h2>
                <p class="text-gray-600 mb-8">点击"新对话"开始，或上传医疗文档后提问</p>
                <button 
                  @click="newChat" 
                  class="bg-primary text-white px-6 py-3 rounded-lg hover:bg-blue-600 transition-colors"
                >
                  <i class="ri-add-line mr-2"></i>
                  开始新对话
                </button>
              </div>

              <!-- AI 初始回复 -->
              <div v-else-if="currentMessages.length === 0" class="flex items-start gap-4">
                <div class="w-10 h-10 bg-primary rounded-full flex items-center justify-center flex-shrink-0">
                  <i class="ri-robot-line text-white"></i>
                </div>
                <div class="flex-1 max-w-lg">
                  <div class="bg-white rounded-2xl rounded-tl-md p-4 shadow-sm border border-gray-100">
                    <p class="text-gray-800 leading-relaxed">
                      您好！我是灵枢 AI 医疗助手，可以为您提供健康咨询、症状分析、用药指导等专业服务。您可以上传相关医疗文档，或直接向我提问。
                    </p>
                    <div class="flex items-center justify-between mt-3">
                      <span class="text-xs text-gray-500">{{ formatTime(new Date()) }}</span>
                      <button class="w-6 h-6 flex items-center justify-center text-gray-400 hover:text-primary transition-colors">
                        <i class="ri-volume-up-line text-sm"></i>
                      </button>
                    </div>
                  </div>
                </div>
              </div>

              <!-- 聊天消息 -->
              <div 
                v-for="(message, index) in currentMessages" 
                :key="index"
                class="flex items-start gap-4"
                :class="message.type === 'user' ? 'user-message justify-end' : 'ai-message'"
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
                    <div class="leading-relaxed" v-html="formatMessage(message.text)"></div>
                    <!-- 消息来源标识 -->
                    <div 
                      v-if="message.source" 
                      class="mt-2 text-xs"
                      :class="message.type === 'user' ? 'text-blue-100' : 'text-gray-500'"
                    >
                      <span 
                        v-if="message.message" 
                        class="inline-block px-2 py-1 rounded text-xs"
                        :class="message.source === 'rag' ? 'bg-green-100 text-green-700' : 'bg-yellow-100 text-yellow-700'"
                      >
                        {{ message.message }}
                      </span>
                      <span v-else class="inline-block px-2 py-1 rounded text-xs bg-blue-100 text-blue-700">
                        {{ message.source === 'rag' ? '基于文档回答' : 'AI智能回答' }}
                      </span>
                    </div>
                    <div 
                      class="flex items-center justify-between mt-3"
                      :class="message.type === 'user' ? 'text-blue-100' : 'text-gray-500'"
                    >
                      <span class="text-xs">{{ formatTime(message.time) }}</span>
                      <button 
                        v-if="message.type === 'ai'"
                        class="w-6 h-6 flex items-center justify-center text-gray-400 hover:text-primary transition-colors"
                      >
                        <i class="ri-volume-up-line text-sm"></i>
                      </button>
                    </div>
                  </div>
                </div>

                <!-- 用户消息头像 -->
                <div 
                  v-if="message.type === 'user'"
                  class="w-10 h-10 bg-gray-300 rounded-full flex items-center justify-center flex-shrink-0"
                >
                  <i class="ri-user-line text-gray-600"></i>
                </div>
              </div>

              <!-- 加载状态 -->
              <div v-if="sending" class="flex items-start gap-4">
                <div class="w-10 h-10 bg-primary rounded-full flex items-center justify-center flex-shrink-0">
                  <i class="ri-robot-line text-white"></i>
                </div>
                <div class="flex-1 max-w-lg">
                  <div class="bg-white rounded-2xl rounded-tl-md p-4 shadow-sm border border-gray-100">
                    <div class="flex items-center gap-2">
                      <div class="w-2 h-2 bg-primary rounded-full animate-bounce"></div>
                      <div class="w-2 h-2 bg-primary rounded-full animate-bounce" style="animation-delay: 0.1s"></div>
                      <div class="w-2 h-2 bg-primary rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
                      <span class="text-gray-500 text-sm ml-2">AI正在思考中...</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 底部输入区域 -->
          <div v-if="currentSessionId" class="bg-white border-t border-gray-200 p-4">
            <div class="chat-container max-w-4xl mx-auto">
              <!-- 上传区域 -->
              <div v-if="showUpload" class="mb-4 p-4 bg-gray-50 rounded-lg">
                <div class="flex items-center justify-between mb-3">
                  <h4 class="font-medium text-gray-700">上传文档</h4>
                  <button @click="showUpload = false" class="text-gray-400 hover:text-gray-600">
                    <i class="ri-close-line"></i>
                  </button>
                </div>
                <div 
                  @drop="handleDrop"
                  @dragover.prevent
                  @dragenter.prevent
                  class="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center hover:border-primary transition-colors"
                >
                  <i class="ri-upload-cloud-line text-3xl text-gray-400 mb-2"></i>
                  <p class="text-gray-600">拖拽文件到此处或 
                    <label class="text-primary cursor-pointer hover:underline">
                      点击选择
                      <input 
                        type="file" 
                        @change="handleFileSelect"
                        accept=".pdf,.txt,.docx"
                        multiple
                        class="hidden"
                      >
                    </label>
                  </p>
                  <p class="text-xs text-gray-500 mt-1">支持 PDF、TXT、DOCX 格式，最大50MB</p>
                </div>
                <!-- 已上传文档 -->
                <div v-if="sessionDocs.length > 0" class="mt-3">
                  <div class="text-sm text-gray-600 mb-2">本次对话已上传：</div>
                  <div class="flex flex-wrap gap-2">
                    <span 
                      v-for="doc in sessionDocs" 
                      :key="doc.filename"
                      class="inline-flex items-center gap-1 px-2 py-1 bg-green-100 text-green-700 rounded text-xs"
                    >
                      <i class="ri-file-text-line"></i>
                      {{ doc.filename }}
                    </span>
                  </div>
                </div>
              </div>

              <!-- 输入框 -->
              <div class="flex items-end gap-3">
                <button 
                  @click="showUpload = !showUpload"
                  class="w-8 h-8 flex items-center justify-center text-gray-400 hover:text-primary transition-colors"
                  :class="{ 'text-primary': showUpload }"
                >
                  <i class="ri-add-line"></i>
                </button>

                <div class="flex-1 relative">
                  <textarea
                    v-model="inputMessage"
                    @keydown.ctrl.enter="sendMessage"
                    @input="adjustTextarea"
                    placeholder="请输入您的问题..."
                    class="w-full px-4 py-3 pr-12 bg-gray-50 border border-gray-200 rounded-2xl focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent resize-none text-sm min-h-[44px] max-h-[96px] overflow-y-auto"
                    rows="1"
                    :disabled="sending"
                  ></textarea>
                </div>

                <button @click="startVoiceRecognition" class="w-8 h-8 flex items-center justify-center text-gray-400 hover:text-primary transition-colors">
                  <i class="ri-mic-line"></i>
                </button>

                <button 
                  @click="sendMessage"
                  :disabled="!inputMessage.trim() || sending"
                  class="w-8 h-8 bg-primary text-white flex items-center justify-center hover:bg-blue-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed rounded-lg"
                >
                  <i class="ri-send-plane-line"></i>
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- 历史记录栏 -->
        <div 
          class="bg-white border-l border-gray-200 flex flex-col transition-all duration-300 ease-in-out absolute right-0 top-0 bottom-0 z-20"
          :style="{ 
            width: isHistoryExpanded ? '20rem' : '0', 
            opacity: isHistoryExpanded ? '1' : '0',
            visibility: isHistoryExpanded ? 'visible' : 'hidden'
          }"
        >
          <!-- 历史记录头部 -->
          <div class="flex flex-col">
            <div class="flex items-center justify-between p-4">
              <span class="text-gray-900 font-medium">对话记录</span>
              <button 
                @click="toggleHistory"
                class="w-8 h-8 flex items-center justify-center text-gray-400 hover:text-gray-600 transition-colors"
              >
                <i class="ri-arrow-right-s-line text-lg"></i>
              </button>
            </div>

            <!-- 新对话按钮 -->
            <div class="px-4 pb-4">
              <button 
                @click="newChat"
                class="w-full bg-primary text-white py-2.5 rounded-lg hover:bg-blue-600 flex items-center justify-center gap-2 transition-colors"
              >
                <i class="ri-add-line"></i>
                <span>新对话</span>
              </button>
            </div>
          </div>

          <!-- 对话记录列表 -->
          <div class="flex-1 overflow-y-auto">
            <div class="p-2 space-y-1">
              <div 
                v-for="chat in chatHistory" 
                :key="chat.id"
                @click="switchChat(chat.id)"
                class="p-3 rounded-lg hover:bg-gray-50 cursor-pointer transition-colors"
                :class="{ 'border-l-2 border-primary bg-blue-50': chat.id === currentSessionId }"
              >
                <div class="flex items-start">
                  <div class="flex-1 min-w-0">
                    <div class="flex items-center justify-between mb-1">
                      <h3 class="text-sm font-medium text-gray-900 truncate">{{ chat.title }}</h3>
                      <span class="text-xs text-gray-500 ml-2">{{ formatTime(chat.time) }}</span>
                    </div>
                    <p class="text-xs text-gray-600 line-clamp-2">{{ chat.preview }}</p>
                  </div>
                </div>
              </div>
              
              <div v-if="chatHistory.length === 0" class="text-center py-8 text-gray-500">
                暂无历史对话
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../stores/auth'

export default {
  name: 'Major',
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()
    
    // 历史记录状态
    const isHistoryExpanded = ref(false)
    const historyPanelWidth = computed(() => isHistoryExpanded.value ? '20rem' : '0')
    const historyIconClass = computed(() => 
      isHistoryExpanded.value ? 'ri-arrow-right-s-line' : 'ri-arrow-left-s-line'
    )

    // 聊天状态
    const currentSessionId = ref('')
    const currentMessages = ref([])
    const inputMessage = ref('')
    const sending = ref(false)
    const chatHistory = ref([])
    const chatContainer = ref(null)
    
    // 上传状态
    const showUpload = ref(false)
    const sessionDocs = ref([])

    // 生成UUID
    const generateUUID = () => {
      return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
        const r = Math.random() * 16 | 0
        const v = c === 'x' ? r : (r & 0x3 | 0x8)
        return v.toString(16)
      })
    }

    // 切换历史记录面板
    const toggleHistory = () => {
      isHistoryExpanded.value = !isHistoryExpanded.value
    }

    // 新建对话
    const newChat = () => {
      const sessionId = generateUUID()
      const newChatData = {
        id: sessionId,
        title: '新对话',
        time: new Date(),
        messages: [],
        preview: '点击开始对话...'
      }
      
      chatHistory.value.unshift(newChatData)
      switchChat(sessionId)
      saveChatHistory()
      
      ElMessage.success('新对话已创建')
    }

    // 切换对话
    const switchChat = (sessionId) => {
      currentSessionId.value = sessionId
      const chat = chatHistory.value.find(c => c.id === sessionId)
      if (chat) {
        currentMessages.value = [...chat.messages]
        sessionDocs.value = [] // 清空文档（不保存）
      }
      scrollToBottom()
    }

    // 发送消息
    const sendMessage = async () => {
      if (!inputMessage.value.trim() || sending.value) return
      if (!currentSessionId.value) {
        ElMessage.warning('请先新建对话')
        return
      }

      const message = inputMessage.value.trim()
      inputMessage.value = ''

      // 添加用户消息
      const userMessage = {
        type: 'user',
        text: message,
        time: new Date()
      }
      currentMessages.value.push(userMessage)
      
      sending.value = true
      scrollToBottom()

      try {
        const response = await fetch('http://localhost:8000/ask', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${authStore.token}`
          },
          body: JSON.stringify({
            question: message,
            session_id: currentSessionId.value,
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
          message: result.message,
          confidence: result.confidence
        }
        currentMessages.value.push(aiMessage)

        updateChatHistory()
        
      } catch (error) {
        console.error('发送消息失败:', error)
        ElMessage.error('发送消息失败，请重试')
        
        const errorMessage = {
          type: 'ai',
          text: '抱歉，服务暂时不可用，请稍后重试。',
          time: new Date(),
          source: 'error'
        }
        currentMessages.value.push(errorMessage)
      } finally {
        sending.value = false
        scrollToBottom()
      }
    }

    // 更新聊天历史
    const updateChatHistory = () => {
      const chat = chatHistory.value.find(c => c.id === currentSessionId.value)
      if (chat) {
        chat.messages = [...currentMessages.value]
        const firstUserMessage = chat.messages.find(m => m.type === 'user')
        if (firstUserMessage && chat.title === '新对话') {
          chat.title = firstUserMessage.text.substring(0, 20) + '...'
          chat.preview = firstUserMessage.text.substring(0, 50) + '...'
        }
        saveChatHistory()
      }
    }

    // 保存聊天历史
    const saveChatHistory = () => {
      try {
        const historyData = chatHistory.value.map(chat => ({
          ...chat,
          messages: chat.messages.map(msg => ({
            ...msg,
            time: msg.time.toISOString()
          })),
          time: chat.time.toISOString()
        }))
        localStorage.setItem('medical_chat_history', JSON.stringify(historyData))
      } catch (error) {
        console.error('保存聊天历史失败:', error)
      }
    }

    // 加载聊天历史
    const loadChatHistory = () => {
      try {
        const savedHistory = localStorage.getItem('medical_chat_history')
        if (savedHistory) {
          const historyData = JSON.parse(savedHistory)
          chatHistory.value = historyData.map(chat => ({
            ...chat,
            messages: chat.messages.map(msg => ({
              ...msg,
              time: new Date(msg.time)
            })),
            time: new Date(chat.time)
          }))
        }
      } catch (error) {
        console.error('加载聊天历史失败:', error)
        chatHistory.value = []
      }
    }

    // 文件上传处理
    const handleFileSelect = (event) => {
      const files = Array.from(event.target.files)
      uploadFiles(files)
    }

    const handleDrop = (event) => {
      event.preventDefault()
      const files = Array.from(event.dataTransfer.files)
      uploadFiles(files)
    }

    const uploadFiles = async (files) => {
      for (const file of files) {
        await uploadFile(file)
      }
    }

    const uploadFile = async (file) => {
      // 验证文件
      const validTypes = ['application/pdf', 'text/plain', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document']
      const validExtensions = ['.pdf', '.txt', '.docx']
      
      const isValidType = validTypes.includes(file.type) || 
                         validExtensions.some(ext => file.name.toLowerCase().endsWith(ext))
      
      if (!isValidType) {
        ElMessage.error(`文件 ${file.name} 格式不支持，只支持 PDF、TXT、DOCX 格式`)
        return
      }

      if (file.size > 50 * 1024 * 1024) {
        ElMessage.error(`文件 ${file.name} 太大，最大支持50MB`)
        return
      }

      // 上传文件
      const formData = new FormData()
      formData.append('file', file)
      formData.append('session_id', currentSessionId.value)

      try {
        const response = await fetch('http://localhost:8000/upload', {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${authStore.token}`
          },
          body: formData
        })

        if (!response.ok) {
          throw new Error('上传失败')
        }

        const result = await response.json()
        ElMessage.success(`文档 "${file.name}" 上传成功`)
        
        sessionDocs.value.push({
          filename: file.name,
          chunks: result.processed_chunks,
          time: new Date()
        })
        
      } catch (error) {
        console.error('上传失败:', error)
        ElMessage.error(`文档 "${file.name}" 上传失败`)
      }
    }

    // 工具函数
    const scrollToBottom = () => {
      nextTick(() => {
        if (chatContainer.value) {
          chatContainer.value.scrollTop = chatContainer.value.scrollHeight
        }
      })
    }

    const adjustTextarea = (event) => {
      const textarea = event.target
      textarea.style.height = 'auto'
      textarea.style.height = Math.min(textarea.scrollHeight, 96) + 'px'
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

    const formatMessage = (text) => {
      return text
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/\n/g, '<br>')
    }

    const formatTime = (time) => {
      if (!time) return ''
      const now = new Date()
      const diff = now - time
      const hours = diff / (1000 * 60 * 60)
      
      if (hours < 1) {
        return '刚才'
      } else if (hours < 24) {
        return Math.floor(hours) + '小时前'
      } else {
        return time.toLocaleDateString()
      }
    }

    const logout = async () => {
      await authStore.logout()
      router.push('/login')
    }

    // 组件挂载
    onMounted(() => {
      loadChatHistory()
    })

    return {
      // 状态
      isHistoryExpanded,
      historyPanelWidth,
      historyIconClass,
      currentSessionId,
      currentMessages,
      inputMessage,
      sending,
      chatHistory,
      chatContainer,
      showUpload,
      sessionDocs,
      authStore,
      
      // 方法
      toggleHistory,
      newChat,
      switchChat,
      sendMessage,
      handleFileSelect,
      handleDrop,
      adjustTextarea,
      formatMessage,
      formatTime,
      startVoiceRecognition,
      logout
    }
  }
}
</script>

<style scoped>
/* 组件特定样式 - 全局样式已在 style.css 中定义 */
</style>
