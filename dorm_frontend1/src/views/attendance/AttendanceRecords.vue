<template>
  <div class="attendance-records-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>查寝记录管理</span>
          <el-button type="primary" @click="handleAdd" v-if="userStore.hasRole(['admin', 'dorm_manager'])">
            <el-icon><Plus /></el-icon>
            添加记录
          </el-button>
        </div>
      </template>
      
      <!-- 搜索条件 -->
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable>
            <el-option label="到位" value="present" />
            <el-option label="请假" value="leave" />
            <el-option label="缺勤" value="absent" />
            <el-option label="晚归" value="late" />
          </el-select>
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="loadList">查询</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>
      
      <!-- 数据表格 -->
      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="check_title" label="查寝任务" width="200" />
        <el-table-column prop="check_date" label="查寝日期" width="120" />
        <el-table-column prop="student_name" label="学生姓名" width="120" />
        <el-table-column prop="student_id" label="学号" width="120" />
        <el-table-column prop="class_name" label="班级" width="120" />
        <el-table-column prop="status_display" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">{{ scope.row.status_display }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="note" label="备注" show-overflow-tooltip min-width="150" />
        <el-table-column prop="recorded_by_name" label="记录人" width="120" />
        <el-table-column prop="created_at" label="记录时间" width="160">
          <template #default="scope">
            {{ formatDate(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="scope">
            <el-button link type="primary" size="small" @click="handleEdit(scope.row)" v-if="userStore.hasRole(['admin', 'dorm_manager'])">
              编辑
            </el-button>
            <el-button link type="danger" size="small" @click="handleDelete(scope.row)" v-if="userStore.hasRole(['admin', 'dorm_manager'])">
              删除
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
    
    <!-- 新增/编辑对话框 -->
    <el-dialog
      v-model="showDialog"
      :title="dialogTitle"
      width="600px"
      @close="resetForm"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="查寝任务" prop="attendance_check" v-if="!isEdit">
          <el-select v-model="form.attendance_check" placeholder="请选择">
            <el-option
              v-for="check in checks"
              :key="check.id"
              :label="check.title"
              :value="check.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="学生" prop="student" v-if="!isEdit">
          <el-select v-model="form.student" placeholder="请选择学生" filterable>
            <el-option
              v-for="student in students"
              :key="student.id"
              :label="`${student.username} (${student.student_id})`"
              :value="student.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="状态" prop="status">
          <el-select v-model="form.status" placeholder="请选择">
            <el-option label="到位" value="present" />
            <el-option label="请假" value="leave" />
            <el-option label="缺勤" value="absent" />
            <el-option label="晚归" value="late" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="备注">
          <el-input v-model="form.note" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { attendanceRecordAPI, attendanceCheckAPI, studentAPI } from '@/api'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const loading = ref(false)
const submitLoading = ref(false)
const showDialog = ref(false)
const isEdit = ref(false)
const currentRow = ref(null)
const formRef = ref(null)

const dialogTitle = computed(() => isEdit.value ? '编辑记录' : '添加记录')

const searchForm = reactive({
  status: ''
})

const tableData = ref([])
const checks = ref([])
const students = ref([])
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const form = reactive({
  attendance_check: null,
  student: null,
  status: '',
  note: ''
})

const rules = {
  attendance_check: [{ required: true, message: '请选择查寝任务', trigger: 'change' }],
  student: [{ required: true, message: '请选择学生', trigger: 'change' }],
  status: [{ required: true, message: '请选择状态', trigger: 'change' }]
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
    
    const res = await attendanceRecordAPI.getList(params)
    tableData.value = res.results || []
    pagination.total = res.count || 0
  } catch (error) {
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

const loadChecks = async () => {
  try {
    const res = await attendanceCheckAPI.getList({ page_size: 100 })
    checks.value = res.results || []
  } catch (error) {
    console.error('加载查寝任务列表失败:', error)
  }
}

const loadStudents = async () => {
  try {
    const res = await studentAPI.getList({ page_size: 1000 })
    students.value = res.results || []
  } catch (error) {
    console.error('加载学生列表失败:', error)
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
  form.attendance_check = null
  form.student = null
  form.status = ''
  form.note = ''
  currentRow.value = null
}

const handleAdd = () => {
  isEdit.value = false
  resetForm()
  showDialog.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  currentRow.value = row
  form.attendance_check = row.attendance_check
  form.student = row.student
  form.status = row.status
  form.note = row.note || ''
  showDialog.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        if (isEdit.value) {
          await attendanceRecordAPI.update(currentRow.value.id, {
            attendance_check: currentRow.value.attendance_check,
            student: currentRow.value.student,
            status: form.status,
            note: form.note
          })
          ElMessage.success('更新成功')
        } else {
          await attendanceRecordAPI.create(form)
          ElMessage.success('创建成功')
        }
        showDialog.value = false
        loadList()
      } catch (error) {
        ElMessage.error(isEdit.value ? '更新失败' : '创建失败')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除该记录吗？此操作不可恢复！', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await attendanceRecordAPI.delete(row.id)
      ElMessage.success('删除成功')
      loadList()
    } catch (error) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

onMounted(() => {
  loadList()
  if (userStore.hasRole(['admin', 'dorm_manager'])) {
    loadChecks()
    loadStudents()
  }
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
