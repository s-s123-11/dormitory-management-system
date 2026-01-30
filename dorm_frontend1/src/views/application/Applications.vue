<template>
  <div class="applications-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>住宿申请管理</span>
          <el-button type="primary" @click="handleAdd" v-if="userStore.hasRole(['student'])">
            <el-icon><Plus /></el-icon>
            提交申请
          </el-button>
        </div>
      </template>
      
      <!-- 搜索条件 -->
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="申请类型">
          <el-select v-model="searchForm.application_type" placeholder="请选择" clearable>
            <el-option label="换宿申请" value="room_change" />
            <el-option label="退宿申请" value="withdrawal" />
            <el-option label="夜间外出请假" value="night_out" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="审核状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable>
            <el-option label="待审核" value="pending" />
            <el-option label="已通过" value="approved" />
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
        <el-table-column prop="student_name" label="申请人" width="120" />
        <el-table-column prop="student_id" label="学号" width="120" />
        <el-table-column prop="class_name" label="班级" width="120" />
        <el-table-column prop="application_type_display" label="申请类型" width="120">
          <template #default="scope">
            <el-tag :type="getTypeTag(scope.row.application_type)">{{ scope.row.application_type_display }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="reason" label="申请理由" min-width="200" show-overflow-tooltip />
        <el-table-column prop="status_display" label="审核状态" width="100">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">{{ scope.row.status_display }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="reviewed_by_name" label="审核人" width="120" />
        <el-table-column prop="created_at" label="申请时间" width="160">
          <template #default="scope">
            {{ formatDate(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="240" fixed="right">
          <template #default="scope">
            <el-button link type="primary" size="small" @click="handleView(scope.row)">查看</el-button>
            <el-button link type="success" size="small" @click="handleReview(scope.row, 'approved')" 
              v-if="scope.row.status === 'pending' && userStore.hasRole(['admin', 'teacher'])">
              通过
            </el-button>
            <el-button link type="danger" size="small" @click="handleReview(scope.row, 'rejected')" 
              v-if="scope.row.status === 'pending' && userStore.hasRole(['admin', 'teacher'])">
              拒绝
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
    
    <!-- 提交申请对话框 -->
    <el-dialog v-model="showDialog" title="提交住宿申请" width="600px" @close="resetForm">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="申请类型" prop="application_type">
          <el-select v-model="form.application_type" placeholder="请选择">
            <el-option label="换宿申请" value="room_change" />
            <el-option label="退宿申请" value="withdrawal" />
            <el-option label="夜间外出请假" value="night_out" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="申请理由" prop="reason">
          <el-input v-model="form.reason" type="textarea" :rows="4" placeholder="请详细描述申请理由" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">提交</el-button>
      </template>
    </el-dialog>
    
    <!-- 详情对话框 -->
    <el-dialog v-model="showViewDialog" title="申请详情" width="700px">
      <el-descriptions :column="2" border v-if="currentRow">
        <el-descriptions-item label="申请人">{{ currentRow.student_name }}</el-descriptions-item>
        <el-descriptions-item label="学号">{{ currentRow.student_id }}</el-descriptions-item>
        <el-descriptions-item label="班级">{{ currentRow.class_name }}</el-descriptions-item>
        <el-descriptions-item label="申请类型">{{ currentRow.application_type_display }}</el-descriptions-item>
        <el-descriptions-item label="申请时间" :span="2">{{ formatDate(currentRow.created_at) }}</el-descriptions-item>
        <el-descriptions-item label="申请理由" :span="2">{{ currentRow.reason }}</el-descriptions-item>
        <el-descriptions-item label="审核状态">{{ currentRow.status_display }}</el-descriptions-item>
        <el-descriptions-item label="审核人">{{ currentRow.reviewed_by_name || '未审核' }}</el-descriptions-item>
        <el-descriptions-item label="审核时间" :span="2">
          {{ currentRow.reviewed_at ? formatDate(currentRow.reviewed_at) : '未审核' }}
        </el-descriptions-item>
        <el-descriptions-item label="审核意见" :span="2">
          {{ currentRow.review_comment || '无' }}
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
    
    <!-- 审核对话框 -->
    <el-dialog v-model="showReviewDialog" title="审核申请" width="500px" @close="resetReviewForm">
      <el-form :model="reviewForm" ref="reviewFormRef" label-width="100px">
        <el-form-item label="审核结果">
          <el-tag :type="reviewForm.status === 'approved' ? 'success' : 'danger'">
            {{ reviewForm.status === 'approved' ? '通过' : '拒绝' }}
          </el-tag>
        </el-form-item>
        
        <el-form-item label="审核意见">
          <el-input v-model="reviewForm.review_comment" type="textarea" :rows="3" placeholder="请输入审核意见" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showReviewDialog = false">取消</el-button>
        <el-button type="primary" @click="submitReview" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { applicationAPI, studentAPI } from '@/api'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const loading = ref(false)
const submitLoading = ref(false)
const showDialog = ref(false)
const showViewDialog = ref(false)
const showReviewDialog = ref(false)
const currentRow = ref(null)
const formRef = ref(null)
const reviewFormRef = ref(null)

const searchForm = reactive({
  application_type: '',
  status: ''
})

const tableData = ref([])
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const form = reactive({
  application_type: '',
  reason: ''
})

const reviewForm = reactive({
  status: '',
  review_comment: ''
})

const rules = {
  application_type: [{ required: true, message: '请选择申请类型', trigger: 'change' }],
  reason: [{ required: true, message: '请输入申请理由', trigger: 'blur' }]
}

const getTypeTag = (type) => {
  const typeMap = {
    check_in: 'success',
    transfer: '',
    check_out: 'warning'
  }
  return typeMap[type] || ''
}

const getStatusType = (status) => {
  const typeMap = {
    pending: 'warning',
    approved: 'success',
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
    if (searchForm.application_type) params.application_type = searchForm.application_type
    if (searchForm.status) params.status = searchForm.status
    
    const res = await applicationAPI.getList(params)
    tableData.value = res.results || []
    pagination.total = res.count || 0
  } catch (error) {
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

const resetSearch = () => {
  searchForm.application_type = ''
  searchForm.status = ''
  pagination.page = 1
  loadList()
}

const resetForm = () => {
  if (formRef.value) {
    formRef.value.resetFields()
  }
  form.application_type = ''
  form.reason = ''
}

const resetReviewForm = () => {
  reviewForm.status = ''
  reviewForm.review_comment = ''
}

const handleAdd = () => {
  resetForm()
  showDialog.value = true
}

const handleView = (row) => {
  currentRow.value = row
  showViewDialog.value = true
}

const handleReview = (row, status) => {
  currentRow.value = row
  reviewForm.status = status
  reviewForm.review_comment = ''
  showReviewDialog.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        // 获取当前用户的学生信息
        const studentInfo = await studentAPI.getMyInfo()
        const submitData = {
          ...form,
          student: studentInfo.id
        }
        
        await applicationAPI.create(submitData)
        ElMessage.success('申请提交成功')
        showDialog.value = false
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

const submitReview = async () => {
  submitLoading.value = true
  try {
    await applicationAPI.review(currentRow.value.id, reviewForm)
    ElMessage.success('审核成功')
    showReviewDialog.value = false
    loadList()
  } catch (error) {
    ElMessage.error('审核失败')
  } finally {
    submitLoading.value = false
  }
}

onMounted(() => {
  loadList()
})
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
</style>
