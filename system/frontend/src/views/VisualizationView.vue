<template>
  <div>
    <div class="page-title">
      <el-icon :size="22"><PieChart /></el-icon>
      结果可视化
    </div>

    <el-tabs v-model="activeTab" type="border-card">
      <!-- 预测结果可视化 -->
      <el-tab-pane label="预测结果" name="predict">
        <!-- 汇总对比 -->
        <el-card shadow="never" class="page-card">
          <template #header><span style="font-weight: 600;">所有预测任务指标对比</span></template>
          <div v-if="predictTasks.length" ref="predictSummaryRef" class="chart-container"></div>
          <el-empty v-else description="暂无已完成的预测任务" :image-size="60" />
        </el-card>

        <!-- 任务选择器 + 详情 -->
        <el-card shadow="never" class="page-card" style="margin-top: 16px;">
          <template #header>
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span style="font-weight: 600;">任务详情</span>
              <el-select v-model="selectedPredictId" placeholder="选择预测任务" style="width: 300px;" @change="loadPredictDetail">
                <el-option v-for="t in predictTasks" :key="t.id" :label="`${t.task_name} (${t.dataset_name}, pred_len=${t.pred_len})`" :value="t.id" />
              </el-select>
            </div>
          </template>
          <div v-if="predictDetail">
            <el-row :gutter="16" style="margin-bottom: 16px;">
              <el-col :span="6">
                <div class="stat-card blue" style="padding: 14px;">
                  <div class="stat-value" style="font-size: 24px;">{{ predictDetail.mse?.toFixed(4) }}</div>
                  <div class="stat-label">MSE</div>
                </div>
              </el-col>
              <el-col :span="6">
                <div class="stat-card green" style="padding: 14px;">
                  <div class="stat-value" style="font-size: 24px;">{{ predictDetail.mae?.toFixed(4) }}</div>
                  <div class="stat-label">MAE</div>
                </div>
              </el-col>
              <el-col :span="6">
                <div class="stat-card orange" style="padding: 14px;">
                  <div class="stat-value" style="font-size: 24px;">{{ predictDetail.pred_len }}</div>
                  <div class="stat-label">预测长度</div>
                </div>
              </el-col>
              <el-col :span="6">
                <div class="stat-card purple" style="padding: 14px;">
                  <div class="stat-value" style="font-size: 24px;">{{ predictDetail.num_variables }}</div>
                  <div class="stat-label">变量数</div>
                </div>
              </el-col>
            </el-row>
            <el-row :gutter="16">
              <el-col :span="14">
                <div ref="predictLineRef" style="width: 100%; height: 350px;"></div>
              </el-col>
              <el-col :span="10">
                <div ref="errorDistRef" style="width: 100%; height: 350px;"></div>
              </el-col>
            </el-row>
          </div>
          <el-empty v-else description="请选择一个预测任务查看详情" :image-size="60" />
        </el-card>
      </el-tab-pane>

      <!-- 异常检测结果可视化 -->
      <el-tab-pane label="异常检测结果" name="anomaly">
        <!-- 汇总对比 -->
        <el-row :gutter="16">
          <el-col :span="12">
            <el-card shadow="never" class="page-card">
              <template #header><span style="font-weight: 600;">检测指标对比</span></template>
              <div v-if="anomalyTasks.length" ref="anomalyBarRef" class="chart-container"></div>
              <el-empty v-else description="暂无已完成的异常检测任务" :image-size="60" />
            </el-card>
          </el-col>
          <el-col :span="12">
            <el-card shadow="never" class="page-card">
              <template #header><span style="font-weight: 600;">雷达图对比</span></template>
              <div v-if="anomalyTasks.length" ref="anomalyRadarRef" class="chart-container"></div>
              <el-empty v-else description="暂无数据" :image-size="60" />
            </el-card>
          </el-col>
        </el-row>

        <!-- 任务选择器 + 详情 -->
        <el-card shadow="never" class="page-card" style="margin-top: 16px;">
          <template #header>
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span style="font-weight: 600;">任务详情</span>
              <el-select v-model="selectedAnomalyId" placeholder="选择异常检测任务" style="width: 300px;" @change="loadAnomalyDetail">
                <el-option v-for="t in anomalyTasks" :key="t.id" :label="`${t.task_name} (${t.dataset_name})`" :value="t.id" />
              </el-select>
            </div>
          </template>
          <div v-if="anomalyDetail">
            <el-row :gutter="16" style="margin-bottom: 16px;">
              <el-col :span="8">
                <div class="stat-card blue" style="padding: 14px;">
                  <div class="stat-value" style="font-size: 24px;">{{ anomalyDetail.precision?.toFixed(4) }}</div>
                  <div class="stat-label">Precision</div>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="stat-card green" style="padding: 14px;">
                  <div class="stat-value" style="font-size: 24px;">{{ anomalyDetail.recall?.toFixed(4) }}</div>
                  <div class="stat-label">Recall</div>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="stat-card orange" style="padding: 14px;">
                  <div class="stat-value" style="font-size: 24px;">{{ anomalyDetail.f1?.toFixed(4) }}</div>
                  <div class="stat-label">F1-Score</div>
                </div>
              </el-col>
            </el-row>
            <div ref="anomalyScoreRef" style="width: 100%; height: 350px;"></div>
          </div>
          <el-empty v-else description="请选择一个异常检测任务查看详情" :image-size="60" />
        </el-card>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { PieChart } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import { getPredictTasks, getPredictResult, getAnomalyTasks, getAnomalyResult } from '../api'

