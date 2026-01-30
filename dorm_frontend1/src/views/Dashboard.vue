<template>
  <div class="dashboard">
    <h2 class="page-title">系统首页</h2>
    
    <!-- 数据统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <el-icon class="stat-icon" :style="{ color: '#409eff' }">
              <UserFilled />
            </el-icon>
            <div class="stat-info">
              <div class="stat-value">{{ stats.totalStudents }}</div>
              <div class="stat-label">学生总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <el-icon class="stat-icon" :style="{ color: '#67c23a' }">
              <House />
            </el-icon>
            <div class="stat-info">
              <div class="stat-value">{{ stats.totalRooms }}</div>
              <div class="stat-label">宿舍房间</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <el-icon class="stat-icon" :style="{ color: '#e6a23c' }">
              <Tools />
            </el-icon>
            <div class="stat-info">
              <div class="stat-value">{{ stats.pendingRepairs }}</div>
              <div class="stat-label">待处理报修</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <el-icon class="stat-icon" :style="{ color: '#f56c6c' }">
              <Warning />
            </el-icon>
            <div class="stat-info">
              <div class="stat-value">{{ stats.violationCount }}</div>
              <div class="stat-label">本月违规次数</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 快捷操作 -->
    <el-card class="quick-actions" v-if="userStore.userRole !== 'student'">
      <template #header>
        <div class="card-header">
          <span>快捷操作</span>
        </div>
      </template>
      
      <el-row :gutter="20">
        <el-col :xs="24" :sm="12" :md="6" v-if="userStore.hasRole(['admin', 'dorm_manager'])">
          <el-button type="primary" @click="$router.push('/bed-assignments')" class="quick-btn">
            <el-icon><List /></el-icon>
            床位分配
          </el-button>
        </el-col>
        
        <el-col :xs="24" :sm="12" :md="6" v-if="userStore.hasRole(['admin', 'dorm_manager'])">
          <el-button type="success" @click="$router.push('/attendance-checks')" class="quick-btn">
            <el-icon><Calendar /></el-icon>
            创建查寝
          </el-button>
        </el-col>
        
        <el-col :xs="24" :sm="12" :md="6" v-if="userStore.hasRole(['admin', 'dorm_manager'])">
          <el-button type="warning" @click="$router.push('/hygiene-scores')" class="quick-btn">
            <el-icon><Medal /></el-icon>
            卫生评分
          </el-button>
        </el-col>
        
        <el-col :xs="24" :sm="12" :md="6">
          <el-button type="info" @click="$router.push('/notifications')" class="quick-btn">
            <el-icon><Bell /></el-icon>
            消息通知
          </el-button>
        </el-col>
      </el-row>
    </el-card>
    
    <!-- 学生个人信息 -->
    <div v-if="userStore.userRole === 'student'">
      <el-card class="student-info">
        <template #header>
          <div class="card-header">
            <span>我的信息</span>
          </div>
        </template>
        
        <el-descriptions :column="2" border>
          <el-descriptions-item label="学号">{{ studentInfo.student_id }}</el-descriptions-item>
          <el-descriptions-item label="姓名">{{ studentInfo.username }}</el-descriptions-item>
          <el-descriptions-item label="班级">{{ studentInfo.class_name }}</el-descriptions-item>
          <el-descriptions-item label="年级">{{ studentInfo.grade_name }}</el-descriptions-item>
          <el-descriptions-item label="性别">{{ studentInfo.gender_display }}</el-descriptions-item>
          <el-descriptions-item label="联系电话">{{ studentInfo.phone }}</el-descriptions-item>
        </el-descriptions>
      </el-card>
      
      <el-row :gutter="20" style="margin-top: 20px;">
        <el-col :xs="24" :sm="12" :md="6">
          <el-button type="primary" @click="$router.push('/repairs')" class="quick-btn">
            <el-icon><Tools /></el-icon>
            我要报修
          </el-button>
        </el-col>
        
        <el-col :xs="24" :sm="12" :md="6">
          <el-button type="success" @click="$router.push('/applications')" class="quick-btn">
            <el-icon><DocumentCopy /></el-icon>
            住宿申请
          </el-button>
        </el-col>
        
        <el-col :xs="24" :sm="12" :md="6">
          <el-button type="warning" @click="$router.push('/my-info')" class="quick-btn">
            <el-icon><User /></el-icon>
            个人信息
          </el-button>
        </el-col>
        
        <el-col :xs="24" :sm="12" :md="6">
          <el-button type="info" @click="$router.push('/notifications')" class="quick-btn">
            <el-icon><Bell /></el-icon>
            消息通知
          </el-button>
        </el-col>
      </el-row>
    </div>
    
    <!-- 欢迎信息 -->
    <el-card class="welcome-card">
      <h3>欢迎使用廉江市实验学校学生宿舍管理系统</h3>
      <p>当前时间：{{ currentTime }}</p>
      <p>当前用户：{{ userStore.userInfo.username }} ({{ userStore.userRoleDisplay }})</p>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useUserStore } from '@/stores/user'
import { studentAPI, repairAPI, violationRecordAPI, statisticsAPI } from '@/api'

const userStore = useUserStore()

const stats = ref({
  totalStudents: 0,
  totalRooms: 0,
  pendingRepairs: 0,
  violationCount: 0
})

const studentInfo = ref({})
const currentTime = ref('')

// 更新当前时间
const updateTime = () => {
  const now = new Date()
  currentTime.value = now.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false
  })
}

// 获取统计数据
const getStatistics = async () => {
  try {
    const res = await statisticsAPI.getDashboardStats()
    stats.value = {
      totalStudents: res.total_students,
      totalRooms: res.total_rooms,
      pendingRepairs: res.pending_repairs,
      violationCount: res.violation_count
    }
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
}

// 获取学生信息（仅学生角色）
const getStudentInfo = async () => {
  if (userStore.userRole === 'student') {
    try {
      const res = await studentAPI.getMyInfo()
      studentInfo.value = res
    } catch (error) {
      console.error('获取学生信息失败:', error)
    }
  }
}

onMounted(() => {
  updateTime()
  setInterval(updateTime, 1000)
  getStatistics()
  getStudentInfo()
})
</script>

<style scoped>
.dashboard {
  max-width: 1400px;
  margin: 0 auto;
}

.page-title {
  font-size: 24px;
  color: #333;
  margin-bottom: 20px;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  transition: transform 0.3s, box-shadow 0.3s;
}

.stat-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 20px;
}

.stat-icon {
  font-size: 48px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #333;
  margin-bottom: 5px;
}

.stat-label {
  font-size: 14px;
  color: #999;
}

.quick-actions,
.student-info,
.welcome-card {
  margin-bottom: 20px;
}

.card-header {
  font-size: 16px;
  font-weight: bold;
}

.quick-btn {
  width: 100%;
  height: 60px;
  font-size: 16px;
  margin-bottom: 10px;
}

.welcome-card h3 {
  font-size: 18px;
  color: #333;
  margin-bottom: 15px;
}

.welcome-card p {
  font-size: 14px;
  color: #666;
  margin: 8px 0;
}
</style>
