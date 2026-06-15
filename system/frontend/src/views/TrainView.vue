<template>
  <div>
    <div class="page-title">
      <el-icon :size="22"><Setting /></el-icon>
      模型训练
    </div>

    <el-card class="page-card" shadow="never" style="margin-bottom: 20px">
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center">
          <span style="font-weight: 600;">训练任务列表</span>
          <el-button type="primary" @click="showCreateDialog">新建训练任务</el-button>
        </div>
      </template>
      <el-table :data="tasks" stripe style="width: 100%">
        <el-table-column prop="task_name" label="任务名称" min-width="180" />
        <el-table-column label="模型类型" width="130">
          <template #default="{ row }">
            <el-tag :type="row.model_type === 'TSSM' ? 'primary' : 'success'" size="small">
              {{ row.model_type }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="dataset_name" label="数据集" width="120" />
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
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button size="small" type="primary" link @click="openDashboard(row)">训练监控</el-button>
            <el-button size="small" type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新建训练任务弹窗 -->
    <el-dialog v-model="createVisible" title="新建训练任务" width="500px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="任务名称">
          <el-input v-model="form.task_name" placeholder="请输入任务名称" />
        </el-form-item>
        <el-form-item label="模型类型">
          <el-select v-model="form.model_type" style="width: 100%">
            <el-option v-for="arch in architectures" :key="arch.name" :label="arch.name" :value="arch.name.replace('-', '_')" />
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
        <el-form-item label="学习率">
          <el-input-number v-model="form.learning_rate" :step="0.0001" :precision="5" :min="0.00001" :max="0.01" />
        </el-form-item>
        <el-form-item label="训练轮次">
          <el-input-number v-model="form.train_epochs" :min="1" :max="100" />
        </el-form-item>
        <el-form-item label="批大小">
          <el-input-number v-model="form.batch_size" :min="1" :max="128" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreate" :loading="creating">开始训练</el-button>
      </template>
    </el-dialog>

    <!-- 训练监控仪表盘弹窗 -->
    <el-dialog
      v-model="dashboardVisible"
      :title="'训练监控 - ' + (currentTask?.task_name || '')"
      width="92%"
      top="3vh"
      :destroy-on-close="true"
      class="dashboard-dialog"
    >
      <div v-loading="dashLoading" class="dashboard-container">
        <!-- 顶部概览卡片 -->
        <div class="overview-cards">
          <div class="stat-card card-status">
            <div class="stat-label">训练状态</div>
            <div class="stat-value">
              <el-tag :type="statusType(dashData.status)" effect="dark" size="large">{{ statusText(dashData.status) }}</el-tag>
            </div>
          </div>
          <div class="stat-card card-epoch">
            <div class="stat-label">最优 Epoch / 总 Epoch</div>
            <div class="stat-value">{{ dashData.bestEpoch }} / {{ dashData.totalEpochs }}</div>
          </div>
          <div class="stat-card card-loss">
            <div class="stat-label">最优验证 Loss</div>
            <div class="stat-value">{{ dashData.bestValLoss }}</div>
          </div>
          <div class="stat-card card-time">
            <div class="stat-label">总训练时长</div>
            <div class="stat-value">{{ dashData.totalTime }}</div>
          </div>
          <div class="stat-card card-info">
            <div class="stat-label">模型 / 数据集</div>
            <div class="stat-value" style="font-size: 15px;">
              <el-tag type="primary" size="small" style="margin-right: 6px;">{{ dashData.modelType }}</el-tag>
              <el-tag type="info" size="small">{{ dashData.datasetName }}</el-tag>
            </div>
          </div>
        </div>

        <!-- 图表区域 2x2 -->
        <div class="charts-grid">
          <div class="chart-panel">
            <div class="chart-title">Loss Curves</div>
            <div ref="lossChartRef" class="chart-box"></div>
          </div>
          <div class="chart-panel">
            <div class="chart-title">Learning Rate Schedule</div>
            <div ref="lrChartRef" class="chart-box"></div>
          </div>
          <div class="chart-panel">
            <div class="chart-title">Gradient Norm</div>
            <div ref="gradChartRef" class="chart-box"></div>
          </div>
          <div class="chart-panel">
            <div class="chart-title">Training Efficiency</div>
            <div ref="effChartRef" class="chart-box"></div>
          </div>
        </div>

        <!-- 底部 Tab：指标表格 + 原始日志 -->
        <el-tabs v-model="activeTab" class="bottom-tabs">
          <el-tab-pane label="Epoch 指标详情" name="metrics">
            <el-table :data="dashData.metrics" stripe size="small" max-height="280" style="width: 100%">
              <el-table-column prop="epoch" label="Epoch" width="70" align="center" />
              <el-table-column prop="train_loss" label="Train Loss" width="110" align="center" />
              <el-table-column prop="val_loss" label="Val Loss" width="110" align="center" />
              <el-table-column prop="val_mse" label="Val MSE" width="110" align="center" />
              <el-table-column prop="val_mae" label="Val MAE" width="110" align="center" />
              <el-table-column prop="lr" label="Learning Rate" width="130" align="center" />
              <el-table-column prop="grad_norm" label="Grad Norm" width="110" align="center" />
              <el-table-column prop="time_sec" label="Time (s)" width="90" align="center" />
            </el-table>
          </el-tab-pane>
          <el-tab-pane label="原始训练日志" name="log">
            <el-input
              type="textarea"
              :rows="12"
              :model-value="dashData.log"
              readonly
              style="font-family: 'JetBrains Mono', 'Fira Code', monospace; font-size: 12px;"
            />
          </el-tab-pane>
        </el-tabs>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Setting } from '@element-plus/icons-vue'
