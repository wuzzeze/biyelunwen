<template>
  <div style="height: 100vh; display: flex; flex-direction: column;">
    <!-- 顶部导航栏 -->
    <div class="top-header">
      <div class="logo-area">
        <div class="logo-icon">TS</div>
        <span class="system-title">多变量时间序列分析系统</span>
      </div>
      <div class="user-area">
        <el-icon :size="18"><User /></el-icon>
        <span>管理员</span>
      </div>
    </div>

    <!-- 主体区域 -->
    <div style="display: flex; flex: 1; overflow: hidden;">
      <!-- 侧边栏 -->
      <div class="sidebar">
        <el-menu
          :default-active="$route.path"
          router
          background-color="#1d1e1f"
          text-color="rgba(255,255,255,0.65)"
          active-text-color="#409EFF"
        >
          <div class="menu-group-title">概览</div>
          <el-menu-item index="/dashboard">
            <el-icon><Odometer /></el-icon>
            <span>系统首页</span>
          </el-menu-item>

          <div class="menu-group-title">数据与模型</div>
          <el-menu-item index="/datasets">
            <el-icon><DataLine /></el-icon>
            <span>数据管理</span>
          </el-menu-item>
          <el-menu-item index="/models">
            <el-icon><Box /></el-icon>
            <span>模型管理</span>
          </el-menu-item>
          <el-menu-item index="/train">
            <el-icon><Setting /></el-icon>
            <span>模型训练</span>
          </el-menu-item>

          <div class="menu-group-title">分析任务</div>
          <el-menu-item index="/predict">
            <el-icon><TrendCharts /></el-icon>
            <span>预测分析</span>
          </el-menu-item>
          <el-menu-item index="/anomaly">
            <el-icon><Warning /></el-icon>
            <span>异常检测</span>
          </el-menu-item>

          <div class="menu-group-title">可视化</div>
          <el-menu-item index="/visualization">
            <el-icon><PieChart /></el-icon>
            <span>结果可视化</span>
          </el-menu-item>
          <el-menu-item index="/compare">
            <el-icon><DataAnalysis /></el-icon>
            <span>实验对比</span>
          </el-menu-item>
        </el-menu>
      </div>

      <!-- 主内容区 -->
      <div class="main-content">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script setup>
import { DataLine, Box, Setting, TrendCharts, Warning, PieChart, Odometer, User, DataAnalysis } from '@element-plus/icons-vue'
</script>
