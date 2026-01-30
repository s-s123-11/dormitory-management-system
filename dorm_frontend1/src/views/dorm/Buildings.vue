<template>
  <div class="buildings-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>宿舍楼管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增宿舍楼
          </el-button>
        </div>
      </template>
      
      <!-- 搜索条件 -->
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="性别限制">
          <el-select v-model="searchForm.gender" placeholder="请选择" clearable>
            <el-option label="男生宿舍" value="M" />
            <el-option label="女生宿舍" value="F" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="所属年级">
          <el-select v-model="searchForm.grade_id" placeholder="请选择" clearable>
            <el-option
              v-for="grade in grades"
              :key="grade.id"
              :label="grade.name"
              :value="grade.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="关键词">
          <el-input v-model="searchForm.search" placeholder="楼名/楼号" clearable />
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="loadList">查询</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>
      
      <!-- 数据表格 -->
      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="name" label="楼名" width="200" />
        <el-table-column prop="code" label="楼号" width="120" />
        <el-table-column prop="gender_display" label="性别限制" width="120">
          <template #default="scope">
            <el-tag :type="scope.row.gender === 'M' ? '' : 'danger'">
              {{ scope.row.gender_display }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="floor_count" label="楼层数" width="100" />
        <el-table-column prop="room_count" label="房间数" width="100" />
        <el-table-column prop="grade_name" label="所属年级" width="150" />
        <el-table-column prop="manager_name" label="管理员" width="120" />
        <el-table-column prop="description" label="描述" show-overflow-tooltip min-width="200" />
        <el-table-column prop="created_at" label="创建时间" width="160">
          <template #default="scope">
            {{ formatDate(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="scope">
            <el-button link type="primary" size="small" @click="handleEdit(scope.row)">编辑</el-button>
            <el-button link type="danger" size="small" @click="handleDelete(scope.row)">删除</el-button>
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
        <el-form-item label="楼名" prop="name">
          <el-input v-model="form.name" placeholder="如：1号男生宿舍楼" />
        </el-form-item>
        
        <el-form-item label="楼号" prop="code">
          <el-input v-model="form.code" placeholder="如：B1" :disabled="isEdit" />
        </el-form-item>
        
        <el-form-item label="性别限制" prop="gender">
          <el-radio-group v-model="form.gender">
            <el-radio label="M">男生宿舍</el-radio>
            <el-radio label="F">女生宿舍</el-radio>
          </el-radio-group>
        </el-form-item>
        
        <el-form-item label="楼层数" prop="floor_count">
          <el-input-number v-model="form.floor_count" :min="1" :max="30" />
        </el-form-item>
        
        <el-form-item label="所属年级" prop="grade">
          <el-select v-model="form.grade" placeholder="请选择所属年级" clearable filterable>
            <el-option
              v-for="grade in grades"
              :key="grade.id"
              :label="grade.name"
              :value="grade.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="管理员" prop="manager">
          <el-select v-model="form.manager" placeholder="请选择管理员" clearable filterable>
            <el-option
              v-for="manager in managers"
              :key="manager.id"
              :label="manager.username"
              :value="manager.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" />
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
import { buildingAPI, userAPI, gradeAPI } from '@/api'

const loading = ref(false)
const submitLoading = ref(false)
const showDialog = ref(false)
const isEdit = ref(false)
const currentRow = ref(null)
const formRef = ref(null)

const dialogTitle = computed(() => isEdit.value ? '编辑宿舍楼' : '新增宿舍楼')

const searchForm = reactive({
  gender: '',
  grade_id: null,
  search: ''
})

const tableData = ref([])
const managers = ref([])
const grades = ref([])
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const form = reactive({
  name: '',
  code: '',
  gender: 'M',
  grade: null,
  floor_count: 6,
  manager: null,
  description: ''
})

const rules = {
  name: [{ required: true, message: '请输入楼名', trigger: 'blur' }],
  code: [{ required: true, message: '请输入楼号', trigger: 'blur' }],
  gender: [{ required: true, message: '请选择性别限制', trigger: 'change' }],
  floor_count: [{ required: true, message: '请输入楼层数', trigger: 'blur' }]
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
    if (searchForm.gender) params.gender = searchForm.gender
    if (searchForm.grade_id) params.grade_id = searchForm.grade_id
    if (searchForm.search) params.search = searchForm.search
    
    const res = await buildingAPI.getList(params)
    tableData.value = res.results || []
    pagination.total = res.count || 0
  } catch (error) {
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

const loadManagers = async () => {
  try {
    const res = await userAPI.getList({ role: 'dorm_manager', page_size: 1000 })
    managers.value = res.results || []
  } catch (error) {
    console.error('加载管理员列表失败:', error)
  }
}

const loadGrades = async () => {
  try {
    const res = await gradeAPI.getList({ page_size: 1000 })
    grades.value = res.results || []
  } catch (error) {
    console.error('加载年级列表失败:', error)
  }
}

const resetSearch = () => {
  searchForm.gender = ''
  searchForm.grade_id = null
  searchForm.search = ''
  pagination.page = 1
  loadList()
}

const resetForm = () => {
  if (formRef.value) {
    formRef.value.resetFields()
  }
  form.name = ''
  form.code = ''
  form.gender = 'M'
  form.grade = null
  form.floor_count = 6
  form.manager = null
  form.description = ''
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
  form.name = row.name
  form.code = row.code
  form.gender = row.gender
  form.grade = row.grade || null
  form.floor_count = row.floor_count
  form.manager = row.manager
  form.description = row.description || ''
  showDialog.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        if (isEdit.value) {
          await buildingAPI.update(currentRow.value.id, form)
          ElMessage.success('更新成功')
        } else {
          await buildingAPI.create(form)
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
  ElMessageBox.confirm('确定要删除该宿舍楼吗？此操作不可恢复！', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await buildingAPI.delete(row.id)
      ElMessage.success('删除成功')
      loadList()
    } catch (error) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

onMounted(() => {
  loadList()
  loadManagers()
  loadGrades()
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
