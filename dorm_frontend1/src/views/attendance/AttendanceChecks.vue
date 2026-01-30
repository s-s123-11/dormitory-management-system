<template>
  <div class="attendance-checks-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>查寝任务管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            创建查寝任务
          </el-button>
        </div>
      </template>
      
      <!-- 搜索条件 -->
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="查寝类型">
          <el-select v-model="searchForm.check_type" placeholder="请选择" clearable>
            <el-option label="晚间查寝" value="evening" />
            <el-option label="节假日查寝" value="holiday" />
            <el-option label="临时查寝" value="temporary" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="日期范围">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="loadList">查询</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>
      
      <!-- 数据表格 -->
      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="title" label="查寝标题" width="200" />
        <el-table-column prop="check_type_display" label="查寝类型" width="120">
          <template #default="scope">
            <el-tag :type="getCheckTypeTag(scope.row.check_type)">
              {{ scope.row.check_type_display }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="check_date" label="查寝日期" width="120" />
        <el-table-column prop="check_time" label="查寝时间" width="100" />
        <el-table-column prop="building_names" label="查寝楼栋" min-width="200">
          <template #default="scope">
            <el-tag v-for="name in scope.row.building_names" :key="name" size="small" style="margin-right: 5px;">
              {{ name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="record_count" label="记录数" width="100" />
        <el-table-column prop="created_by_name" label="创建人" width="120" />
        <el-table-column prop="description" label="说明" show-overflow-tooltip min-width="150" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="scope">
            <el-button link type="primary" size="small" @click="handleView(scope.row)">查看</el-button>
            <el-button link type="success" size="small" @click="goToRecords(scope.row)">记录</el-button>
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
    
    <!-- 新增对话框 -->
    <el-dialog v-model="showDialog" title="创建查寝任务" width="600px" @close="resetForm">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="查寝标题" prop="title">
          <el-input v-model="form.title" placeholder="如：2024年1月1日晚间查寝" />
        </el-form-item>
        
        <el-form-item label="查寝类型" prop="check_type">
          <el-select v-model="form.check_type" placeholder="请选择">
            <el-option label="晚间查寝" value="evening" />
            <el-option label="节假日查寝" value="holiday" />
            <el-option label="临时查寝" value="temporary" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="查寝日期" prop="check_date">
          <el-date-picker
            v-model="form.check_date"
            type="date"
            placeholder="选择日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        
        <el-form-item label="查寝时间" prop="check_time">
          <el-time-picker
            v-model="form.check_time"
            placeholder="选择时间"
            format="HH:mm"
            value-format="HH:mm"
          />
        </el-form-item>
        
        <el-form-item label="查寝楼栋" prop="buildings">
          <el-select v-model="form.buildings" multiple placeholder="请选择查寝楼栋">
            <el-option
              v-for="building in buildings"
              :key="building.id"
              :label="building.name"
              :value="building.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="说明">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">创建</el-button>
      </template>
    </el-dialog>
    
    <!-- 详情对话框 -->
    <el-dialog v-model="showViewDialog" title="查寝任务详情" width="700px">
      <el-descriptions :column="2" border v-if="currentRow">
        <el-descriptions-item label="查寝标题" :span="2">{{ currentRow.title }}</el-descriptions-item>
        <el-descriptions-item label="查寝类型">{{ currentRow.check_type_display }}</el-descriptions-item>
        <el-descriptions-item label="记录数">{{ currentRow.record_count }}</el-descriptions-item>
        <el-descriptions-item label="查寝日期">{{ currentRow.check_date }}</el-descriptions-item>
        <el-descriptions-item label="查寝时间">{{ currentRow.check_time }}</el-descriptions-item>
        <el-descriptions-item label="创建人">{{ currentRow.created_by_name }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ formatDate(currentRow.created_at) }}</el-descriptions-item>
        <el-descriptions-item label="查寝楼栋" :span="2">
          <el-tag v-for="name in currentRow.building_names" :key="name" style="margin-right: 5px;">
            {{ name }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="说明" :span="2">{{ currentRow.description || '无' }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { attendanceCheckAPI, buildingAPI } from '@/api'

const router = useRouter()
const loading = ref(false)
const submitLoading = ref(false)
const showDialog = ref(false)
const showViewDialog = ref(false)
const currentRow = ref(null)
const formRef = ref(null)
const dateRange = ref([])

const searchForm = reactive({
  check_type: '',
  start_date: '',
  end_date: ''
})

const tableData = ref([])
const buildings = ref([])
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const form = reactive({
  title: '',
  check_type: '',
  check_date: '',
  check_time: '',
  buildings: [],
  description: ''
})

const rules = {
  title: [{ required: true, message: '请输入查寝标题', trigger: 'blur' }],
  check_type: [{ required: true, message: '请选择查寝类型', trigger: 'change' }],
  check_date: [{ required: true, message: '请选择查寝日期', trigger: 'change' }],
  check_time: [{ required: true, message: '请选择查寝时间', trigger: 'change' }],
  buildings: [{ required: true, message: '请选择查寝楼栋', trigger: 'change' }]
}

const getCheckTypeTag = (type) => {
  const typeMap = {
    evening: '',
    holiday: 'warning',
    temporary: 'danger'
  }
  return typeMap[type] || ''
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
    if (searchForm.check_type) params.check_type = searchForm.check_type
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    
    const res = await attendanceCheckAPI.getList(params)
    tableData.value = res.results || []
    pagination.total = res.count || 0
  } catch (error) {
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

const loadBuildings = async () => {
  try {
    const res = await buildingAPI.getList({ page_size: 100 })
    buildings.value = res.results || []
  } catch (error) {
    console.error('加载宿舍楼列表失败:', error)
  }
}

const resetSearch = () => {
  searchForm.check_type = ''
  dateRange.value = []
  pagination.page = 1
  loadList()
}

const resetForm = () => {
  if (formRef.value) {
    formRef.value.resetFields()
  }
  form.title = ''
  form.check_type = ''
  form.check_date = ''
  form.check_time = ''
  form.buildings = []
  form.description = ''
}

const handleAdd = () => {
  resetForm()
  showDialog.value = true
}

const handleView = (row) => {
  currentRow.value = row
  showViewDialog.value = true
}

const goToRecords = (row) => {
  router.push(`/attendance-records?check_id=${row.id}`)
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        await attendanceCheckAPI.create(form)
        ElMessage.success('创建成功')
        showDialog.value = false
        loadList()
      } catch (error) {
        ElMessage.error('创建失败')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除该查寝任务吗？此操作不可恢复！', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await attendanceCheckAPI.delete(row.id)
      ElMessage.success('删除成功')
      loadList()
    } catch (error) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

onMounted(() => {
  loadList()
  loadBuildings()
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
