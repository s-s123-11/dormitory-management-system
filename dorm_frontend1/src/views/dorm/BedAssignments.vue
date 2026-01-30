<template>
  <div class="bed-assignments-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>床位分配管理</span>
          <el-button type="primary" @click="showDialog = true">
            <el-icon><Plus /></el-icon>
            新增分配
          </el-button>
        </div>
      </template>
      
      <!-- 搜索条件 -->
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable>
            <el-option label="在住" value="occupied" />
            <el-option label="已退宿" value="withdrawn" />
            <el-option label="休学暂停" value="suspended" />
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
        <el-table-column prop="building_name" label="宿舍楼" width="150" />
        <el-table-column prop="room_number" label="房间号" width="100" />
        <el-table-column prop="bed_info" label="床位" width="150" />
        <el-table-column prop="status_display" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'occupied' ? 'success' : 'info'">
              {{ scope.row.status_display }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="start_date" label="入住日期" width="120" />
        <el-table-column prop="end_date" label="退宿日期" width="120" />
        <el-table-column prop="reason" label="分配原因" show-overflow-tooltip />
        <el-table-column label="操作" width="240" fixed="right">
          <template #default="scope">
            <el-button link type="primary" size="small" @click="handleEdit(scope.row)">
              编辑
            </el-button>
            <el-button link type="success" size="small" @click="handleChangeStatus(scope.row)">
              变更状态
            </el-button>
            <el-button link type="danger" size="small" @click="handleDelete(scope.row)">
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
        <el-form-item label="学生" prop="student">
          <el-select v-model="form.student" placeholder="请选择学生" filterable :disabled="!!editingId" @change="onStudentChange">
            <el-option
              v-for="student in students"
              :key="student.id"
              :label="`${student.username} (${student.student_id})`"
              :value="student.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="宿舍楼" prop="building" v-if="!editingId">
          <el-select v-model="form.building" placeholder="请选择宿舍楼" @change="onBuildingChange">
            <el-option
              v-for="building in buildings"
              :key="building.id"
              :label="building.name"
              :value="building.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="房间" prop="room" v-if="!editingId">
          <el-select v-model="form.room" placeholder="请选择房间" @change="onRoomChange">
            <el-option
              v-for="room in rooms"
              :key="room.id"
              :label="room.room_number"
              :value="room.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="床位" prop="bed">
          <el-select v-model="form.bed" placeholder="请选择床位" :disabled="!!editingId">
            <el-option
              v-for="bed in beds"
              :key="bed.id"
              :label="`${bed.bed_number}号床`"
              :value="bed.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="入住日期" prop="start_date">
          <el-date-picker
            v-model="form.start_date"
            type="date"
            placeholder="选择日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        
        <el-form-item label="退宿日期" prop="end_date">
          <el-date-picker
            v-model="form.end_date"
            type="date"
            placeholder="选择日期（可选）"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            clearable
          />
        </el-form-item>
        
        <el-form-item label="分配原因" prop="reason">
          <el-input v-model="form.reason" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { bedAssignmentAPI, studentAPI, buildingAPI, roomAPI, bedAPI, gradeAPI } from '@/api'

const loading = ref(false)
const showDialog = ref(false)
const dialogTitle = ref('新增床位分配')
const formRef = ref(null)
const editingId = ref(null)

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
  student: null,
  building: null,
  room: null,
  bed: null,
  start_date: '',
  end_date: '',
  reason: ''
})

const rules = {
  student: [{ required: true, message: '请选择学生', trigger: 'change' }],
  bed: [{ required: true, message: '请选择床位', trigger: 'change' }],
  start_date: [{ required: true, message: '请选择入住日期', trigger: 'change' }]
}

// 当选择学生时，获取该学生的年级，并根据年级筛选宿舍楼
const onStudentChange = async (studentId) => {
  if (!studentId) return;
  
  try {
    // 获取学生信息，包括年级
    const student = students.value.find(s => s.id === studentId);
    if (student) {
      // 根据学生年级加载对应的宿舍楼
      const params = { page_size: 1000 };
      if (student.grade_id) {
        params.grade_id = student.grade_id;
      }
      const res = await buildingAPI.getList(params);
      buildings.value = res.results || [];
      
      // 重置宿舍楼、房间和床位选择
      form.building = null;
      form.room = null;
      form.bed = null;
      rooms.value = [];
      beds.value = [];
    }
  } catch (error) {
    console.error('获取宿舍楼失败:', error);
  }
}

const students = ref([])
const buildings = ref([])
const rooms = ref([])
const beds = ref([])
const grades = ref([])

