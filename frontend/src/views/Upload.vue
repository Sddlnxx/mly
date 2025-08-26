<template>
  <div class="upload-container">
    <el-row :gutter="20">
      <!-- 上传区域 -->
      <el-col :span="16">
        <el-card>
          <template #header>
            <h3>
              <el-icon><UploadIcon /></el-icon>
              上传医疗文档
            </h3>
          </template>

          <div class="upload-area">
            <el-upload
              ref="uploadRef"
              class="upload-dragger"
              drag
              :action="uploadAction"
              :headers="uploadHeaders"
              :before-upload="beforeUpload"
              :on-success="onUploadSuccess"
              :on-error="onUploadError"
              :on-progress="onUploadProgress"
              :show-file-list="false"
              :disabled="uploading"
              multiple
              accept=".pdf,.txt,.docx"
            >
              <div class="upload-content">
                <el-icon class="upload-icon" :class="{ uploading: uploading }">
                  <UploadFilled v-if="!uploading" />
                  <Loading v-else />
                </el-icon>
                <div class="upload-text">
                  <p v-if="!uploading">将文件拖到此处，或<em>点击上传</em></p>
                  <p v-else>上传中，请稍候...</p>
                </div>
                <div class="upload-hint">
                  支持 PDF、TXT、DOCX 格式的医疗文档
                </div>
              </div>
            </el-upload>

            <!-- 上传进度 -->
            <div v-if="uploading" class="upload-progress">
              <el-progress 
                :percentage="uploadPercentage" 
                :stroke-width="8"
                :color="progressColor"
              />
              <p class="progress-text">{{ uploadStatusText }}</p>
            </div>
          </div>

          <!-- 上传历史 -->
          <div v-if="uploadHistory.length > 0" class="upload-history">
            <el-divider content-position="left">
              <small>本次上传记录</small>
            </el-divider>
            
            <div class="history-list">
              <div 
                v-for="(item, index) in uploadHistory" 
                :key="index"
                class="history-item"
                :class="{ success: item.status === 'success', error: item.status === 'error' }"
              >
                <div class="history-info">
                  <el-icon>
                    <Document v-if="item.status === 'success'" />
                    <WarningFilled v-else />
                  </el-icon>
                  <span class="filename">{{ item.filename }}</span>
                  <el-tag 
                    :type="item.status === 'success' ? 'success' : 'danger'" 
                    size="small"
                  >
                    {{ item.status === 'success' ? '成功' : '失败' }}
                  </el-tag>
                </div>
                <div class="history-details">
                  <span v-if="item.status === 'success'" class="upload-time">
                    {{ formatTime(item.time) }} - 处理了 {{ item.chunks }} 个文档片段
                  </span>
                  <span v-else class="error-message">
                    {{ item.error }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 侧边栏说明 -->
      <el-col :span="8">
        <!-- 上传说明 -->
        <el-card class="info-card">
          <template #header>
            <h4>
              <el-icon><InfoIcon /></el-icon>
              上传说明
            </h4>
          </template>
          
          <div class="info-content">
            <h5>支持的文件格式：</h5>
            <ul>
              <li><strong>PDF</strong> - 医疗报告、诊断书、学术论文等</li>
              <li><strong>TXT</strong> - 纯文本医疗资料</li>
              <li><strong>DOCX</strong> - Word格式的医疗文档</li>
            </ul>

            <h5>文档要求：</h5>
            <ul>
              <li>文件大小不超过 50MB</li>
              <li>内容应与医疗健康相关</li>
              <li>建议使用中文或英文</li>
              <li>确保文档内容清晰可读</li>
            </ul>

            <h5>处理流程：</h5>
            <ol>
              <li>上传文档到服务器</li>
              <li>提取和预处理文本内容</li>
              <li>分割成合适的文档片段</li>
              <li>生成向量嵌入</li>
              <li>存储到向量数据库</li>
            </ol>
          </div>
        </el-card>

        <!-- 示例文档 -->
        <el-card class="examples-card" style="margin-top: 20px;">
          <template #header>
            <h4>
              <el-icon><CollectionIcon /></el-icon>
              示例文档
            </h4>
          </template>
          
          <div class="examples-content">
            <p>系统已预装以下医疗知识文档：</p>
            <ul class="examples-list">
              <li>
                <el-icon><DocumentIcon /></el-icon>
                常见疾病诊断指南
              </li>
              <li>
                <el-icon><DocumentIcon /></el-icon>
                急救知识手册
              </li>
              <li>
                <el-icon><DocumentIcon /></el-icon>
                药物使用指南
              </li>
            </ul>
            
            <el-button 
              @click="$router.push('/documents')" 
              type="primary" 
              plain 
              block
              style="margin-top: 15px;"
            >
              <el-icon><FolderIcon /></el-icon>
              查看所有文档
            </el-button>
          </div>
        </el-card>

        <!-- 快速测试 -->
        <el-card class="test-card" style="margin-top: 20px;">
          <template #header>
            <h4>
              <el-icon><ChatIcon /></el-icon>
              快速测试
            </h4>
          </template>
          
          <div class="test-content">
            <p>上传文档后，可以立即测试问答效果：</p>
            <el-button 
              @click="$router.push('/')" 
              type="success" 
              block
            >
              <el-icon><PositionIcon /></el-icon>
              开始问答测试
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../stores/auth'
import {
  Upload as UploadIcon,
  UploadFilled as UploadFilledIcon,
  Loading as LoadingIcon,
  Document as DocumentIcon,
  WarningFilled as WarningIcon,
  InfoFilled as InfoIcon,
  Collection as CollectionIcon,
  FolderOpened as FolderIcon,
  ChatDotSquare as ChatIcon,
  Position as PositionIcon
} from '@element-plus/icons-vue'

export default {
  name: 'Upload',
  components: {
    UploadIcon,
    UploadFilledIcon,
    LoadingIcon,
    DocumentIcon,
    WarningIcon,
    InfoIcon,
    CollectionIcon,
    FolderIcon,
    ChatIcon,
    PositionIcon
  },
  setup() {
    const authStore = useAuthStore()
    const uploadRef = ref(null)
    const uploading = ref(false)
    const uploadPercentage = ref(0)
    const uploadStatusText = ref('')
    const uploadHistory = ref([])
    
    const uploadAction = 'http://localhost:8000/upload-document'
    
    const uploadHeaders = computed(() => ({
      'Authorization': `Bearer ${authStore.token}`
    }))
    
    const progressColor = [
      { color: '#f56c6c', percentage: 20 },
      { color: '#e6a23c', percentage: 40 },
      { color: '#5cb87a', percentage: 60 },
      { color: '#1989fa', percentage: 80 },
      { color: '#6f7ad3', percentage: 100 }
    ]

    const beforeUpload = (file) => {
      // 检查文件类型
      const validTypes = ['application/pdf', 'text/plain', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document']
      const validExtensions = ['.pdf', '.txt', '.docx']
      
      const isValidType = validTypes.includes(file.type) || 
                         validExtensions.some(ext => file.name.toLowerCase().endsWith(ext))
      
      if (!isValidType) {
        ElMessage.error('只支持 PDF、TXT、DOCX 格式的文件')
        return false
      }

      // 检查文件大小（50MB）
      const isValidSize = file.size / 1024 / 1024 < 50
      if (!isValidSize) {
        ElMessage.error('文件大小不能超过 50MB')
        return false
      }

      uploading.value = true
      uploadPercentage.value = 0
      uploadStatusText.value = '正在上传文件...'
      
      return true
    }

    const onUploadProgress = (event, file, fileList) => {
      uploadPercentage.value = Math.round(event.percent)
      
      if (uploadPercentage.value < 50) {
        uploadStatusText.value = '正在上传文件...'
      } else if (uploadPercentage.value < 80) {
        uploadStatusText.value = '正在处理文档...'
      } else {
        uploadStatusText.value = '正在生成向量嵌入...'
      }
    }

    const onUploadSuccess = (response, file, fileList) => {
      uploading.value = false
      uploadPercentage.value = 100
      uploadStatusText.value = '上传完成'
      
      ElMessage.success(`文档 "${file.name}" 上传成功`)
      
      // 添加到上传历史
      uploadHistory.value.unshift({
        filename: file.name,
        status: 'success',
        time: new Date(),
        chunks: response.processed_chunks
      })
      
      // 重置进度
      setTimeout(() => {
        uploadPercentage.value = 0
        uploadStatusText.value = ''
      }, 2000)
    }

    const onUploadError = (error, file, fileList) => {
      uploading.value = false
      uploadPercentage.value = 0
      uploadStatusText.value = ''
      
      let errorMessage = '上传失败'
      try {
        const errorData = JSON.parse(error.message)
        errorMessage = errorData.detail || errorMessage
      } catch (e) {
        // 使用默认错误消息
      }
      
      ElMessage.error(`文档 "${file.name}" 上传失败: ${errorMessage}`)
      
      // 添加到上传历史
      uploadHistory.value.unshift({
        filename: file.name,
        status: 'error',
        time: new Date(),
        error: errorMessage
      })
    }

    const formatTime = (time) => {
      return time.toLocaleTimeString('zh-CN')
    }

    return {
      uploadRef,
      uploading,
      uploadPercentage,
      uploadStatusText,
      uploadHistory,
      uploadAction,
      uploadHeaders,
      progressColor,
      beforeUpload,
      onUploadProgress,
      onUploadSuccess,
      onUploadError,
      formatTime
    }
  }
}
</script>

<style scoped>
.upload-container {
  max-width: 1200px;
  margin: 0 auto;
}

.upload-area {
  margin-bottom: 30px;
}

.upload-dragger {
  width: 100%;
}

.upload-content {
  padding: 60px 20px;
  text-align: center;
}

.upload-icon {
  font-size: 67px;
  color: #c0c4cc;
  margin-bottom: 16px;
  transition: all 0.3s;
}

.upload-icon.uploading {
  animation: spin 1s linear infinite;
  color: #409eff;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.upload-text {
  margin-bottom: 15px;
}

.upload-text p {
  font-size: 16px;
  color: #606266;
  margin: 0;
}

.upload-text em {
  font-style: normal;
  color: #409eff;
  cursor: pointer;
}

.upload-hint {
  font-size: 12px;
  color: #909399;
}

.upload-progress {
  margin-top: 20px;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 6px;
}

.progress-text {
  text-align: center;
  margin-top: 10px;
  color: #606266;
  font-size: 14px;
}

.upload-history {
  margin-top: 30px;
}

.history-list {
  max-height: 300px;
  overflow-y: auto;
}

.history-item {
  padding: 15px;
  border-radius: 6px;
  margin-bottom: 10px;
  border: 1px solid #e4e7ed;
  transition: all 0.3s;
}

.history-item.success {
  border-color: #67c23a;
  background: #f0f9ff;
}

.history-item.error {
  border-color: #f56c6c;
  background: #fef0f0;
}

.history-info {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 5px;
}

.filename {
  flex: 1;
  font-weight: 500;
}

.history-details {
  font-size: 12px;
  color: #909399;
  margin-left: 30px;
}

.error-message {
  color: #f56c6c;
}

.info-card h4,
.examples-card h4,
.test-card h4 {
  margin: 0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.info-content h5 {
  margin: 15px 0 8px 0;
  color: #606266;
  font-size: 14px;
}

.info-content ul,
.info-content ol {
  margin: 0 0 15px 0;
  padding-left: 20px;
  line-height: 1.6;
}

.info-content li {
  margin-bottom: 5px;
  color: #606266;
  font-size: 13px;
}

.examples-list {
  list-style: none;
  padding: 0;
  margin: 15px 0;
}

.examples-list li {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 0;
  color: #606266;
  font-size: 14px;
}

.test-content p {
  color: #606266;
  font-size: 14px;
  margin-bottom: 15px;
  line-height: 1.6;
}
</style> 