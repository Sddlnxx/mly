<template>
  <div class="documents-container">
    <el-card>
      <template #header>
        <div class="documents-header">
          <h3>
            <el-icon><FolderIcon /></el-icon>
            文档管理
          </h3>
          <div class="header-actions">
            <el-button @click="refreshDocuments" type="primary" plain>
              <el-icon><RefreshIcon /></el-icon>
              刷新
            </el-button>
            <el-button @click="$router.push('/upload')" type="success">
              <el-icon><PlusIcon /></el-icon>
              上传文档
            </el-button>
          </div>
        </div>
      </template>

      <!-- 文档统计 -->
      <div class="documents-stats">
        <el-row :gutter="20">
          <el-col :span="6">
            <el-statistic title="总文档数" :value="stats.total" suffix="个">
              <template #prefix>
                <el-icon><DocumentIcon /></el-icon>
              </template>
            </el-statistic>
          </el-col>
          <el-col :span="6">
            <el-statistic title="已上传文档" :value="stats.uploaded" suffix="个">
              <template #prefix>
                <el-icon><UploadIcon /></el-icon>
              </template>
            </el-statistic>
          </el-col>
          <el-col :span="6">
            <el-statistic title="预设文档" :value="stats.preset" suffix="个">
              <template #prefix>
                <el-icon><CollectionIcon /></el-icon>
              </template>
            </el-statistic>
          </el-col>
          <el-col :span="6">
            <el-statistic title="总文档片段" :value="stats.totalChunks" suffix="个">
              <template #prefix>
                <el-icon><GridIcon /></el-icon>
              </template>
            </el-statistic>
          </el-col>
        </el-row>
      </div>

      <el-divider />

      <!-- 文档列表 -->
      <div class="documents-list">
        <el-table 
          :data="documents" 
          v-loading="loading"
          element-loading-text="加载中..."
          empty-text="暂无文档"
          stripe
        >
          <el-table-column prop="filename" label="文档名称" min-width="200">
            <template #default="{ row }">
              <div class="document-name">
                <el-icon v-if="row.type === 'preset'"><CollectionIcon /></el-icon>
                <el-icon v-else><DocumentIcon /></el-icon>
                <span>{{ row.filename }}</span>
                <el-tag v-if="row.type === 'preset'" type="success" size="small">预设</el-tag>
              </div>
            </template>
          </el-table-column>

          <el-table-column prop="size" label="文件大小" width="120">
            <template #default="{ row }">
              {{ formatFileSize(row.size) }}
            </template>
          </el-table-column>

          <el-table-column prop="chunks_count" label="文档片段" width="100">
            <template #default="{ row }">
              <el-tag type="info" size="small">{{ row.chunks_count }}</el-tag>
            </template>
          </el-table-column>

          <el-table-column prop="upload_time" label="上传时间" width="180">
            <template #default="{ row }">
              {{ formatDate(row.upload_time) }}
            </template>
          </el-table-column>

          <el-table-column prop="type" label="类型" width="100">
            <template #default="{ row }">
              <el-tag :type="row.type === 'preset' ? 'success' : 'primary'" size="small">
                {{ row.type === 'preset' ? '预设' : '上传' }}
              </el-tag>
            </template>
          </el-table-column>

          <el-table-column label="操作" width="150" fixed="right">
            <template #default="{ row }">
              <el-button 
                @click="viewDocument(row)" 
                type="primary" 
                size="small" 
                plain
              >
                <el-icon><ViewIcon /></el-icon>
                查看
              </el-button>
              
              <el-popconfirm
                v-if="row.type !== 'preset'"
                title="确定要删除这个文档吗？"
                @confirm="deleteDocument(row.filename)"
                confirm-button-text="确定"
                cancel-button-text="取消"
              >
                <template #reference>
                  <el-button type="danger" size="small" plain>
                    <el-icon><DeleteIcon /></el-icon>
                    删除
                  </el-button>
                </template>
              </el-popconfirm>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-card>

    <!-- 文档详情对话框 -->
    <el-dialog
      v-model="documentDetailVisible"
      :title="selectedDocument?.filename"
      width="60%"
      top="5vh"
    >
      <div v-if="selectedDocument" class="document-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="文档名称">
            {{ selectedDocument.filename }}
          </el-descriptions-item>
          <el-descriptions-item label="文档类型">
            <el-tag :type="selectedDocument.type === 'preset' ? 'success' : 'primary'">
              {{ selectedDocument.type === 'preset' ? '预设文档' : '上传文档' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="文件大小">
            {{ formatFileSize(selectedDocument.size) }}
          </el-descriptions-item>
          <el-descriptions-item label="文档片段数">
            {{ selectedDocument.chunks_count }}
          </el-descriptions-item>
          <el-descriptions-item label="上传时间">
            {{ formatDate(selectedDocument.upload_time) }}
          </el-descriptions-item>
        </el-descriptions>

        <div class="document-actions" style="margin-top: 20px;">
          <el-button @click="testSearch" type="primary" plain>
            <el-icon><SearchIcon /></el-icon>
            测试搜索
          </el-button>
          <el-button v-if="selectedDocument.type !== 'preset'" @click="confirmDelete" type="danger" plain>
            <el-icon><DeleteIcon /></el-icon>
            删除文档
          </el-button>
        </div>
      </div>
    </el-dialog>

    <!-- 搜索测试对话框 -->
    <el-dialog
      v-model="searchTestVisible"
      title="文档搜索测试"
      width="50%"
    >
      <el-input
        v-model="testQuery"
        placeholder="输入搜索关键词..."
        @keyup.enter="performSearch"
      >
        <template #append>
          <el-button @click="performSearch" type="primary">
            <el-icon><SearchIcon /></el-icon>
            搜索
          </el-button>
        </template>
      </el-input>

      <div v-if="searchResults.length > 0" class="search-results" style="margin-top: 20px;">
        <h4>搜索结果：</h4>
        <el-card v-for="(result, index) in searchResults" :key="index" style="margin-bottom: 10px;">
          <p>{{ result.content.substring(0, 200) }}...</p>
          <div class="result-meta">
            <el-tag size="small">相关性: {{ Math.round(result.relevance * 100) }}%</el-tag>
            <el-tag size="small" type="info">片段 {{ result.chunk_id }}</el-tag>
          </div>
        </el-card>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  FolderOpened as FolderIcon,
  Refresh as RefreshIcon,
  Plus as PlusIcon,
  Document as DocumentIcon,
  Upload as UploadIcon,
  Collection as CollectionIcon,
  Grid as GridIcon,
  View as ViewIcon,
  Delete as DeleteIcon,
  Search as SearchIcon
} from '@element-plus/icons-vue'

export default {
  name: 'Documents',
  components: {
    FolderIcon,
    RefreshIcon,
    PlusIcon,
    DocumentIcon,
    UploadIcon,
    CollectionIcon,
    GridIcon,
    ViewIcon,
    DeleteIcon,
    SearchIcon
  },
  setup() {
    const documents = ref([])
    const loading = ref(false)
    const documentDetailVisible = ref(false)
    const searchTestVisible = ref(false)
    const selectedDocument = ref(null)
    const testQuery = ref('')
    const searchResults = ref([])

    const stats = reactive({
      total: 0,
      uploaded: 0,
      preset: 0,
      totalChunks: 0
    })

    const loadDocuments = async () => {
      loading.value = true
      try {
        const response = await axios.get('/documents')
        documents.value = response.data.documents
        
        // 计算统计数据
        stats.total = documents.value.length
        stats.uploaded = documents.value.filter(d => d.type === 'uploaded').length
        stats.preset = documents.value.filter(d => d.type === 'preset').length
        stats.totalChunks = documents.value.reduce((sum, d) => sum + d.chunks_count, 0)
        
      } catch (error) {
        console.error('加载文档列表失败:', error)
        ElMessage.error('加载文档列表失败')
      } finally {
        loading.value = false
      }
    }

    const refreshDocuments = () => {
      loadDocuments()
    }

    const viewDocument = (document) => {
      selectedDocument.value = document
      documentDetailVisible.value = true
    }

    const deleteDocument = async (filename) => {
      try {
        await axios.delete(`/documents/${encodeURIComponent(filename)}`)
        ElMessage.success('文档删除成功')
        loadDocuments()
      } catch (error) {
        console.error('删除文档失败:', error)
        ElMessage.error('删除文档失败')
      }
    }

    const confirmDelete = async () => {
      try {
        await ElMessageBox.confirm(
          '删除后将无法恢复，确定要删除这个文档吗？',
          '确认删除',
          {
            confirmButtonText: '确定',
            cancelButtonText: '取消',
            type: 'warning'
          }
        )
        await deleteDocument(selectedDocument.value.filename)
        documentDetailVisible.value = false
      } catch (error) {
        // 用户取消删除
      }
    }

    const testSearch = () => {
      testQuery.value = ''
      searchResults.value = []
      searchTestVisible.value = true
    }

    const performSearch = async () => {
      if (!testQuery.value.trim()) return

      try {
        // 这里应该调用搜索API，目前简化处理
        ElMessage.info('搜索功能正在开发中...')
      } catch (error) {
        console.error('搜索失败:', error)
        ElMessage.error('搜索失败')
      }
    }

    const formatFileSize = (bytes) => {
      if (bytes === 0) return '0 B'
      const k = 1024
      const sizes = ['B', 'KB', 'MB', 'GB']
      const i = Math.floor(Math.log(bytes) / Math.log(k))
      return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
    }

    const formatDate = (dateString) => {
      return new Date(dateString).toLocaleString('zh-CN')
    }

    onMounted(() => {
      loadDocuments()
    })

    return {
      documents,
      loading,
      documentDetailVisible,
      searchTestVisible,
      selectedDocument,
      testQuery,
      searchResults,
      stats,
      loadDocuments,
      refreshDocuments,
      viewDocument,
      deleteDocument,
      confirmDelete,
      testSearch,
      performSearch,
      formatFileSize,
      formatDate
    }
  }
}
</script>

<style scoped>
.documents-container {
  max-width: 1200px;
  margin: 0 auto;
}

.documents-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.documents-header h3 {
  margin: 0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.documents-stats {
  margin-bottom: 20px;
}

.document-name {
  display: flex;
  align-items: center;
  gap: 8px;
}

.document-detail {
  padding: 20px 0;
}

.document-actions {
  display: flex;
  gap: 10px;
}

.search-results {
  max-height: 400px;
  overflow-y: auto;
}

.result-meta {
  display: flex;
  gap: 10px;
  margin-top: 10px;
}

.result-meta .el-tag {
  margin: 0;
}
</style> 