import { getTrainTasks, getTrainTask, getTrainLog, startTraining, deleteTrainTask, getDatasets, getArchitectures } from '../api'
import * as echarts from 'echarts'

const tasks = ref([])
const createVisible = ref(false)
const creating = ref(false)
const datasetOptions = ref([])
const architectures = ref([])

// 仪表盘状态
const dashboardVisible = ref(false)
const dashLoading = ref(false)
const currentTask = ref(null)
const activeTab = ref('metrics')

const lossChartRef = ref(null)
const lrChartRef = ref(null)
const gradChartRef = ref(null)
const effChartRef = ref(null)

let lossChart = null
let lrChart = null
let gradChart = null
let effChart = null

const dashData = ref({
  status: '', bestEpoch: '-', totalEpochs: '-', bestValLoss: '-',
  totalTime: '-', modelType: '', datasetName: '', metrics: [], log: '',
})

const form = ref({
  task_name: '',
  model_type: 'TSSM',
  dataset_name: 'ETTh1',
  pred_len: 96,
  seq_len: 96,
  d_model: 512,
  e_layers: 2,
  learning_rate: 0.0001,
  train_epochs: 10,
  batch_size: 32,
})

// 暗色主题配色
const darkTheme = {
  bg: '#1e1e2e',
  cardBg: '#2a2a3e',
  text: '#cdd6f4',
  subText: '#a6adc8',
  gridLine: '#45475a',
  blue: '#89b4fa',
  red: '#f38ba8',
  green: '#a6e3a1',
  yellow: '#f9e2af',
  mauve: '#cba6f7',
  teal: '#94e2d5',
}

const loadTasks = async () => {
  try {
    const res = await getTrainTasks()
    tasks.value = res.data
  } catch (e) {
    ElMessage.error('加载训练任务列表失败')
  }
}

const loadDatasets = async () => {
  try {
    const res = await getDatasets()
    datasetOptions.value = res.data.map(d => d.name)
  } catch (e) { /* ignore */ }
}

