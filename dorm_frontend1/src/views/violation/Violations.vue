<template>
  <div class="violations-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>违规管理</span>
          <el-button type="primary" @click="handleAdd" v-if="userStore.hasRole(['admin', 'dorm_manager'])">
            <el-icon><Plus /></el-icon>
            添加违规
          </el-button>
        </div>
      </template>
      
      <!-- 搜索条件 -->
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="违规类型">
          <el-select v-model="searchForm.violation_type" placeholder="请选择" clearable>
            <el-option label="晚归" value="late_return" />
            <el-option label="未归" value="no_return" />
            <el-option label="喂养宠物" value="pet" />
            <el-option label="使用违禁电器" value="electric" />
            <el-option label="室内吸烟" value="smoking" />
            <el-option label="酒后闹事" value="drunk" />
            <el-option label="打架斗殴" value="fight" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="处理状态">
          <el-select v-model="searchForm.process_status" placeholder="请选择" clearable>
            <el-option label="待处理" value="pending" />
            <el-option label="处理中" value="processing" />
            <el-option label="已处理" value="resolved" />
          </el-select>
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="loadList">查询</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>
      
      <!-- 数据表格 -->
      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="student_name" label="学生姓名" width="120" />
        <el-table-column prop="student_id" label="学号" width="120" />
        <el-table-column prop="class_name" label="班级" width="120" />
        <el-table-column prop="violation_type_display" label="违规类型" width="120">
          <template #default="scope">
            <el-tag :type="getViolationTypeTag(scope.row.violation_type)">
              {{ scope.row.violation_type_display }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="violation_date" label="违规日期" width="120" />
        <el-table-column prop="description" label="违规描述" min-width="200" show-overflow-tooltip />
        <el-table-column prop="punishment" label="处罚措施" min-width="150" show-overflow-tooltip />
        <el-table-column prop="process_status_display" label="处理状态" width="100">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.process_status)">{{ scope.row.process_status_display }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="recorded_by_name" label="记录人" width="120" />
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="scope">
            <el-button link type="success" size="small" @click="handleProcess(scope.row)" 
              v-if="scope.row.process_status !== 'resolved' && userStore.hasRole(['admin', 'dorm_manager'])">
              处理
            </el-button>
            <el-button link type="primary" size="small" @click="handleEdit(scope.row)" 
              v-if="userStore.hasRole(['admin', 'dorm_manager'])">
              编辑
            </el-button>
            <el-button link type="danger" size="small" @click="handleDelete(scope.row)" 
              v-if="userStore.hasRole(['admin', 'dorm_manager'])">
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
        <el-form-item label="学生" prop="student" v-if="!isEdit">
          <el-select v-model="form.student" placeholder="请选择" filterable>
            <el-option
              v-for="student in students"
              :key="student.id"
              :label="`${student.username} (${student.student_id})`"
              :value="student.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="违规类型" prop="violation_type">
          <el-select v-model="form.violation_type" placeholder="请选择">
            <el-option label="晚归" value="late_return" />
            <el-option label="未归" value="no_return" />
            <el-option label="喂养宠物" value="pet" />
            <el-option label="使用违禁电器" value="electric" />
            <el-option label="室内吸烟" value="smoking" />
            <el-option label="酒后闹事" value="drunk" />
            <el-option label="打架斗殴" value="fight" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="违规日期" prop="violation_date">
          <el-date-picker
            v-model="form.violation_date"
            type="date"
            placeholder="选择日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        
        <el-form-item label="违规描述" prop="description">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>
        
        <el-form-item label="处罚措施">
          <el-input v-model="form.punishment" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <!-- 处理对话框 -->
    <el-dialog v-model="showProcessDialog" title="处理违规" width="500px" @close="resetProcessForm">
      <el-form :model="processForm" :rules="processRules" ref="processFormRef" label-width="100px">
        <el-form-item label="处理状态" prop="process_status">
          <el-select v-model="processForm.process_status" placeholder="请选择">
            <el-option label="处理中" value="processing" />
            <el-option label="已处理" value="resolved" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="处罚措施" prop="punishment">
          <el-input v-model="processForm.punishment" type="textarea" :rows="3" placeholder="请输入处罚措施" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showProcessDialog = false">取消</el-button>
        <el-button type="primary" @click="submitProcess" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { violationRecordAPI, studentAPI } from '@/api'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const loading = ref(false)
