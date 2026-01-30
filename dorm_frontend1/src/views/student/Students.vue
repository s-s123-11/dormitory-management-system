<template>
  <div class="students-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>学生管理</span>
          <div>
            <el-button type="primary" @click="handleAdd" v-if="userStore.hasRole(['admin'])">
              <el-icon><Plus /></el-icon>
              新增学生
            </el-button>
            <el-dropdown v-if="userStore.hasRole(['admin'])" style="margin-left: 10px;">
              <el-button type="success">
                批量操作<el-icon class="el-icon--right"><arrow-down /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item @click="handleImportTemplate">
                    <el-icon><Download /></el-icon>
                    下载导入模板
                  </el-dropdown-item>
                  <el-dropdown-item @click="showImportDialog = true">
                    <el-icon><Upload /></el-icon>
                    批量导入学生
                  </el-dropdown-item>
                  <el-dropdown-item @click="handleBatchExport" v-if="selectedRows.length > 0">
                    <el-icon><Download /></el-icon>
                    批量导出选中项 ({{ selectedRows.length }})
                  </el-dropdown-item>
                  <el-dropdown-item @click="showExportDialog = true">
                    <el-icon><Download /></el-icon>
                    批量导出全部
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </div>
      </template>
      
      <!-- 搜索条件 -->
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="班级" v-if="userStore.hasRole(['admin', 'dorm_manager'])">
          <el-select v-model="searchForm.class_id" placeholder="请选择" clearable>
            <el-option
              v-for="cls in classes"
              :key="cls.id"
              :label="cls.name"
              :value="cls.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="关键词">
          <el-input v-model="searchForm.search" placeholder="学号/姓名" clearable />
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="loadList">查询</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>
      
      <!-- 数据表格 -->
      <el-table :data="tableData" v-loading="loading" border @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="55" />
        <el-table-column prop="student_id" label="学号" width="120" />
        <el-table-column prop="username" label="姓名" width="120" />
        <el-table-column prop="gender_display" label="性别" width="80" />
        <el-table-column prop="grade_name" label="年级" width="120" />
        <el-table-column prop="class_name" label="班级" width="120" />
        <el-table-column prop="phone" label="联系电话" width="130" />
        <el-table-column prop="email" label="邮箱" width="180" show-overflow-tooltip />
        <el-table-column prop="emergency_contact" label="紧急联系人" width="120" />
        <el-table-column prop="emergency_phone" label="紧急联系电话" width="130" />
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="scope">
            <el-button link type="primary" size="small" @click="handleView(scope.row)">查看</el-button>
            <el-button link type="primary" size="small" @click="handleEdit(scope.row)" v-if="userStore.hasRole(['admin'])">
              编辑
            </el-button>
            <el-button link type="primary" size="small" @click="handleExportSingle(scope.row)" v-if="userStore.hasRole(['admin'])">
              导出
            </el-button>
            <el-button link type="danger" size="small" @click="handleDelete(scope.row)" v-if="userStore.hasRole(['admin'])">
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
    
    <!-- 查看详情对话框 -->
    <el-dialog v-model="showViewDialog" title="学生详情" width="700px">
      <el-descriptions :column="2" border v-if="currentRow">
        <el-descriptions-item label="学号">{{ currentRow.student_id }}</el-descriptions-item>
        <el-descriptions-item label="姓名">{{ currentRow.username }}</el-descriptions-item>
        <el-descriptions-item label="性别">{{ currentRow.gender_display }}</el-descriptions-item>
        <el-descriptions-item label="班级">{{ currentRow.class_name }}</el-descriptions-item>
        <el-descriptions-item label="年级">{{ currentRow.grade_name }}</el-descriptions-item>
        <el-descriptions-item label="联系电话">{{ currentRow.phone }}</el-descriptions-item>
        <el-descriptions-item label="邮箱" :span="2">{{ currentRow.email }}</el-descriptions-item>
        <el-descriptions-item label="紧急联系人">{{ currentRow.emergency_contact }}</el-descriptions-item>
        <el-descriptions-item label="紧急联系电话">{{ currentRow.emergency_phone }}</el-descriptions-item>
        <el-descriptions-item label="创建时间" :span="2">{{ formatDate(currentRow.created_at) }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
    
    <!-- 新增/编辑对话框 -->
    <el-dialog
      v-model="showDialog"
      :title="dialogTitle"
      width="600px"
      @close="resetForm"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="120px">
        <el-form-item label="学号" prop="student_id">
          <el-input v-model="form.student_id" :disabled="isEdit" />
        </el-form-item>
        
        <el-form-item label="用户名" prop="username" v-if="!isEdit">
          <el-input v-model="form.username" />
        </el-form-item>
        
        <el-form-item label="密码" prop="password" v-if="!isEdit">
          <el-input v-model="form.password" type="password" show-password />
        </el-form-item>
        
        <el-form-item label="性别" prop="gender">
          <el-radio-group v-model="form.gender">
            <el-radio label="M">男</el-radio>
            <el-radio label="F">女</el-radio>
          </el-radio-group>
        </el-form-item>
        
        <el-form-item label="班级" prop="class_info">
          <el-select v-model="form.class_info" placeholder="请选择班级">
            <el-option
              v-for="cls in classes"
              :key="cls.id"
              :label="cls.name"
              :value="cls.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="form.email" :disabled="isEdit" />
        </el-form-item>
        
        <el-form-item label="联系电话" prop="phone">
          <el-input v-model="form.phone" :disabled="isEdit" />
        </el-form-item>
        
        <el-form-item label="紧急联系人">
          <el-input v-model="form.emergency_contact" />
        </el-form-item>
        
        <el-form-item label="紧急联系电话">
          <el-input v-model="form.emergency_phone" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <!-- 导入学生对话框 -->
    <el-dialog v-model="showImportDialog" title="批量导入学生" width="500px">
      <el-upload
        ref="uploadRef"
        :auto-upload="false"
        :show-file-list="true"
        :limit="1"
        accept=".xlsx,.xls"
        :on-change="handleFileChange"
        :on-remove="handleFileRemove"
      >
        <template #trigger>
          <el-button type="primary">选择文件</el-button>
        </template>
        <el-button class="ml-3" type="success" @click="submitImport" :loading="importLoading">开始导入</el-button>
        <template #tip>
          <div class="el-upload__tip">
            请先下载导入模板，按格式填写后上传。支持Excel文件（.xlsx, .xls）
          </div>
        </template>
      </el-upload>
      
      <div v-if="importResult" class="import-result" style="margin-top: 20px;">
        <el-alert
          :title="importResult.message"
          :type="importResult.errors ? 'warning' : 'success'"
          :closable="false"
        />
        <div v-if="importResult.errors" style="margin-top: 10px;">
          <h4>错误详情：</h4>
          <ul style="max-height: 200px; overflow-y: auto; padding-left: 20px;">
            <li v-for="(error, index) in importResult.errors" :key="index" style="color: #f56c6c;">
              {{ error }}
            </li>
          </ul>
        </div>
      </div>
    </el-dialog>
    
    <!-- 导出学生对话框 -->
    <el-dialog v-model="showExportDialog" title="批量导出学生" width="600px">
      <el-form :model="exportForm" label-width="120px">
        <el-form-item label="导出字段">
          <el-checkbox-group v-model="exportForm.selectedFields" style="width: 100%;">
            <el-row>
              <el-col :span="12" v-for="field in exportableFields" :key="field.value">
                <el-checkbox :label="field.value">{{ field.label }}</el-checkbox>
              </el-col>
            </el-row>
          </el-checkbox-group>
        </el-form-item>
        
        <el-form-item label="筛选条件">
          <el-select v-model="exportForm.classId" placeholder="选择班级" clearable style="width: 100%;">
            <el-option
              v-for="cls in classes"
              :key="cls.id"
              :label="cls.name"
              :value="cls.id"
            />
          </el-select>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showExportDialog = false">取消</el-button>
        <el-button type="primary" @click="submitExport" :loading="exportLoading">导出</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { studentAPI, classAPI } from '@/api'
import { useUserStore } from '@/stores/user'
import { Plus, Download, Upload, ArrowDown } from '@element-plus/icons-vue'

const userStore = useUserStore()
const loading = ref(false)
const submitLoading = ref(false)
const exportLoading = ref(false)
const showDialog = ref(false)
const showViewDialog = ref(false)
const showImportDialog = ref(false)
const showExportDialog = ref(false)
const importLoading = ref(false)
const isEdit = ref(false)
const currentRow = ref(null)
const formRef = ref(null)
const uploadRef = ref(null)

// 添加多选相关的响应式变量
const selectedRows = ref([])

const dialogTitle = computed(() => isEdit.value ? '编辑学生' : '新增学生')

const searchForm = reactive({
  class_id: null,
  search: ''
})

const tableData = ref([])
const classes = ref([])
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const form = reactive({
  student_id: '',
  username: '',
  password: '',
  gender: 'M',
  class_info: null,
  email: '',
  phone: '',
  emergency_contact: '',
  emergency_phone: ''
})

// 导出相关
const exportForm = reactive({
  selectedFields: [
    'student_id', 'username', 'first_name', 'email', 'phone', 
    'gender', 'class_name', 'grade_name', 'emergency_contact', 
    'emergency_phone', 'created_at'
  ],
  classId: null
})

const exportableFields = [
  { label: '学号', value: 'student_id' },
  { label: '用户名', value: 'username' },
  { label: '姓名', value: 'first_name' },
  { label: '邮箱', value: 'email' },
  { label: '联系电话', value: 'phone' },
  { label: '性别', value: 'gender' },
  { label: '班级名称', value: 'class_name' },
  { label: '年级名称', value: 'grade_name' },
  { label: '紧急联系人', value: 'emergency_contact' },
  { label: '紧急联系电话', value: 'emergency_phone' },
  { label: '创建时间', value: 'created_at' },
  { label: '身份证号', value: 'id_card' },
  { label: '账号状态', value: 'is_active' }
]

const rules = {
  student_id: [{ required: true, message: '请输入学号', trigger: 'blur' }],
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 8, message: '密码长度不能少于8位', trigger: 'blur' }
  ],
  gender: [{ required: true, message: '请选择性别', trigger: 'change' }],
  class_info: [{ required: true, message: '请选择班级', trigger: 'change' }]
}