const activeTab = ref('predict')

// 预测
const predictTasks = ref([])
const selectedPredictId = ref(null)
const predictDetail = ref(null)
const predictSummaryRef = ref(null)
const predictLineRef = ref(null)
const errorDistRef = ref(null)

// 异常检测
const anomalyTasks = ref([])
const selectedAnomalyId = ref(null)
const anomalyDetail = ref(null)
const anomalyBarRef = ref(null)
const anomalyRadarRef = ref(null)
const anomalyScoreRef = ref(null)

let charts = {}

const disposeChart = (key) => {
  if (charts[key]) { charts[key].dispose(); charts[key] = null }
}

const loadPredictTasks = async () => {
  try {
    const res = await getPredictTasks()
    predictTasks.value = (res.data || []).filter(t => t.status === 'completed')
  } catch (e) { /* ignore */ }
}

const loadAnomalyTasks = async () => {
  try {
    const res = await getAnomalyTasks()
    anomalyTasks.value = (res.data || []).filter(t => t.status === 'completed')
  } catch (e) { /* ignore */ }
}

const renderPredictSummary = async () => {
  await nextTick()
  if (!predictSummaryRef.value || !predictTasks.value.length) return
  disposeChart('predictSummary')
  charts.predictSummary = echarts.init(predictSummaryRef.value)
  const tasks = predictTasks.value
  charts.predictSummary.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { data: ['MSE', 'MAE'], top: 0 },
    grid: { left: 60, right: 30, bottom: 60, top: 40 },
    xAxis: { type: 'category', data: tasks.map(t => t.task_name), axisLabel: { rotate: 20, fontSize: 11 } },
    yAxis: { type: 'value', name: '指标值' },
    series: [
      { name: 'MSE', type: 'bar', data: tasks.map(t => t.mse), itemStyle: { color: '#409EFF', borderRadius: [4, 4, 0, 0] } },
      { name: 'MAE', type: 'bar', data: tasks.map(t => t.mae), itemStyle: { color: '#67C23A', borderRadius: [4, 4, 0, 0] } },
    ]
  })
}

const loadPredictDetail = async (taskId) => {
  if (!taskId) return
  try {
    const res = await getPredictResult(taskId)
    predictDetail.value = res.data
    await nextTick()
    renderPredictDetailCharts(res.data)
  } catch (e) {
    ElMessage.error('获取预测结果失败')
  }
}

const renderPredictDetailCharts = (data) => {
  // 预测曲线
  if (predictLineRef.value) {
    disposeChart('predictLine')
    charts.predictLine = echarts.init(predictLineRef.value)
    const pred = data.pred || []
    const trueVal = data.true || []
    const xData = Array.from({ length: pred.length }, (_, i) => i)
    const series = []
    const numVars = Math.min((pred[0]?.length || 0), 3)
    const colors = ['#409EFF', '#67C23A', '#E6A23C']
    for (let v = 0; v < numVars; v++) {
      series.push({ name: `Var${v+1} 真实`, type: 'line', data: trueVal.map(r => r[v]), lineStyle: { width: 2 }, symbol: 'none', itemStyle: { color: colors[v] } })
      series.push({ name: `Var${v+1} 预测`, type: 'line', data: pred.map(r => r[v]), lineStyle: { width: 2, type: 'dashed' }, symbol: 'none', itemStyle: { color: colors[v] } })
    }
    charts.predictLine.setOption({
      title: { text: '预测曲线（前3变量）', textStyle: { fontSize: 14 }, left: 'center', top: 0 },
      tooltip: { trigger: 'axis' },
      legend: { top: 30, type: 'scroll' },
      grid: { left: 50, right: 20, bottom: 30, top: 80 },
      xAxis: { type: 'category', data: xData, name: '时间步' },
      yAxis: { type: 'value' },
      series,
    })
  }

  // 误差分布
  if (errorDistRef.value) {
    disposeChart('errorDist')
    charts.errorDist = echarts.init(errorDistRef.value)
    const pred = data.pred || []
    const trueVal = data.true || []
    const errors = []
    for (let i = 0; i < pred.length; i++) {
      for (let v = 0; v < Math.min((pred[0]?.length || 0), 3); v++) {
        errors.push(pred[i][v] - trueVal[i][v])
      }
    }
    const bins = 25
    const min = Math.min(...errors)
    const max = Math.max(...errors)
    const step = (max - min) / bins || 0.01
    const hist = Array(bins).fill(0)
    errors.forEach(e => { const idx = Math.min(Math.floor((e - min) / step), bins - 1); hist[idx]++ })
    const labels = Array.from({ length: bins }, (_, i) => (min + i * step).toFixed(3))
    charts.errorDist.setOption({
      title: { text: '预测误差分布', textStyle: { fontSize: 14 }, left: 'center' },
      tooltip: { trigger: 'axis' },
      grid: { left: 50, right: 20, bottom: 40, top: 40 },
      xAxis: { type: 'category', data: labels, axisLabel: { rotate: 45, fontSize: 9 } },
      yAxis: { type: 'value', name: '频次' },
      series: [{ type: 'bar', data: hist, itemStyle: { color: '#409EFF', borderRadius: [3, 3, 0, 0] } }]
    })
  }
}

