<template>
  <div>
    <div class="page-title">
      <el-icon :size="22"><Warning /></el-icon>
      异常检测
    </div>

    <el-card class="page-card" shadow="never">
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center">
          <span style="font-weight: 600;">检测任务列表</span>
          <el-button type="primary" @click="showCreateDialog">新建检测任务</el-button>
        </div>
      </template>
      <el-table :data="tasks" stripe style="width: 100%">
        <el-table-column prop="task_name" label="任务名称" min-width="180" />
        <el-table-column prop="dataset_name" label="数据集" width="120" />
        <el-table-column label="Precision" width="100">
          <template #default="{ row }">
            {{ row.precision != null ? row.precision.toFixed(4) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="Recall" width="100">
          <template #default="{ row }">
            {{ row.recall != null ? row.recall.toFixed(4) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="F1-Score" width="100">
          <template #default="{ row }">
            {{ row.f1 != null ? row.f1.toFixed(4) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <span :class="'status-dot ' + row.status"></span>
            {{ statusText(row.status) }}
          </template>
        </el-table-column>
        <el-table-column prop="created_time" label="创建时间" width="170">
          <template #default="{ row }">
            {{ formatTime(row.created_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="160">
          <template #default="{ row }">
            <el-button size="small" type="primary" link @click="viewResult(row)" :disabled="row.status !== 'completed'">查看结果</el-button>
            <el-button size="small" type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新建任务弹窗 -->
    <el-dialog v-model="createVisible" title="新建异常检测任务" width="480px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="任务名称">
          <el-input v-model="form.task_name" placeholder="请输入任务名称" />
        </el-form-item>
        <el-form-item label="检测模型">
          <el-select v-model="form.model_type" style="width: 100%" disabled>
            <el-option label="FSSM-AD (频域感知异常检测)" value="FSSM_AD" />
          </el-select>
        </el-form-item>
        <el-form-item label="数据集">
          <el-select v-model="form.dataset_name" style="width: 100%">
            <el-option label="PSM (服务器监控)" value="PSM" />
            <el-option label="MSL (火星科学实验室)" value="MSL" />
            <el-option label="SMAP (土壤水分卫星)" value="SMAP" />
            <el-option label="SMD (服务器机器)" value="SMD" />
            <el-option label="SWaT (水处理平台)" value="SWaT" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreate" :loading="creating">开始检测</el-button>
      </template>
    </el-dialog>

    <!-- 结果弹窗 -->
    <el-dialog v-model="resultVisible" :title="'检测结果 - ' + (currentTask?.task_name || '')" width="85%">
      <!-- 指标卡片 -->
      <el-row :gutter="16" style="margin-bottom: 20px">
        <el-col :span="8">
          <div class="stat-card blue" style="padding: 16px;">
            <div class="stat-value" style="font-size: 28px;">{{ resultData?.precision?.toFixed(4) || '-' }}</div>
            <div class="stat-label">Precision</div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="stat-card green" style="padding: 16px;">
            <div class="stat-value" style="font-size: 28px;">{{ resultData?.recall?.toFixed(4) || '-' }}</div>
            <div class="stat-label">Recall</div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="stat-card orange" style="padding: 16px;">
            <div class="stat-value" style="font-size: 28px;">{{ resultData?.f1?.toFixed(4) || '-' }}</div>
            <div class="stat-label">F1-Score</div>
          </div>
        </el-col>
      </el-row>

      <!-- 异常评分曲线 -->
      <el-card shadow="never" style="margin-bottom: 16px;">
        <template #header><span style="font-weight: 600;">异常评分曲线</span></template>
        <div ref="scoreChartRef" style="width: 100%; height: 350px;"></div>
      </el-card>

      <!-- 异常区间表格 -->
      <el-card shadow="never">
        <template #header><span style="font-weight: 600;">异常区间标注</span></template>
        <el-table :data="resultData?.anomaly_intervals || []" stripe size="small">
          <el-table-column type="index" label="序号" width="60" />
          <el-table-column prop="start" label="起始时间步" width="120" />
          <el-table-column prop="end" label="结束时间步" width="120" />
          <el-table-column label="持续长度">
            <template #default="{ row }">{{ row.end - row.start }}</template>
          </el-table-column>
        </el-table>
      </el-card>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Warning } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import { getAnomalyTasks, startAnomaly, getAnomalyResult, deleteAnomalyTask } from '../api'

const tasks = ref([])
const createVisible = ref(false)
const creating = ref(false)
const resultVisible = ref(false)
const currentTask = ref(null)
const resultData = ref(null)
const scoreChartRef = ref(null)
let chartInstance = null

const form = ref({
  task_name: '',
  model_type: 'FSSM_AD',
  dataset_name: 'PSM',
})

const loadTasks = async () => {
  try {
    const res = await getAnomalyTasks()
    tasks.value = res.data
  } catch (e) {
    ElMessage.error('加载异常检测任务失败')
  }
}

const formatTime = (t) => {
  if (!t) return '-'
  return t.replace('T', ' ').substring(0, 19)
}

const statusText = (s) => {
  const map = { pending: '等待中', running: '检测中', completed: '已完成', failed: '失败' }
  return map[s] || s
}

const showCreateDialog = () => {
  form.value.task_name = `anomaly_${Date.now()}`
  createVisible.value = true
}

const handleCreate = async () => {
  creating.value = true
  try {
    await startAnomaly({
      task_name: form.value.task_name,
      model_id: 0,
      dataset_name: form.value.dataset_name,
    })
    ElMessage.success('异常检测任务已创建')
    createVisible.value = false
    loadTasks()
  } catch (e) {
    ElMessage.error('创建任务失败')
  } finally {
    creating.value = false
  }
}

const viewResult = async (row) => {
  currentTask.value = row
  try {
    const res = await getAnomalyResult(row.id)
    resultData.value = res.data
    resultVisible.value = true
    await nextTick()
    renderScoreChart(res.data)
  } catch (e) {
    ElMessage.error('获取检测结果失败')
  }
}

const renderScoreChart = (data) => {
  if (!scoreChartRef.value) return
  if (chartInstance) chartInstance.dispose()
  chartInstance = echarts.init(scoreChartRef.value)

  const scores = data.anomaly_scores || []
  const threshold = data.threshold || 0
  const trueLabels = data.true_labels || []
  const xData = Array.from({ length: scores.length }, (_, i) => i)

  // 标记异常区间
  const markAreas = (data.anomaly_intervals || []).map(interval => ([
    { xAxis: interval.start, itemStyle: { color: 'rgba(245, 108, 108, 0.15)' } },
    { xAxis: interval.end },
  ]))

  chartInstance.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['异常评分', '阈值', '真实标签'], top: 0 },
    grid: { left: 60, right: 30, bottom: 40, top: 50 },
    xAxis: { type: 'category', data: xData, name: '时间步' },
    yAxis: { type: 'value', name: '评分' },
    series: [
      {
        name: '异常评分',
        type: 'line',
        data: scores,
        lineStyle: { width: 1.5, color: '#409EFF' },
        itemStyle: { color: '#409EFF' },
        symbol: 'none',
        areaStyle: { color: 'rgba(64, 158, 255, 0.1)' },
        markArea: { silent: true, data: markAreas },
      },
      {
        name: '阈值',
        type: 'line',
        data: Array(scores.length).fill(threshold),
        lineStyle: { width: 2, type: 'dashed', color: '#F56C6C' },
        itemStyle: { color: '#F56C6C' },
        symbol: 'none',
      },
      {
        name: '真实标签',
        type: 'bar',
        data: trueLabels.map(v => v * threshold * 1.2),
        itemStyle: { color: 'rgba(245, 108, 108, 0.3)' },
        barWidth: 1,
      },
    ]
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
    await ElMessageBox.confirm('确定删除该异常检测任务？', '提示', { type: 'warning' })
    await deleteAnomalyTask(row.id)
    ElMessage.success('删除成功')
    loadTasks()
  } catch (e) { /* cancelled */ }
}

onMounted(() => {
  loadTasks()
})
</script>