const loadArchitectures = async () => {
  try {
    const res = await getArchitectures()
    architectures.value = res.data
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
  const map = { pending: '等待中', running: '训练中', completed: '已完成', failed: '失败' }
  return map[s] || s
}

const showCreateDialog = () => {
  form.value.task_name = `train_${Date.now()}`
  createVisible.value = true
}

const handleCreate = async () => {
  creating.value = true
  try {
    await startTraining(form.value)
    ElMessage.success('训练任务已创建')
    createVisible.value = false
    loadTasks()
  } catch (e) {
    ElMessage.error('创建训练任务失败')
  } finally {
    creating.value = false
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该训练任务？', '提示', { type: 'warning' })
    await deleteTrainTask(row.id)
    ElMessage.success('删除成功')
    loadTasks()
  } catch (e) { /* cancelled */ }
}

// ========== 训练监控仪表盘 ==========
const openDashboard = async (row) => {
  currentTask.value = row
  dashboardVisible.value = true
  dashLoading.value = true
  activeTab.value = 'metrics'

  try {
    const [taskRes, logRes] = await Promise.all([
      getTrainTask(row.id),
      getTrainLog(row.id),
    ])
    const task = taskRes.data
    const metric = task.best_metric || {}
    const lossData = metric.loss_data || []
    const lrData = metric.lr_data || []
    const gradData = metric.grad_norm_data || []
    const timeData = metric.epoch_time_data || []
    const memData = metric.memory_data || []
    const metrics = metric.train_metrics || []

    const bestEpoch = metric.best_epoch || '-'
    const totalEpochs = lossData.length || '-'
    const bestValLoss = lossData.length > 0
      ? Math.min(...lossData.map(d => d.val_loss)).toFixed(6)
      : '-'
    const totalTimeSec = metric.total_time_sec || 0
    const totalTimeStr = totalTimeSec > 60
      ? `${(totalTimeSec / 60).toFixed(1)} min`
      : `${totalTimeSec.toFixed(1)} s`

    dashData.value = {
      status: task.status,
      bestEpoch,
      totalEpochs,
      bestValLoss,
      totalTime: totalTimeStr,
      modelType: task.model_type || '',
      datasetName: task.dataset_name || '',
      metrics,
      log: logRes.data.log || '暂无日志',
    }

    await nextTick()
    renderCharts(lossData, lrData, gradData, timeData, memData, bestEpoch)
  } catch (e) {
    ElMessage.error('加载训练监控数据失败')
  } finally {
    dashLoading.value = false
  }
}

const renderCharts = (lossData, lrData, gradData, timeData, memData, bestEpoch) => {
  const epochs = lossData.map(d => d.epoch)
  const commonAxis = {
    axisLine: { lineStyle: { color: darkTheme.subText } },
    axisLabel: { color: darkTheme.subText, fontSize: 11 },
    splitLine: { lineStyle: { color: darkTheme.gridLine, type: 'dashed' } },
  }

  // 1. Loss 曲线
  if (lossChartRef.value) {
    lossChart?.dispose()
    lossChart = echarts.init(lossChartRef.value)
    lossChart.setOption({
      backgroundColor: darkTheme.bg,
      grid: { top: 40, right: 30, bottom: 35, left: 55 },
      legend: { data: ['Train Loss', 'Val Loss'], textStyle: { color: darkTheme.text }, top: 8 },
      xAxis: { type: 'category', data: epochs, name: 'Epoch', ...commonAxis },
      yAxis: { type: 'value', name: 'Loss', ...commonAxis },
      series: [
        {
          name: 'Train Loss', type: 'line', data: lossData.map(d => d.train_loss),
          smooth: true, symbol: 'circle', symbolSize: 4,
          lineStyle: { color: darkTheme.blue, width: 2 },
          itemStyle: { color: darkTheme.blue },
        },
        {
          name: 'Val Loss', type: 'line', data: lossData.map(d => d.val_loss),
          smooth: true, symbol: 'circle', symbolSize: 4,
          lineStyle: { color: darkTheme.red, width: 2 },
          itemStyle: { color: darkTheme.red },
        },
      ],
      tooltip: { trigger: 'axis', backgroundColor: '#313244', borderColor: '#45475a', textStyle: { color: darkTheme.text } },
    })
    // 最优 epoch 标记线
    if (bestEpoch !== '-') {
      lossChart.setOption({
        series: [
          { markLine: { silent: true, symbol: 'none', data: [{ xAxis: bestEpoch - 1 }], lineStyle: { color: darkTheme.green, type: 'dashed', width: 1.5 }, label: { formatter: `Best: Epoch ${bestEpoch}`, color: darkTheme.green, fontSize: 10 } } },
          {},
        ],
      })
    }
  }

  // 2. 学习率
  if (lrChartRef.value) {
    lrChart?.dispose()
    lrChart = echarts.init(lrChartRef.value)
    lrChart.setOption({
      backgroundColor: darkTheme.bg,
      grid: { top: 40, right: 30, bottom: 35, left: 65 },
      xAxis: { type: 'category', data: epochs, name: 'Epoch', ...commonAxis },
      yAxis: { type: 'log', name: 'Learning Rate', min: 'dataMin', ...commonAxis },
      series: [{
        type: 'line', data: lrData.map(d => d.lr),
        smooth: true, symbol: 'circle', symbolSize: 4,
        lineStyle: { color: darkTheme.mauve, width: 2 },
        itemStyle: { color: darkTheme.mauve },
        areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(203,166,247,0.3)' },
          { offset: 1, color: 'rgba(203,166,247,0.02)' },
        ]) },
      }],
      tooltip: { trigger: 'axis', backgroundColor: '#313244', borderColor: '#45475a', textStyle: { color: darkTheme.text }, formatter: (p) => `Epoch ${p[0].axisValue}<br/>LR: ${Number(p[0].value).toExponential(4)}` },
    })
  }

  // 3. 梯度范数
  if (gradChartRef.value) {
    gradChart?.dispose()
    gradChart = echarts.init(gradChartRef.value)
    gradChart.setOption({
      backgroundColor: darkTheme.bg,
      grid: { top: 40, right: 30, bottom: 35, left: 55 },
      xAxis: { type: 'category', data: epochs, name: 'Epoch', ...commonAxis },
      yAxis: { type: 'value', name: 'Grad Norm', ...commonAxis },
      series: [
        {
          type: 'bar', data: gradData.map(d => d.grad_norm),
          itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: darkTheme.teal },
            { offset: 1, color: 'rgba(148,226,213,0.2)' },
          ]) },
          barWidth: '50%',
        },
        {
          type: 'line', data: gradData.map(d => d.grad_norm),
          smooth: true, symbol: 'none',
          lineStyle: { color: darkTheme.yellow, width: 2, type: 'dashed' },
        },
      ],
      tooltip: { trigger: 'axis', backgroundColor: '#313244', borderColor: '#45475a', textStyle: { color: darkTheme.text } },
    })
  }

  // 4. 训练效率
  if (effChartRef.value) {
    effChart?.dispose()
    effChart = echarts.init(effChartRef.value)
    effChart.setOption({
      backgroundColor: darkTheme.bg,
      grid: { top: 45, right: 65, bottom: 35, left: 55 },
      legend: { data: ['Epoch Time', 'GPU Memory'], textStyle: { color: darkTheme.text }, top: 8 },
      xAxis: { type: 'category', data: epochs, name: 'Epoch', ...commonAxis },
      yAxis: [
        { type: 'value', name: 'Time (s)', ...commonAxis },
        { type: 'value', name: 'GPU (GB)', ...commonAxis, splitLine: { show: false } },
      ],
      series: [
        {
          name: 'Epoch Time', type: 'bar', data: timeData.map(d => d.time_sec),
          yAxisIndex: 0, barWidth: '40%',
          itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: darkTheme.blue },
            { offset: 1, color: 'rgba(137,180,250,0.2)' },
          ]) },
        },
        {
          name: 'GPU Memory', type: 'line', data: memData.map(d => d.gpu_memory_gb),
          yAxisIndex: 1, smooth: true, symbol: 'circle', symbolSize: 4,
          lineStyle: { color: darkTheme.yellow, width: 2 },
          itemStyle: { color: darkTheme.yellow },
        },
      ],
      tooltip: { trigger: 'axis', backgroundColor: '#313244', borderColor: '#45475a', textStyle: { color: darkTheme.text } },
    })
  }
}

onMounted(() => {
  loadTasks()
  loadDatasets()
  loadArchitectures()
})
</script>

<style scoped>
.dashboard-container {
  min-height: 500px;
}

.overview-cards {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.stat-card {
  flex: 1;
  min-width: 150px;
  padding: 14px 18px;
  border-radius: 10px;
  color: #fff;
}

.stat-label {
  font-size: 12px;
  opacity: 0.85;
  margin-bottom: 6px;
}

.stat-value {
  font-size: 20px;
  font-weight: 700;
  font-family: 'JetBrains Mono', 'Fira Code', monospace;
}

.card-status { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
.card-epoch  { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); }
.card-loss   { background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); }
.card-time   { background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); }
.card-info   { background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); }

.charts-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 16px;
}

.chart-panel {
  background: #1e1e2e;
  border-radius: 10px;
  padding: 8px 10px 4px;
  border: 1px solid #313244;
}

.chart-title {
  color: #cdd6f4;
  font-size: 13px;
  font-weight: 600;
  padding: 4px 8px;
  letter-spacing: 0.5px;
}

.chart-box {
  width: 100%;
  height: 260px;
}

.bottom-tabs {
  background: #fff;
  border-radius: 8px;
  padding: 8px;
}
</style>
