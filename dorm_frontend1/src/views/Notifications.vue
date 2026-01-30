<template>
  <div class="notifications-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>消息通知</span>
          <el-button type="primary" @click="markAllRead" :disabled="unreadCount === 0">
            全部标记为已读
          </el-button>
        </div>
      </template>
      
      <!-- 筛选条件 -->
      <el-tabs v-model="activeTab" @tab-click="loadList">
        <el-tab-pane label="全部" name="all" />
        <el-tab-pane label="未读" name="unread">
          <template #label>
            未读
            <el-badge :value="unreadCount" :hidden="unreadCount === 0" class="tab-badge" />
          </template>
        </el-tab-pane>
        <el-tab-pane label="已读" name="read" />
      </el-tabs>
      
      <!-- 通知列表 -->
      <div class="notification-list" v-loading="loading">
        <div
          v-for="item in tableData"
          :key="item.id"
          class="notification-item"
          :class="{ 'is-read': item.is_read }"
          @click="handleRead(item)"
        >
          <div class="notification-icon">
            <el-icon :size="24" :color="getIconColor(item.notification_type)">
              <component :is="getIcon(item.notification_type)" />
            </el-icon>
          </div>
          
          <div class="notification-content">
            <div class="notification-title">
              <span class="title-text">{{ item.title }}</span>
              <el-tag v-if="!item.is_read" type="danger" size="small">未读</el-tag>
            </div>
            <div class="notification-text">{{ item.content }}</div>
            <div class="notification-time">{{ formatDate(item.created_at) }}</div>
          </div>
        </div>
        
        <el-empty v-if="tableData.length === 0" description="暂无通知" />
      </div>
      
      <!-- 分页 -->
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next"
        @size-change="loadList"
        @current-change="loadList"
        class="pagination"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { notificationAPI } from '@/api'
import {
  Bell,
  Calendar,
  DocumentCopy,
  Tools,
  Warning,
  Message
} from '@element-plus/icons-vue'

const loading = ref(false)
const activeTab = ref('all')
const unreadCount = ref(0)

const tableData = ref([])
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const getIcon = (type) => {
  const iconMap = {
    attendance: Calendar,
    application: DocumentCopy,
    repair: Tools,
    violation: Warning,
    system: Message
  }
  return iconMap[type] || Bell
}

const getIconColor = (type) => {
  const colorMap = {
    attendance: '#409eff',
    application: '#67c23a',
    repair: '#e6a23c',
    violation: '#f56c6c',
    system: '#909399'
  }
  return colorMap[type] || '#409eff'
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const now = new Date()
  const diff = now - date
  
  // 小于1分钟
  if (diff < 60000) {
    return '刚刚'
  }
  // 小于1小时
  if (diff < 3600000) {
    return `${Math.floor(diff / 60000)}分钟前`
  }
  // 小于1天
  if (diff < 86400000) {
    return `${Math.floor(diff / 3600000)}小时前`
  }
  // 小于7天
  if (diff < 604800000) {
    return `${Math.floor(diff / 86400000)}天前`
  }
  // 其他显示完整日期
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const loadList = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize
    }
    
    if (activeTab.value === 'unread') {
      params.is_read = false
    } else if (activeTab.value === 'read') {
      params.is_read = true
    }
    
    const res = await notificationAPI.getList(params)
    tableData.value = res.results || []
    pagination.total = res.count || 0
  } catch (error) {
    ElMessage.error('加载通知失败')
  } finally {
    loading.value = false
  }
}

const loadUnreadCount = async () => {
  try {
    const res = await notificationAPI.getUnreadCount()
    unreadCount.value = res.count || 0
  } catch (error) {
    console.error('获取未读数量失败:', error)
  }
}

const handleRead = async (item) => {
  if (!item.is_read) {
    try {
      await notificationAPI.markRead(item.id)
      item.is_read = true
      unreadCount.value = Math.max(0, unreadCount.value - 1)
    } catch (error) {
      console.error('标记已读失败:', error)
    }
  }
}

const markAllRead = async () => {
  try {
    await notificationAPI.markAllRead()
    ElMessage.success('已全部标记为已读')
    unreadCount.value = 0
    loadList()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

onMounted(() => {
  loadList()
  loadUnreadCount()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.tab-badge {
  margin-left: 8px;
}

.notification-list {
  min-height: 400px;
}

.notification-item {
  display: flex;
  gap: 15px;
  padding: 15px;
  border-bottom: 1px solid #f0f0f0;
  cursor: pointer;
  transition: background-color 0.3s;
}

.notification-item:hover {
  background-color: #f5f7fa;
}

.notification-item.is-read {
  opacity: 0.6;
}

.notification-icon {
  flex-shrink: 0;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f5f7fa;
  border-radius: 50%;
}

.notification-content {
  flex: 1;
  min-width: 0;
}

.notification-title {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}

.title-text {
  font-size: 16px;
  font-weight: 500;
  color: #303133;
}

.notification-text {
  font-size: 14px;
  color: #606266;
  line-height: 1.5;
  margin-bottom: 8px;
}

.notification-time {
  font-size: 12px;
  color: #909399;
}

.pagination {
  margin-top: 20px;
  justify-content: flex-end;
}
</style>