// 加载列表
const loadList = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      ...searchForm
    }
    const res = await bedAssignmentAPI.getList(params)
    tableData.value = res.results || []
    pagination.total = res.count || 0
  } catch (error) {
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

// 加载学生列表
const loadStudents = async () => {
  try {
    const res = await studentAPI.getList({ page_size: 1000 })
    // 为学生添加年级信息
    students.value = res.results.map(student => {
      return {
        ...student,
        grade_id: student.class_info?.grade_id || null
      }
    })
  } catch (error) {
    console.error('加载学生列表失败:', error)
  }
}

// 加载宿舍楼列表
const loadBuildings = async () => {
  try {
    const res = await buildingAPI.getList({ page_size: 100 })
    buildings.value = res.results || []
  } catch (error) {
    console.error('加载宿舍楼列表失败:', error)
  }
}

// 宿舍楼变化
const onBuildingChange = async () => {
  form.room = null
  form.bed = null
  rooms.value = []
  beds.value = []
  
  if (form.building) {
    try {
      const res = await roomAPI.getList({ building_id: form.building, page_size: 100 })
      rooms.value = res.results || []
    } catch (error) {
      console.error('加载房间列表失败:', error)
    }
  }
}

// 房间变化
const onRoomChange = async () => {
  form.bed = null
  beds.value = []
  
  if (form.room) {
    try {
      // 只加载可用的床位（排除已被占用的）
      const params = { 
        room_id: form.room, 
        available_only: true,
        page_size: 100 
      }
      
      // 如果学生已选择，添加年级筛选
      if (form.student) {
        const selectedStudent = students.value.find(s => s.id === form.student);
        if (selectedStudent && selectedStudent.grade_id) {
          params.grade_id = selectedStudent.grade_id;
        }
      }
      
      const res = await bedAPI.getList(params)
      beds.value = res.results || []
      if (beds.value.length === 0) {
        ElMessage.warning('该房间没有可用床位')
      }
    } catch (error) {
      console.error('加载床位列表失败:', error)
    }
  }
}

// 重置搜索
const resetSearch = () => {
  searchForm.status = ''
  pagination.page = 1
  loadList()
}

// 重置表单
const resetForm = () => {
  if (formRef.value) {
    formRef.value.resetFields()
  }
  Object.assign(form, {
    student: null,
    building: null,
    room: null,
    bed: null,
    start_date: '',
    end_date: '',
    reason: ''
  })
  editingId.value = null
  dialogTitle.value = '新增床位分配'
}

// 提交表单
const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      try {
        // 准备提交数据
        const submitData = {
          student: form.student,
          bed: form.bed,
          start_date: form.start_date,
          reason: form.reason
        }
        
        // 如果有 end_date 且不为空，则添加
        if (form.end_date) {
          submitData.end_date = form.end_date
        }
        
        if (editingId.value) {
          // 编辑模式
          await bedAssignmentAPI.update(editingId.value, submitData)
          ElMessage.success('修改成功')
        } else {
          // 新增模式
          await bedAssignmentAPI.create(submitData)
          ElMessage.success('添加成功')
        }
        showDialog.value = false
        loadList()
      } catch (error) {
        console.error('提交失败:', error)
        ElMessage.error(editingId.value ? '修改失败' : '添加失败')
      }
    }
  })
}

// 编辑
const handleEdit = async (row) => {
  editingId.value = row.id
  dialogTitle.value = '编辑床位分配'
  
  // 填充表单数据
  Object.assign(form, {
    student: row.student,
    bed: row.bed,
    start_date: row.start_date,
    end_date: row.end_date || '',
    reason: row.reason || ''
  })
  
  // 需要加载宿舍楼、房间、床位信息用于选择框显示
  // 但由于已经分配了，这里不允许修改学生和床位
  // 只允许修改日期和原因
  
  showDialog.value = true
}

// 变更状态
const handleChangeStatus = (row) => {
  ElMessageBox.prompt('请输入新状态原因', '变更状态', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    inputPattern: /.+/,
    inputErrorMessage: '原因不能为空'
  }).then(({ value }) => {
    // TODO: 调用变更状态接口
    ElMessage.success('状态变更成功')
    loadList()
  }).catch(() => {})
}

// 删除
const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除这条记录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await bedAssignmentAPI.delete(row.id)
      ElMessage.success('删除成功')
      loadList()
    } catch (error) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

const loadGrades = async () => {
  try {
    const res = await gradeAPI.getList({ page_size: 1000 })
    grades.value = res.results || []
  } catch (error) {
    console.error('加载年级列表失败:', error)
  }
}

onMounted(() => {
  loadList()
  loadStudents()
  loadBuildings()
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
