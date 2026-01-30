<template>
  <div class="my-info-page">
    <el-row :gutter="20">
      <!-- 基本信息 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>个人信息</span>
              <el-button type="primary" size="small" @click="showEditDialog = true">编辑</el-button>
            </div>
          </template>
          
          <el-descriptions :column="1" border v-loading="loading">
            <el-descriptions-item label="学号">{{ studentInfo.student_id }}</el-descriptions-item>
            <el-descriptions-item label="姓名">{{ studentInfo.username }}</el-descriptions-item>
            <el-descriptions-item label="性别">{{ studentInfo.gender_display }}</el-descriptions-item>
            <el-descriptions-item label="年级">{{ studentInfo.grade_name }}</el-descriptions-item>
            <el-descriptions-item label="班级">{{ studentInfo.class_name }}</el-descriptions-item>
            <el-descriptions-item label="联系电话">{{ studentInfo.phone || '未设置' }}</el-descriptions-item>
            <el-descriptions-item label="紧急联系人">{{ studentInfo.emergency_contact || '未设置' }}</el-descriptions-item>
            <el-descriptions-item label="紧急电话">{{ studentInfo.emergency_phone || '未设置' }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
      
      <!-- 宿舍信息 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>宿舍信息</span>
          </template>
          
          <el-descriptions :column="1" border v-loading="loading">
            <el-descriptions-item label="宿舍楼">{{ bedInfo.building_name || '未分配' }}</el-descriptions-item>
            <el-descriptions-item label="房间号">{{ bedInfo.room_number || '未分配' }}</el-descriptions-item>
            <el-descriptions-item label="床位号">{{ bedInfo.bed_number || '未分配' }}</el-descriptions-item>
            <el-descriptions-item label="入住日期">
              {{ bedInfo.start_date ? formatDate(bedInfo.start_date) : '未入住' }}
            </el-descriptions-item>
            <el-descriptions-item label="计划离宿日期">
              {{ bedInfo.end_date ? formatDate(bedInfo.end_date) : '-' }}
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
        
        <el-card style="margin-top: 20px;">
          <template #header>
            <span>修改密码</span>
          </template>
          
          <el-form :model="passwordForm" :rules="passwordRules" ref="passwordFormRef" label-width="100px">
            <el-form-item label="原密码" prop="old_password">
              <el-input v-model="passwordForm.old_password" type="password" show-password />
            </el-form-item>
            
            <el-form-item label="新密码" prop="new_password">
              <el-input v-model="passwordForm.new_password" type="password" show-password />
            </el-form-item>
            
            <el-form-item label="确认密码" prop="confirm_password">
              <el-input v-model="passwordForm.confirm_password" type="password" show-password />
            </el-form-item>
            
            <el-form-item>
              <el-button type="primary" @click="handleChangePassword" :loading="passwordLoading">
                修改密码
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 我的查寝记录 -->
    <el-card style="margin-top: 20px;">
      <template #header>
        <span>最近查寝记录</span>
      </template>
      
      <el-table :data="attendanceRecords" v-loading="recordsLoading" border>
        <el-table-column prop="check_title" label="查寝任务" width="200" />
        <el-table-column prop="check_date" label="查寝日期" width="120" />
        <el-table-column prop="status_display" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">{{ scope.row.status_display }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="note" label="备注" show-overflow-tooltip />
        <el-table-column prop="created_at" label="记录时间" width="160">
          <template #default="scope">
            {{ formatDate(scope.row.created_at) }}
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <!-- 编辑对话框 -->
    <el-dialog v-model="showEditDialog" title="编辑个人信息" width="500px" @close="resetEditForm">
      <el-form :model="editForm" :rules="editRules" ref="editFormRef" label-width="100px">
        <el-form-item label="联系电话" prop="phone">
          <el-input v-model="editForm.phone" placeholder="请输入手机号码" />
        </el-form-item>
        
        <el-form-item label="紧急联系人" prop="emergency_contact">
          <el-input v-model="editForm.emergency_contact" placeholder="如：父亲/母亲" />
        </el-form-item>
        
        <el-form-item label="紧急电话" prop="emergency_phone">
          <el-input v-model="editForm.emergency_phone" placeholder="请输入紧急联系电话" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="handleUpdateInfo" :loading="editLoading">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { studentAPI, attendanceRecordAPI, authAPI } from '@/api'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const loading = ref(false)
const recordsLoading = ref(false)
const editLoading = ref(false)
const passwordLoading = ref(false)
const showEditDialog = ref(false)
const editFormRef = ref(null)
const passwordFormRef = ref(null)

const studentInfo = ref({})
const bedInfo = ref({})
const attendanceRecords = ref([])

const editForm = reactive({
  phone: '',
  emergency_contact: '',
  emergency_phone: ''
})

const passwordForm = reactive({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

const editRules = {
  phone: [
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号码', trigger: 'blur' }
  ],
  emergency_phone: [
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号码', trigger: 'blur' }
  ]
}

const passwordRules = {
  old_password: [
    { required: true, message: '请输入原密码', trigger: 'blur' }
  ],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能小于6位', trigger: 'blur' }
  ],
  confirm_password: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== passwordForm.new_password) {
          callback(new Error('两次密码输入不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

const getStatusType = (status) => {
  const typeMap = {
    present: 'success',
    leave: '',
    absent: 'danger',
    late: 'warning'
  }
  return typeMap[status] || ''
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

const loadStudentInfo = async () => {
  loading.value = true
  try {
    const res = await studentAPI.getMyInfo()
    studentInfo.value = res
    bedInfo.value = res.bed_assignment || {}
    
    // 设置编辑表单初值
    editForm.phone = res.phone || ''
    editForm.emergency_contact = res.emergency_contact || ''
    editForm.emergency_phone = res.emergency_phone || ''
  } catch (error) {
    ElMessage.error('加载个人信息失败')
  } finally {
    loading.value = false
  }
}

const loadAttendanceRecords = async () => {
  recordsLoading.value = true
  try {
    const res = await attendanceRecordAPI.getList({ page_size: 10 })
    attendanceRecords.value = res.results || []
  } catch (error) {
    console.error('加载查寝记录失败:', error)
  } finally {
    recordsLoading.value = false
  }
}

const resetEditForm = () => {
  if (editFormRef.value) {
    editFormRef.value.resetFields()
  }
}

const handleUpdateInfo = async () => {
  if (!editFormRef.value) return
  
  await editFormRef.value.validate(async (valid) => {
    if (valid) {
      editLoading.value = true
      try {
        await studentAPI.updateMyInfo(editForm)
        ElMessage.success('更新成功')
        showEditDialog.value = false
        loadStudentInfo()
      } catch (error) {
        ElMessage.error('更新失败')
      } finally {
        editLoading.value = false
      }
    }
  })
}

const handleChangePassword = async () => {
  if (!passwordFormRef.value) return
  
  await passwordFormRef.value.validate(async (valid) => {
    if (valid) {
      passwordLoading.value = true
      try {
        await authAPI.changePassword(passwordForm)
        ElMessage.success('密码修改成功，请重新登录')
        passwordFormRef.value.resetFields()
        // 3秒后退出登录
        setTimeout(() => {
          userStore.logout()
        }, 3000)
      } catch (error) {
        ElMessage.error('密码修改失败')
      } finally {
        passwordLoading.value = false
      }
    }
  })
}

onMounted(() => {
  loadStudentInfo()
  loadAttendanceRecords()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
