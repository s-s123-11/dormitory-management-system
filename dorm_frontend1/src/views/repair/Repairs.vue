<template>
  <div class="repairs-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>报修管理</span>
          <el-button type="primary" @click="handleAdd" v-if="userStore.userRole === 'student'">
            <el-icon><Plus /></el-icon>
            提交报修
          </el-button>
        </div>
      </template>
      
      <!-- 搜索条件 -->
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable>
            <el-option label="待处理" value="pending" />
            <el-option label="处理中" value="processing" />
            <el-option label="已完成" value="completed" />
            <el-option label="已拒绝" value="rejected" />
          </el-select>
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="loadList">查询</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>
      
      <!-- 数据表格 -->
      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="request_number" label="报修单号" width="180" />
        <el-table-column prop="student_name" label="学生" width="120" v-if="userStore.userRole !== 'student'" />
        <el-table-column prop="room_number" label="房间号" width="100" />
        <el-table-column prop="building_name" label="宿舍楼" width="150" />
        <el-table-column prop="repair_type_display" label="报修类型" width="120" />
        <el-table-column prop="description" label="问题描述" show-overflow-tooltip min-width="200" />
        <el-table-column prop="status_display" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">{{ scope.row.status_display }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="提交时间" width="160">
          <template #default="scope">
            {{ formatDate(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="scope">
            <el-button link type="primary" size="small" @click="handleView(scope.row)">查看</el-button>
            <el-button 
              link 
              type="success" 
              size="small" 
              @click="handleProcess(scope.row)"
              v-if="userStore.hasRole(['admin', 'dorm_manager']) && scope.row.status !== 'completed'"
            >
              处理
            </el-button>
            <el-button 
              link 
              type="warning" 
              size="small" 
              @click="handleRate(scope.row)"
              v-if="userStore.userRole === 'student' && scope.row.status === 'completed' && !scope.row.rating"
            >
              评价
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 分页 -->
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadList"
        @current-change="loadList"
        class="pagination"
      />
    </el-card>
    
    <!-- 新增报修对话框 -->
    <el-dialog v-model="showAddDialog" title="提交报修" width="600px" @close="resetForm">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="报修类型" prop="repair_type">
          <el-select v-model="form.repair_type" placeholder="请选择">
            <el-option label="床铺" value="bed" />
            <el-option label="书桌" value="desk" />
            <el-option label="电灯" value="light" />
            <el-option label="水龙头" value="tap" />
            <el-option label="空调" value="ac" />
            <el-option label="门窗" value="door" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="问题描述" prop="description">
          <el-input v-model="form.description" type="textarea" :rows="4" placeholder="请详细描述问题" />
        </el-form-item>
        
        <el-form-item label="现场照片">
          <el-upload
            action="#"
            list-type="picture-card"
            :auto-upload="false"
            :on-change="handlePhotoChange"
            :limit="3"
          >
            <el-icon><Plus /></el-icon>
          </el-upload>
          <div class="upload-tip">最多上传3张照片</div>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">提交</el-button>
      </template>
    </el-dialog>
    
    <!-- 查看详情对话框 -->
    <el-dialog v-model="showViewDialog" title="报修详情" width="700px">
      <el-descriptions :column="2" border v-if="currentRow">
        <el-descriptions-item label="报修单号">{{ currentRow.request_number }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(currentRow.status)">{{ currentRow.status_display }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="学生">{{ currentRow.student_name }}</el-descriptions-item>
        <el-descriptions-item label="学号">{{ currentRow.student_id }}</el-descriptions-item>
        <el-descriptions-item label="宿舍楼">{{ currentRow.building_name }}</el-descriptions-item>
        <el-descriptions-item label="房间号">{{ currentRow.room_number }}</el-descriptions-item>
        <el-descriptions-item label="报修类型">{{ currentRow.repair_type_display }}</el-descriptions-item>
        <el-descriptions-item label="提交时间">{{ formatDate(currentRow.created_at) }}</el-descriptions-item>
        <el-descriptions-item label="问题描述" :span="2">{{ currentRow.description }}</el-descriptions-item>
        <el-descriptions-item label="处理说明" :span="2" v-if="currentRow.process_note">
          {{ currentRow.process_note }}
        </el-descriptions-item>
        <el-descriptions-item label="处理人" v-if="currentRow.processed_by_name">
          {{ currentRow.processed_by_name }}
        </el-descriptions-item>
        <el-descriptions-item label="完成时间" v-if="currentRow.completed_at">
          {{ formatDate(currentRow.completed_at) }}
        </el-descriptions-item>
        <el-descriptions-item label="满意度" v-if="currentRow.rating">
          <el-rate v-model="currentRow.rating" disabled />
        </el-descriptions-item>
        <el-descriptions-item label="评价建议" :span="2" v-if="currentRow.rating_comment">
          {{ currentRow.rating_comment }}
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
    
    <!-- 处理报修对话框 -->
    <el-dialog v-model="showProcessDialog" title="处理报修" width="500px">
      <el-form :model="processForm" label-width="100px">
        <el-form-item label="处理状态">
          <el-radio-group v-model="processForm.status">
            <el-radio label="processing">处理中</el-radio>
            <el-radio label="completed">已完成</el-radio>
            <el-radio label="rejected">拒绝</el-radio>
          </el-radio-group>
        </el-form-item>
        
        <el-form-item label="处理说明">
          <el-input v-model="processForm.process_note" type="textarea" :rows="4" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showProcessDialog = false">取消</el-button>
        <el-button type="primary" @click="submitProcess">提交</el-button>
      </template>
    </el-dialog>
    
    <!-- 评价对话框 -->
    <el-dialog v-model="showRateDialog" title="评价报修" width="500px">
      <el-form :model="rateForm" label-width="100px">
        <el-form-item label="满意度">
          <el-rate v-model="rateForm.rating" :texts="['1分-不满意', '2分-一般', '3分-满意']" show-text />
        </el-form-item>
        
        <el-form-item label="评价建议">
          <el-input v-model="rateForm.rating_comment" type="textarea" :rows="4" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showRateDialog = false">取消</el-button>
        <el-button type="primary" @click="submitRate">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { repairAPI, studentAPI } from '@/api'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const loading = ref(false)
const submitLoading = ref(false)
const showAddDialog = ref(false)
const showViewDialog = ref(false)
const showProcessDialog = ref(false)
const showRateDialog = ref(false)
const currentRow = ref(null)
const formRef = ref(null)
const myStudentInfo = ref(null)

const searchForm = reactive({
  status: ''
})

const tableData = ref([])
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const form = reactive({
  repair_type: '',
  description: '',
  room: null
})

const processForm = reactive({
  status: 'processing',
  process_note: ''
})

const rateForm = reactive({
  rating: 3,
  rating_comment: ''
})

const rules = {
  repair_type: [{ required: true, message: '请选择报修类型', trigger: 'change' }],
  description: [{ required: true, message: '请输入问题描述', trigger: 'blur' }]
}

const getStatusType = (status) => {
  const typeMap = {
    pending: 'warning',
    processing: '',
    completed: 'success',
    rejected: 'danger'
  }
  return typeMap[status] || ''
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleString('zh-CN')
}

const loadList = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize
    }
    if (searchForm.status) params.status = searchForm.status
    
    const res = await repairAPI.getList(params)
    tableData.value = res.results || []
    pagination.total = res.count || 0
  } catch (error) {
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

const loadMyStudentInfo = async () => {
  if (userStore.userRole === 'student') {
    try {
      myStudentInfo.value = await studentAPI.getMyInfo()
    } catch (error) {
      console.error('获取学生信息失败:', error)
    }
  }
}

const resetSearch = () => {
  searchForm.status = ''
  pagination.page = 1
  loadList()
}

const resetForm = () => {
  if (formRef.value) {
    formRef.value.resetFields()
  }
  form.repair_type = ''
  form.description = ''
}

const handlePhotoChange = (file, fileList) => {
  // TODO: 处理照片上传
  console.log('照片上传:', file)
}

const handleAdd = () => {
  resetForm()
  showAddDialog.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        if (!myStudentInfo.value) {
          ElMessage.error('未获取到学生信息')
          return
        }
        
        // 检查是否有房间信息
        if (!myStudentInfo.value.room_id) {
          ElMessage.error('您还没有分配宿舍，无法提交报修')
          submitLoading.value = false
          return
        }
        
        const submitData = {
          ...form,
          student: myStudentInfo.value.id,
          room: myStudentInfo.value.room_id
        }
        
        console.log('提交报修数据:', submitData)
        
        await repairAPI.create(submitData)
        ElMessage.success('报修提交成功')
        showAddDialog.value = false
        loadList()
      } catch (error) {
        console.error('提交失败:', error)
        ElMessage.error('提交失败')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

const handleView = (row) => {
  currentRow.value = row
  showViewDialog.value = true
}

const handleProcess = (row) => {
  currentRow.value = row
  processForm.status = row.status === 'pending' ? 'processing' : row.status
  processForm.process_note = row.process_note || ''
  showProcessDialog.value = true
}

const submitProcess = async () => {
  try {
    await repairAPI.process(currentRow.value.id, processForm)
    ElMessage.success('处理成功')
    showProcessDialog.value = false
    loadList()
  } catch (error) {
    ElMessage.error('处理失败')
  }
}

const handleRate = (row) => {
  currentRow.value = row
  rateForm.rating = 3
  rateForm.rating_comment = ''
  showRateDialog.value = true
}

const submitRate = async () => {
  try {
    await repairAPI.rate(currentRow.value.id, rateForm)
    ElMessage.success('评价成功')
    showRateDialog.value = false
    loadList()
  } catch (error) {
    ElMessage.error('评价失败')
  }
}

loadList()
loadMyStudentInfo()
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 20px;
}

.pagination {
  margin-top: 20px;
  justify-content: flex-end;
}

.upload-tip {
  font-size: 12px;
  color: #999;
  margin-top: 5px;
}
</style>
