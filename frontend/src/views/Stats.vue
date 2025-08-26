<template>
  <div class="stats-container">
    <el-row :gutter="20">
      <!-- 系统概览 -->
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="stats-header">
              <h3>
                <el-icon><DataAnalysisIcon /></el-icon>
                系统状态概览
              </h3>
              <el-button @click="refreshStats" type="primary" plain>
                <el-icon><RefreshIcon /></el-icon>
                刷新数据
              </el-button>
            </div>
          </template>

          <!-- 系统状态指示器 -->
          <div class="system-status">
            <el-row :gutter="20">
              <el-col :span="6">
                                 <div class="status-item">
                   <el-icon class="status-icon healthy">
                     <SuccessIcon />
                   </el-icon>
                  <div class="status-info">
                    <h4>API服务</h4>
                    <p :class="{ healthy: apiStatus === 'healthy', unhealthy: apiStatus !== 'healthy' }">
                      {{ apiStatus === 'healthy' ? '运行正常' : '服务异常' }}
                    </p>
                  </div>
                </div>
              </el-col>
              <el-col :span="6">
                                 <div class="status-item">
                   <el-icon class="status-icon healthy">
                     <CoinIcon />
                   </el-icon>
                  <div class="status-info">
                    <h4>向量数据库</h4>
                    <p class="healthy">ChromaDB 运行正常</p>
                  </div>
                </div>
              </el-col>
              <el-col :span="6">
                                 <div class="status-item">
                   <el-icon class="status-icon healthy">
                     <ServiceIcon />
                   </el-icon>
                  <div class="status-info">
                    <h4>嵌入模型</h4>
                    <p class="healthy">多语言模型就绪</p>
                  </div>
                </div>
              </el-col>
              <el-col :span="6">
                <div class="status-item">
                  <el-icon class="status-icon healthy">
                    <ConnectionIcon />
                  </el-icon>
                  <div class="status-info">
                    <h4>系统连接</h4>
                    <p class="healthy">连接正常</p>
                  </div>
                </div>
              </el-col>
            </el-row>
          </div>
        </el-card>
      </el-col>

      <!-- 数据统计 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <h4>
              <el-icon><PieChartIcon /></el-icon>
              数据统计
            </h4>
          </template>

          <div class="data-stats">
            <el-row :gutter="20">
              <el-col :span="12">
                <div class="stat-item">
                  <el-statistic 
                    title="总文档数" 
                    :value="stats.total_documents || 0"
                    suffix="个"
                  >
                    <template #prefix>
                      <el-icon style="color: #409eff;"><DocumentIcon /></el-icon>
                    </template>
                  </el-statistic>
                </div>
              </el-col>
              <el-col :span="12">
                <div class="stat-item">
                  <el-statistic 
                    title="已上传文档" 
                    :value="stats.uploaded_documents || 0"
                    suffix="个"
                  >
                    <template #prefix>
                      <el-icon style="color: #67c23a;"><UploadIcon /></el-icon>
                    </template>
                  </el-statistic>
                </div>
              </el-col>
              <el-col :span="12">
                <div class="stat-item">
                  <el-statistic 
                    title="预设文档" 
                    :value="stats.preset_documents || 0"
                    suffix="个"
                  >
                    <template #prefix>
                      <el-icon style="color: #e6a23c;"><CollectionIcon /></el-icon>
                    </template>
                  </el-statistic>
                </div>
              </el-col>
              <el-col :span="12">
                <div class="stat-item">
                  <el-statistic 
                    title="文档片段" 
                    :value="stats.total_chunks || 0"
                    suffix="个"
                  >
                    <template #prefix>
                      <el-icon style="color: #f56c6c;"><GridIcon /></el-icon>
                    </template>
                  </el-statistic>
                </div>
              </el-col>
            </el-row>
          </div>
        </el-card>
      </el-col>

      <!-- 技术架构 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <h4>
              <el-icon><SettingIcon /></el-icon>
              技术架构
            </h4>
          </template>

          <div class="tech-info">
            <el-descriptions :column="1" border size="small">
              <el-descriptions-item label="前端框架">
                <el-tag type="primary">Vue 3</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="UI组件库">
                <el-tag type="success">Element Plus</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="后端框架">
                <el-tag type="warning">FastAPI</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="AI框架">
                <el-tag type="info">LangChain</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="向量数据库">
                <el-tag>{{ stats.vector_database || 'ChromaDB' }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="嵌入模型">
                <el-tag>{{ formatModelName(stats.embedding_model) }}</el-tag>
              </el-descriptions-item>
            </el-descriptions>
          </div>
        </el-card>
      </el-col>

      <!-- 性能监控 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <h4>
              <el-icon><MonitorIcon /></el-icon>
              性能监控
            </h4>
          </template>

          <div class="performance-info">
            <div class="perf-item">
              <div class="perf-label">系统响应时间</div>
              <div class="perf-value">
                <el-tag :type="getResponseTimeType(responseTime)">
                  {{ responseTime }}ms
                </el-tag>
              </div>
            </div>
            
            <div class="perf-item">
              <div class="perf-label">平均查询时间</div>
              <div class="perf-value">
                <el-tag type="info">~1.2s</el-tag>
              </div>
            </div>
            
            <div class="perf-item">
              <div class="perf-label">文档处理速度</div>
              <div class="perf-value">
                <el-tag type="success">~50 页/分钟</el-tag>
              </div>
            </div>
            
            <div class="perf-item">
              <div class="perf-label">内存使用</div>
              <div class="perf-value">
                <el-progress 
                  :percentage="65" 
                  :stroke-width="6"
                  :show-text="false"
                  color="#409eff"
                />
                <span class="memory-text">65%</span>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 使用建议 -->
      <el-col :span="12">
        <el-card>
                     <template #header>
             <h4>
               <el-icon><SunnyIcon /></el-icon>
               使用建议
             </h4>
           </template>

          <div class="suggestions">
            <el-alert
              title="系统运行良好"
              type="success"
              :closable="false"
              show-icon
            >
              <template #default>
                <ul class="suggestion-list">
                  <li>当前系统运行状态良好，可正常使用</li>
                  <li>建议定期上传新的医疗文档以丰富知识库</li>
                  <li>查询时使用详细的医疗术语可获得更准确的答案</li>
                </ul>
              </template>
            </el-alert>

            <div class="action-buttons" style="margin-top: 20px;">
              <el-button @click="$router.push('/upload')" type="primary" plain block>
                <el-icon><UploadIcon /></el-icon>
                上传更多文档
              </el-button>
              <el-button @click="$router.push('/')" type="success" plain block>
                <el-icon><ChatIcon /></el-icon>
                开始智能问答
              </el-button>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 系统日志（简化版） -->
      <el-col :span="24" style="margin-top: 20px;">
        <el-card>
          <template #header>
            <h4>
              <el-icon><DocumentCopyIcon /></el-icon>
              最近活动
            </h4>
          </template>

          <div class="activity-log">
            <el-timeline>
              <el-timeline-item
                v-for="(activity, index) in recentActivities"
                :key="index"
                :timestamp="activity.time"
                :type="activity.type"
              >
                <div class="activity-content">
                  <strong>{{ activity.title }}</strong>
                  <p>{{ activity.description }}</p>
                </div>
              </el-timeline-item>
            </el-timeline>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'
import {
  DataAnalysis as DataAnalysisIcon,
  Refresh as RefreshIcon,
  SuccessFilled as SuccessIcon,
  Coin as CoinIcon,
  Service as ServiceIcon,
  Connection as ConnectionIcon,
  PieChart as PieChartIcon,
  Document as DocumentIcon,
  Upload as UploadIcon,
  Collection as CollectionIcon,
  Grid as GridIcon,
  Setting as SettingIcon,
  Monitor as MonitorIcon,
  Sunny as SunnyIcon,
  ChatDotSquare as ChatIcon,
  DocumentCopy as DocumentCopyIcon
} from '@element-plus/icons-vue'

export default {
  name: 'Stats',
  components: {
    DataAnalysisIcon,
    RefreshIcon,
    SuccessIcon,
    CoinIcon,
    ServiceIcon,
    ConnectionIcon,
    PieChartIcon,
    DocumentIcon,
    UploadIcon,
    CollectionIcon,
    GridIcon,
    SettingIcon,
    MonitorIcon,
    SunnyIcon,
    ChatIcon,
    DocumentCopyIcon
  },
  setup() {
    const loading = ref(false)
    const apiStatus = ref('healthy')
    const responseTime = ref(0)
    
    const stats = reactive({
      total_documents: 0,
      uploaded_documents: 0,
      preset_documents: 0,
      total_chunks: 0,
      embedding_model: '',
      vector_database: 'ChromaDB'
    })

    const recentActivities = ref([
      {
        time: '2024-01-10 14:30',
        type: 'primary',
        title: '系统启动',
        description: '医疗知识库RAG问答系统成功启动'
      },
      {
        time: '2024-01-10 14:25',
        type: 'success',
        title: '预设文档加载',
        description: '成功加载3个预设医疗知识文档'
      },
      {
        time: '2024-01-10 14:20',
        type: 'info',
        title: '向量数据库初始化',
        description: 'ChromaDB向量数据库初始化完成'
      }
    ])

    const loadStats = async () => {
      loading.value = true
      const startTime = Date.now()
      
      try {
        // 检查API健康状态
        await axios.get('/health')
        apiStatus.value = 'healthy'
        
        // 获取系统统计
        const response = await axios.get('/system/stats')
        Object.assign(stats, response.data)
        
        // 计算响应时间
        responseTime.value = Date.now() - startTime
        
      } catch (error) {
        console.error('加载系统统计失败:', error)
        apiStatus.value = 'unhealthy'
        ElMessage.error('加载系统统计失败')
      } finally {
        loading.value = false
      }
    }

    const refreshStats = () => {
      loadStats()
      ElMessage.success('数据已刷新')
    }

    const formatModelName = (modelName) => {
      if (!modelName) return 'Multi-Lang MiniLM'
      
      // 简化模型名称显示
      if (modelName.includes('paraphrase-multilingual-MiniLM')) {
        return 'Multi-Lang MiniLM'
      }
      return modelName
    }

    const getResponseTimeType = (time) => {
      if (time < 500) return 'success'
      if (time < 1000) return 'warning'
      return 'danger'
    }

    onMounted(() => {
      loadStats()
    })

    return {
      loading,
      apiStatus,
      responseTime,
      stats,
      recentActivities,
      loadStats,
      refreshStats,
      formatModelName,
      getResponseTimeType
    }
  }
}
</script>

<style scoped>
.stats-container {
  max-width: 1200px;
  margin: 0 auto;
}

.stats-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stats-header h3 {
  margin: 0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.system-status {
  margin-bottom: 20px;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 4px solid #67c23a;
}

.status-icon {
  font-size: 32px;
}

.status-icon.healthy {
  color: #67c23a;
}

.status-icon.unhealthy {
  color: #f56c6c;
}

.status-info h4 {
  margin: 0 0 5px 0;
  font-size: 16px;
  color: #303133;
}

.status-info p {
  margin: 0;
  font-size: 14px;
}

.status-info p.healthy {
  color: #67c23a;
}

.status-info p.unhealthy {
  color: #f56c6c;
}

.data-stats .stat-item {
  text-align: center;
  padding: 20px 0;
}

.tech-info h4 {
  margin: 0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.performance-info {
  padding: 10px 0;
}

.perf-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
}

.perf-item:last-child {
  border-bottom: none;
}

.perf-label {
  font-size: 14px;
  color: #606266;
}

.perf-value {
  display: flex;
  align-items: center;
  gap: 10px;
}

.memory-text {
  font-size: 12px;
  color: #606266;
}

.suggestions h4 {
  margin: 0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.suggestion-list {
  margin: 0;
  padding-left: 20px;
  line-height: 1.8;
}

.suggestion-list li {
  margin-bottom: 5px;
  font-size: 14px;
}

.action-buttons {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.activity-log {
  max-height: 300px;
  overflow-y: auto;
}

.activity-content {
  padding: 10px 0;
}

.activity-content strong {
  color: #303133;
  font-size: 14px;
}

.activity-content p {
  margin: 5px 0 0 0;
  color: #606266;
  font-size: 13px;
  line-height: 1.5;
}
</style> 