<template>
  <div>
    <div class="page-title">
      <el-icon :size="22"><TrendCharts /></el-icon>
      预测分析
    </div>

    <el-card class="page-card" shadow="never" style="margin-bottom: 20px">
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center">
          <span style="font-weight: 600;">预测任务列表</span>
          <el-button type="primary" @click="showCreateDialog">新建预测任务</el-button>
        </div>
      </template>
      <el-table :data="tasks" stripe style="width: 100%">
        <el-table-column prop="task_name" label="任务名称" min-width="180" />
        <el-table-column prop="dataset_name" label="数据集" width="120" />
        <el-table-column prop="pred_len" label="预测长度" width="100" />
        <el-table-column label="MSE" width="120">
          <template #default="{ row }">
            {{ row.mse != null && row.mse >= 0 ? row.mse.toFixed(4) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="MAE" width="120">
          <template #default="{ row }">
            {{ row.mae != null && row.mae >= 0 ? row.mae.toFixed(4) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small">{{ statusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_time" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.created_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180">
          <template #default="{ row }">
            <el-button size="small" @click="viewResult(row)" :disabled="row.status !== 'completed'">查看结果</el-button>
            <el-button size="small" type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新建预测任务弹窗 -->
    <el-dialog v-model="createVisible" title="新建预测任务" width="500px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="任务名称">
          <el-input v-model="form.task_name" placeholder="请输入任务名称" />
        </el-form-item>
        <el-form-item label="选择模型">
          <el-select v-model="form.model_id" style="width: 100%" placeholder="请选择模型">
            <el-option v-for="m in modelOptions" :key="m.id" :label="m.model_name" :value="m.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="数据集">
          <el-select v-model="form.dataset_name" style="width: 100%">
            <el-option v-for="d in datasetOptions" :key="d" :label="d" :value="d" />
          </el-select>
        </el-form-item>
        <el-form-item label="预测长度">
          <el-select v-model="form.pred_len" style="width: 100%">
            <el-option :label="96" :value="96" />
            <el-option :label="192" :value="192" />
            <el-option :label="336" :value="336" />
            <el-option :label="720" :value="720" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreate" :loading="creating">开始预测</el-button>
      </template>
    </el-dialog>

    <!-- 预测结果弹窗 -->
    <el-dialog v-model="resultVisible" :title="'预测结果 - ' + (currentTask?.task_name || '')" width="80%">
      <el-row :gutter="20" style="margin-bottom: 20px">
        <el-col :span="6">
          <el-card shadow="hover">
            <el-statistic title="MSE" :value="resultData?.mse" :precision="4" />
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="hover">
            <el-statistic title="MAE" :value="resultData?.mae" :precision="4" />
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="hover">
            <el-statistic title="预测长度" :value="resultData?.pred_len" />
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="hover">
            <el-statistic title="测试样本数" :value="resultData?.num_samples" />
          </el-card>
        </el-col>
      </el-row>
      <el-card shadow="never">
        <template #header>预测可视化（第一个样本，前 3 个变量）</template>
        <div ref="chartRef" style="width: 100%; height: 400px"></div>
      </el-card>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { TrendCharts } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import { getPredictTasks, getPredictResult, startPrediction, getModels, getDatasets } from '../api'

const tasks = ref([])
const createVisible = ref(false)
const creating = ref(false)
const resultVisible = ref(false)
const currentTask = ref(null)
const resultData = ref(null)
const chartRef = ref(null)
const modelOptions = ref([])
const datasetOptions = ref([])
let chartInstance = null

const form = ref({
  task_name: '',
  model_id: null,
  dataset_name: 'ETTh1',
  pred_len: 96,
})

const loadTasks = async () => {
  try {
    const res = await getPredictTasks()
    tasks.value = res.data
  } catch (e) {
    ElMessage.error('加载预测任务列表失败')
  }
}

const loadModels = async () => {
  try {
    const res = await getModels()
    modelOptions.value = res.data
  } catch (e) { /* ignore */ }
}

const loadDatasets = async () => {
  try {
    const res = await getDatasets()
    datasetOptions.value = res.data.map(d => d.name)
  } catch (e) { /* ignore */ }
}

const formatTime = (t) => {
  if (!t) return '-'
  return t.replace('T', ' ').substring(0, 19)
}

const statusType = (s) => {
  const map = { pending: 'info', running: 'warning', completed: 'success', failed: 'danger' }
  return map[s] || 'info'
}

const statusText = (s) => {
  const map = { pending: '等待中', running: '预测中', completed: '已完成', failed: '失败' }
  return map[s] || s
}

const showCreateDialog = () => {
  form.value.task_name = `predict_${Date.now()}`
  createVisible.value = true
}

const handleCreate = async () => {
  if (!form.value.model_id) {
    ElMessage.warning('请选择模型')
    return
  }
  creating.value = true
  try {
    await startPrediction(form.value)
    ElMessage.success('预测任务已创建')
    createVisible.value = false
    loadTasks()
  } catch (e) {
    ElMessage.error('创建预测任务失败')
  } finally {
    creating.value = false
  }
}

const viewResult = async (row) => {
  currentTask.value = row
  try {
    const res = await getPredictResult(row.id)
    resultData.value = res.data
    resultVisible.value = true
    await nextTick()
    renderChart(res.data)
  } catch (e) {
    ElMessage.error('获取预测结果失败')
  }
}

const renderChart = (data) => {
  if (!chartRef.value) return
  if (chartInstance) chartInstance.dispose()
  chartInstance = echarts.init(chartRef.value)

  const pred = data.pred || []
  const trueVal = data.true || []
  const xData = Array.from({ length: pred.length }, (_, i) => i + 1)
  const colors = ['#409EFF', '#67C23A', '#E6A23C']

  const series = []
  const numVars = Math.min(pred[0]?.length || 0, 3)
  for (let v = 0; v < numVars; v++) {
    series.push({
      name: `变量${v + 1} 真实值`,
      type: 'line',
      data: trueVal.map(row => row[v]),
      lineStyle: { width: 2 },
      itemStyle: { color: colors[v] },
    })
    series.push({
      name: `变量${v + 1} 预测值`,
      type: 'line',
      data: pred.map(row => row[v]),
      lineStyle: { width: 2, type: 'dashed' },
      itemStyle: { color: colors[v] },
    })
  }

  chartInstance.setOption({
    tooltip: { trigger: 'axis' },
    legend: { top: 0 },
    grid: { left: 60, right: 20, bottom: 40, top: 40 },
    xAxis: { type: 'category', data: xData, name: '时间步' },
    yAxis: { type: 'value', name: '值' },
    series,
  })
}

watch(resultVisible, (val) => {
  if (!val && chartInstance) {
    chartInstance.dispose()
    chartInstance = null
  }
})

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该预测任务？', '提示', { type: 'warning' })
    await deletePredictTask(row.id)
    ElMessage.success('删除成功')
    loadTasks()
  } catch (e) { /* cancelled */ }
}

onMounted(() => {
  loadTasks()
  loadModels()
  loadDatasets()
})
</script>