const importResult = ref(null)
const selectedFile = ref(null)

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleString('zh-CN')
}

const handleSelectionChange = (selection) => {
  selectedRows.value = selection
}

const handleBatchExport = async () => {
  if (selectedRows.value.length === 0) {
    ElMessage.warning('请先选择要导出的学生')
    return
  }
  
  try {
    // 获取选中学生的ID列表
    const studentIds = selectedRows.value.map(row => row.id)
    
    // 构建查询参数
    const params = {
      student_ids: studentIds.join(','),
      fields: exportForm.selectedFields.join(',')
    }
    
    const response = await studentAPI.batchExport(params)
    // 创建下载链接
    const blob = new Blob([response.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = '学生信息_选中项.xlsx'
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    window.URL.revokeObjectURL(url)
  } catch (error) {
    console.error('导出失败:', error)
    ElMessage.error('导出失败')
  }
}

const loadList = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize
    }
    if (searchForm.class_id) params.class_id = searchForm.class_id
    if (searchForm.search) params.search = searchForm.search
    
    const res = await studentAPI.getList(params)
    tableData.value = res.results || []
    pagination.total = res.count || 0
  } catch (error) {
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

const loadClasses = async () => {
  try {
    const res = await classAPI.getList({ page_size: 1000 })
    classes.value = res.results || []
  } catch (error) {
    console.error('加载班级列表失败:', error)
  }
}

const resetSearch = () => {
  searchForm.class_id = null
  searchForm.search = ''
  pagination.page = 1
  loadList()
}

const resetForm = () => {
  if (formRef.value) {
    formRef.value.resetFields()
  }
  Object.assign(form, {
    student_id: '',
    username: '',
    password: '',
    gender: 'M',
    class_info: null,
    email: '',
    phone: '',
    emergency_contact: '',
    emergency_phone: ''
  })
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
  Object.assign(form, {
    student_id: row.student_id,
    gender: row.gender,
    class_info: row.class_info,
    email: row.email || '',
    phone: row.phone || '',
    emergency_contact: row.emergency_contact || '',
    emergency_phone: row.emergency_phone || ''
  })
  showDialog.value = true
}

const handleView = (row) => {
  currentRow.value = row
  showViewDialog.value = true
}

const handleExportSingle = async (row) => {
  try {
    // 构建查询参数
    const params = {
      fields: exportForm.selectedFields.join(',')
    }
    
    const response = await studentAPI.exportStudentInfo(row.id, params)
    // 创建下载链接
    const blob = new Blob([response.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${row.username}信息.xlsx`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    window.URL.revokeObjectURL(url)
  } catch (error) {
    console.error('导出失败:', error)
    ElMessage.error('导出失败')
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        if (isEdit.value) {
          // 编辑模式：只提交允许修改的字段
          const data = {
            gender: form.gender,
            class_info: form.class_info,
            emergency_contact: form.emergency_contact,
            emergency_phone: form.emergency_phone
          }
          await studentAPI.update(currentRow.value.id, data)
          ElMessage.success('更新成功')
        } else {
          // 新增模式
          await studentAPI.create(form)
          ElMessage.success('创建成功')
        }
        showDialog.value = false
        loadList()
      } catch (error) {
        console.error('提交失败:', error)
        ElMessage.error(isEdit.value ? '更新失败' : '创建失败')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除该学生吗？此操作不可恢复！', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await studentAPI.delete(row.id)
      ElMessage.success('删除成功')
      loadList()
    } catch (error) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

const handleImportTemplate = async () => {
  try {
    const response = await studentAPI.exportTemplate()
    // 创建下载链接
    const blob = new Blob([response.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = '学生信息导入模板.xlsx'
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    window.URL.revokeObjectURL(url)
  } catch (error) {
    ElMessage.error('下载模板失败')
  }
}

const handleExport = async () => {
  try {
    // 获取筛选参数
    const params = {}
    if (searchForm.class_id) params.class_id = searchForm.class_id
    if (exportForm.selectedFields && exportForm.selectedFields.length > 0) {
      params.fields = exportForm.selectedFields.join(',')
    }
    
    const response = await studentAPI.batchExport(params)
    // 创建下载链接
    const blob = new Blob([response.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = '学生信息.xlsx'
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    window.URL.revokeObjectURL(url)
  } catch (error) {
    console.error('导出失败:', error)
    ElMessage.error('导出失败')
  }
}

const handleFileChange = (file) => {
  selectedFile.value = file.raw
  importResult.value = null
}

const handleFileRemove = () => {
  selectedFile.value = null
  importResult.value = null
}

const submitImport = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请选择文件')
    return
  }
  
  importLoading.value = true
  try {
    const formData = new FormData()
    formData.append('file', selectedFile.value)
    
    const response = await studentAPI.batchImport(formData)
    importResult.value = response.data
    
    if (!response.data.errors) {
      // 导入成功，刷新列表
      loadList()
      ElMessage.success(response.data.message)
      // 关闭对话框
      setTimeout(() => {
        showImportDialog.value = false
        selectedFile.value = null
        importResult.value = null
      }, 1500)
    } else {
      ElMessage.warning('部分数据导入失败，请查看详细信息')
    }
  } catch (error) {
    ElMessage.error('导入失败')
  } finally {
    importLoading.value = false
  }
}

const submitExport = async () => {
  exportLoading.value = true
  try {
    const params = {}
    if (exportForm.classId) params.class_id = exportForm.classId
    if (exportForm.selectedFields && exportForm.selectedFields.length > 0) {
      params.fields = exportForm.selectedFields.join(',')
    }
    
    const response = await studentAPI.batchExport(params)
    // 创建下载链接
    const blob = new Blob([response.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = '学生信息.xlsx'
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    window.URL.revokeObjectURL(url)
    
    showExportDialog.value = false
  } catch (error) {
    console.error('导出失败:', error)
    ElMessage.error('导出失败')
  } finally {
    exportLoading.value = false
  }
}

onMounted(() => {
  loadList()
  loadClasses()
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