const submitLoading = ref(false)
const showDialog = ref(false)
const showProcessDialog = ref(false)
const isEdit = ref(false)
const currentRow = ref(null)
const formRef = ref(null)
const processFormRef = ref(null)

const dialogTitle = computed(() => isEdit.value ? '编辑违规' : '添加违规')

const searchForm = reactive({
  violation_type: '',
  process_status: ''
})

const tableData = ref([])
const students = ref([])
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const form = reactive({
  student: null,
  violation_type: '',
  violation_date: '',
  description: '',
  punishment: ''
})

const processForm = reactive({
  process_status: '',
  punishment: ''
})

const rules = {
  student: [{ required: true, message: '请选择学生', trigger: 'change' }],
  violation_type: [{ required: true, message: '请选择违规类型', trigger: 'change' }],
  violation_date: [{ required: true, message: '请选择违规日期', trigger: 'change' }],
  description: [{ required: true, message: '请输入违规描述', trigger: 'blur' }]
}

const processRules = {
  process_status: [{ required: true, message: '请选择处理状态', trigger: 'change' }],
  punishment: [{ required: true, message: '请输入处罚措施', trigger: 'blur' }]
}

const getViolationTypeTag = (type) => {
  const typeMap = {
    late_return: 'warning',
    no_return: 'danger',
    pet: '',
    electric: 'danger',
    smoking: 'danger',
    drunk: 'danger',
    fight: 'danger',
    other: ''
  }
  return typeMap[type] || ''
}

const getStatusType = (status) => {
  const typeMap = {
    pending: 'warning',
    processing: '',
    resolved: 'success'
  }
  return typeMap[status] || ''
}

const loadList = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize
    }
    if (searchForm.violation_type) params.violation_type = searchForm.violation_type
    if (searchForm.process_status) params.process_status = searchForm.process_status
    
    const res = await violationRecordAPI.getList(params)
    tableData.value = res.results || []
    pagination.total = res.count || 0
  } catch (error) {
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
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
  searchForm.violation_type = ''
  searchForm.process_status = ''
  pagination.page = 1
  loadList()
}

const resetForm = () => {
  if (formRef.value) {
    formRef.value.resetFields()
  }
  form.student = null
  form.violation_type = ''
  form.violation_date = ''
  form.description = ''
  form.punishment = ''
  currentRow.value = null
}

const resetProcessForm = () => {
  if (processFormRef.value) {
    processFormRef.value.resetFields()
  }
  processForm.process_status = ''
  processForm.punishment = ''
}

const handleAdd = () => {
  isEdit.value = false
  resetForm()
  showDialog.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  currentRow.value = row
  form.student = row.student  // 保留学生信息
  form.violation_type = row.violation_type
  form.violation_date = row.violation_date
  form.description = row.description
  form.punishment = row.punishment || ''
  showDialog.value = true
}

const handleProcess = (row) => {
  currentRow.value = row
  processForm.process_status = 'processing'
  processForm.punishment = row.punishment || ''
  showProcessDialog.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        if (isEdit.value) {
          await violationRecordAPI.update(currentRow.value.id, {
            student: currentRow.value.student,  // 保留原始学生信息
            violation_type: form.violation_type,
            violation_date: form.violation_date,
            description: form.description,
            punishment: form.punishment
          })
          ElMessage.success('更新成功')
        } else {
          await violationRecordAPI.create(form)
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

const submitProcess = async () => {
  if (!processFormRef.value) return
  
  await processFormRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        await violationRecordAPI.process(currentRow.value.id, processForm)
        ElMessage.success('处理成功')
        showProcessDialog.value = false
        loadList()
      } catch (error) {
        ElMessage.error('处理失败')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除该违规记录吗？此操作不可恢复！', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await violationRecordAPI.delete(row.id)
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