const renderAnomalySummary = async () => {
  await nextTick()
  const tasks = anomalyTasks.value
  if (!tasks.length) return

  // 柱状图
  if (anomalyBarRef.value) {
    disposeChart('anomalyBar')
    charts.anomalyBar = echarts.init(anomalyBarRef.value)
    charts.anomalyBar.setOption({
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      legend: { data: ['Precision', 'Recall', 'F1'], top: 0 },
      grid: { left: 60, right: 20, bottom: 60, top: 40 },
      xAxis: { type: 'category', data: tasks.map(t => t.task_name), axisLabel: { rotate: 20, fontSize: 11 } },
      yAxis: { type: 'value', min: 0, max: 1 },
      series: [
        { name: 'Precision', type: 'bar', data: tasks.map(t => t.precision), itemStyle: { color: '#409EFF', borderRadius: [4, 4, 0, 0] } },
        { name: 'Recall', type: 'bar', data: tasks.map(t => t.recall), itemStyle: { color: '#67C23A', borderRadius: [4, 4, 0, 0] } },
        { name: 'F1', type: 'bar', data: tasks.map(t => t.f1), itemStyle: { color: '#E6A23C', borderRadius: [4, 4, 0, 0] } },
      ]
    })
  }

  // 雷达图
  if (anomalyRadarRef.value) {
    disposeChart('anomalyRadar')
    charts.anomalyRadar = echarts.init(anomalyRadarRef.value)
    charts.anomalyRadar.setOption({
      tooltip: {},
      legend: { data: tasks.map(t => t.task_name), top: 0, type: 'scroll' },
      radar: {
        indicator: [{ name: 'Precision', max: 1 }, { name: 'Recall', max: 1 }, { name: 'F1', max: 1 }],
        center: ['50%', '55%'], radius: '60%',
      },
      series: [{ type: 'radar', data: tasks.map(t => ({ name: t.task_name, value: [t.precision, t.recall, t.f1] })) }]
    })
  }
}

const loadAnomalyDetail = async (taskId) => {
  if (!taskId) return
  try {
    const res = await getAnomalyResult(taskId)
    anomalyDetail.value = res.data
    await nextTick()
    renderAnomalyDetailChart(res.data)
  } catch (e) {
    ElMessage.error('获取检测结果失败')
  }
}

const renderAnomalyDetailChart = (data) => {
  if (!anomalyScoreRef.value) return
  disposeChart('anomalyScore')
  charts.anomalyScore = echarts.init(anomalyScoreRef.value)
  const scores = data.anomaly_scores || []
  const threshold = data.threshold || 0
  const trueLabels = data.true_labels || []
  const xData = Array.from({ length: scores.length }, (_, i) => i)
  const markAreas = (data.anomaly_intervals || []).map(iv => ([
    { xAxis: iv.start, itemStyle: { color: 'rgba(245,108,108,0.15)' } }, { xAxis: iv.end }
  ]))
  charts.anomalyScore.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['异常评分', '阈值', '真实标签'], top: 0 },
    grid: { left: 60, right: 30, bottom: 40, top: 40 },
    xAxis: { type: 'category', data: xData, name: '时间步' },
    yAxis: { type: 'value', name: '评分' },
    series: [
      { name: '异常评分', type: 'line', data: scores, lineStyle: { width: 1.5, color: '#409EFF' }, symbol: 'none', areaStyle: { color: 'rgba(64,158,255,0.1)' }, markArea: { silent: true, data: markAreas } },
      { name: '阈值', type: 'line', data: Array(scores.length).fill(threshold), lineStyle: { width: 2, type: 'dashed', color: '#F56C6C' }, symbol: 'none' },
      { name: '真实标签', type: 'bar', data: trueLabels.map(v => v * threshold * 1.2), itemStyle: { color: 'rgba(245,108,108,0.3)' }, barWidth: 1 },
    ]
  })
}

watch(activeTab, async (val) => {
  await nextTick()
  if (val === 'predict') renderPredictSummary()
  else renderAnomalySummary()
})

onMounted(async () => {
  await Promise.all([loadPredictTasks(), loadAnomalyTasks()])
  await nextTick()
  renderPredictSummary()
})
</script>
