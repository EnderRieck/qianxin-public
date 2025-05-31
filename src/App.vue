<template>
  <el-container id="main-container">
    <el-header heigh="60px">
      <el-affix>
        <el-menu :default-active="activeIndex" class="el-menu-demo" mode="horizontal" :ellipsis="false" @select="handleSelect">
          <el-menu-item index="0">
            <h1>💞牵心系统</h1>
          </el-menu-item>
          <div class="flex-grow"></div>
          <el-menu-item index="1">个人中心</el-menu-item>
          <el-sub-menu index="2">
            <template #title>联系我们</template>
            <el-menu-item index="2-1">item one</el-menu-item>
            <el-menu-item index="2-2">item two</el-menu-item>
            <el-menu-item index="2-3">item three</el-menu-item>
            <el-sub-menu index="2-4">
              <template #title>item four</template>
              <el-menu-item index="2-4-1">item one</el-menu-item>
              <el-menu-item index="2-4-2">item two</el-menu-item>
              <el-menu-item index="2-4-3">item three</el-menu-item>
            </el-sub-menu>
          </el-sub-menu>
        </el-menu>
      </el-affix>
    </el-header>
    <el-container id="mainAside">
      <el-aside width="14vw">
        <el-col :span="24" id="aside-col">
          <el-scrollbar id="aside-scrollbar" ref="asideScrollbarRef" height="90vh">
            <h3 :style="{ color: isAlertActive ? '#f56c6c' : '#606266', transition: 'color 0.3s' }" class="{ 'alert-heading': isAlertActive }">
              <el-icon v-if="isAlertActive" color="#f56c6c" style="vertical-align: middle">
                <WarningFilled />
              </el-icon>
              摄像头
            </h3>
            <el-menu default-active="1" ref="cameraMenu" id="cameraMenu" style="height: 100%" active-text-color="#409eff" text-color="#606266">
              <el-sub-menu index="1" id="inCameraMenu">
                <template #title>
                  <div>
                    <el-icon><location /></el-icon>
                    <span style="color: #606266">摄像头</span>
                  </div>
                </template>
                <el-menu-item
                  v-for="([key, value], for_index) in Object.entries(inCameraMarkers)"
                  :index="'in-' + value.index"
                  :id="'in-' + value.index"
                  :class="['inCameraMenuItems', { 
                    'alert-camera': value.isAlerting,
                    'active-camera': choosing_camera_info.index === value.index 
                  }]"
                  @click="onMenuClick">
                  <span class="camera-content">
                    <el-icon v-if="value.isAlerting" class="alert-icon"><Warning /></el-icon>
                    <span class="camera-text">摄像头{{ value.index }}</span>
                    <el-tag v-if="value.isAlerting" size="small" type="danger" class="alert-tag">
                      报警中
                    </el-tag>
                  </span>
                </el-menu-item>
              </el-sub-menu>
            </el-menu>
          </el-scrollbar>
        </el-col>
      </el-aside>
      <el-main id="main">
        <div class="img-container">
          <div id="map"></div>
        </div>
      </el-main>
      <el-aside width="20vw">
        <el-col :span="24" id="cameraInfo">
          <!-- 实时监控画面 -->
          <el-card shadow="never" class="no-border" v-if="choosing_camera_info.index === 0">
            <template #header>
              <h3 class="cameraHeader" style="color: #606266">实时监控</h3>
            </template>
            <!-- 只显示一个视频流，包含YOLO检测结果 -->
            <img id="video" style="width: 100%; height: auto;" />
          </el-card>
          
          <!-- 不是摄像头0时显示提示 -->
          <el-card shadow="never" class="no-border" v-else>
            <template #header>
              <h3 class="cameraHeader" style="color: #606266">实时监控</h3>
            </template>
            <el-empty description="该摄像头暂不可用" />
          </el-card>
          
          <!-- 摔倒记录卡片 -->
          <el-card shadow="never" class="no-border" style="margin-top: 20px;">
            <template #header>
              <h3 class="cameraHeader" style="color: #606266">{{ choosing_camera_info.name }} 监测情况</h3>
            </template>
            <el-timeline v-if="activities && activities.length > 0">
              <el-timeline-item
                v-for="activity in activities"
                :key="activity.id"
                :timestamp="formatTime(activity.timestamp)"
                type="warning"
                size="large"
                hollow
              >
                <el-card class="record-card">
                  <template #header>
                    <div class="record-header">
                      <span>{{ activity.content }}</span>
                        <div class="record-buttons">
                      <el-button type="primary" size="small" @click="openImages(activity.images)">
                        查看图片
                      </el-button>
                          
                          <el-popover
                            placement="bottom"
                            :width="300"
                            trigger="click"
                            v-model:visible="analysisPopoverVisible[activity.id]"
                            popper-class="analysis-popover"
                          >
                            <template #reference>
                              <el-button 
                                type="primary" 
                                size="small" 
                                @click="getAnalysis(activity.id)"
                                :loading="analysisLoading[activity.id]"
                              >
                                AI智能分析
                              </el-button>
                            </template>
                            <template #default>
                              <div class="analysis-content">
                                <div v-if="analysisLoading[activity.id]" class="analysis-loading">
                                  <el-skeleton :rows="3" animated />
                                  <div class="loading-text">
                                    <el-icon class="is-loading"><Loading /></el-icon>
                                    <span>AI正在分析中...</span>
                                  </div>
                                </div>
                                <div v-else-if="analysisData[activity.id]" class="analysis-result">
                                  <h4>AI分析结果</h4>
                                  <div class="analysis-item">
                                    <span class="label">摔倒概率:</span>
                                    <el-progress 
                                      :percentage="Math.round(analysisData[activity.id].confidence * 100)" 
                                      :color="analysisProgressColor"
                                    />
                                  </div>
                                  <div class="analysis-item">
                                    <span class="label">摔倒类型:</span>
                                    <span>{{ analysisData[activity.id].fall_type || '未知' }}</span>
                                  </div>
                                  <div class="analysis-item">
                                    <span class="label">分析结论:</span>
                                    <div class="analysis-conclusion">
                                      {{ analysisData[activity.id].conclusion || '暂无结论' }}
                                    </div>
                                  </div>
                                  <div class="analysis-item" v-if="analysisData[activity.id].suggestions">
                                    <span class="label">建议:</span>
                                    <ul class="suggestions-list">
                                      <li v-for="(suggestion, idx) in analysisData[activity.id].suggestions" :key="idx">
                                        {{ suggestion }}
                                      </li>
                                    </ul>
                                  </div>
                                </div>
                                <div v-else class="analysis-error">
                                  <el-empty description="暂无分析数据" />
                                </div>
                              </div>
                            </template>
                          </el-popover>
                        </div>
                    </div>
                  </template>
                  <div class="record-images">
                    <div v-for="(img, index) in activity.images" :key="index" class="image-wrapper">
                      <el-image
                        :src="getImageUrl(img)"
                        :preview-src-list="activity.images.map(getImageUrl)"
                        :initial-index="index"
                        preview-teleported
                        fit="cover"
                        class="fall-image"
                        @error="onImageError"
                      >
                        <template #error>
                          <div class="image-error">
                            <el-icon><warning /></el-icon>
                            <span>加载失败</span>
                          </div>
                        </template>
                        <template #placeholder>
                          <div class="image-loading">
                            <el-icon><loading /></el-icon>
                          </div>
                        </template>
                      </el-image>
                    </div>
                  </div>
                </el-card>
              </el-timeline-item>
            </el-timeline>
            <el-empty v-else description="暂无摔倒记录" />
          </el-card>

          <div class="navigation-container">
            <el-button 
              class="center-button"
              type="primary" 
              size="large"
              @click="showNavigationDialog">
              <el-icon><Promotion /></el-icon>
              <span>开始导航</span>
            </el-button>
          </div>

        </el-col>
      </el-aside>
      <ChatButton name="牵心智慧助手" initMassage="你好！我是牵心智慧助手，有什么可以帮你的吗？" />
    </el-container>
  </el-container>

  <el-dialog v-model="showAlertDialog" title="安全警报" width="500px">
    <!-- 弹窗内容 -->
     <div>有摔倒出现！</div>
  </el-dialog>
  
  <!-- 高德导航 coco -->
  <!-- 导航弹窗 -->
  <el-dialog
    v-model="dialogVisible"
    title="步行导航"
    width="80%"
    top="5vh"
    @opened="initAMapNavigation">
    <div id="amap-container" style="width:100%;height:60vh;"></div>
    <div id="amap-panel" style="height:200px;overflow-y:auto;margin-top:10px;"></div>
  </el-dialog>
</template>

<script lang="ts" setup>
// 载入图片
import imgUrl1 from './assets/摔倒img1.png';
import imgUrl2 from './assets/摔倒img2.png';
import imgUrl3 from './assets/摔倒img3.png';
import MapUrl from './assets/地表与摄像头分布终稿2.0.png';
import MapBG from './assets/Map Back Ground.png';

import { onMounted, ref, reactive, onUnmounted, nextTick, watch } from 'vue';

import { Document, Menu as IconMenu, Location, Setting, Warning, Loading, WarningFilled } from '@element-plus/icons-vue';

import ChatButton from './components/ChatButton/index.vue';

import 'leaflet/dist/leaflet.css';
import 'leaflet/dist/leaflet';
import 'leaflet/dist/leaflet-src';
import 'leaflet/dist/leaflet-src.esm';
import * as L from 'leaflet';
import icon from 'leaflet/dist/images/marker-icon.png';
import iconShadow from 'leaflet/dist/images/marker-shadow.png';
import 'leaflet.pm';
import 'leaflet.pm/dist/leaflet.pm.css';

// import type { CameraInfo } from './types/camara';


import { ElNotification, ElMessage, ElScrollbar } from 'element-plus'

// 类似time.sleep
function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

const DefaultIcon = L.icon({
  iconUrl: icon,
  shadowUrl: iconShadow,
});
L.Marker.prototype.options.icon = DefaultIcon;

const asideScrollbarRef = ref<InstanceType<typeof ElScrollbar>>(null);
const cameraMenu = ref(null);

const initCameraPositions = [
  {lat: 0.8708989789278094, lng: 0.3921737873062759},
  {lat: 0.7518303719111655, lng: 0.18832042551223618},
  {lat: 0.7028604401362436, lng: 0.10694030788461097},
  {lat: 0.5824688493119541, lng: -0.06465316697764402},
  {lat: 0.5728586636401315, lng: -0.1819465482040639},
  {lat: 0.43419575401900506, lng: -0.34519698523266756},
  {lat: 0.2687580338243425, lng: -0.659351187581816},
  {lat: 0.13489728382384927, lng: -0.6477120211340749},
  {lat: 0.14176203105474428, lng: -0.5283608612896319},
  {lat: 0.32093092251669814, lng: -0.32052522087087315},
  {lat: 0.45753660600627316, lng: -0.06673252464995062},
  {lat: 0.581783758217816, lng: 0.2138112936050929},
  {lat: 0.5948261283977077, lng: 0.23644685840314766},
  {lat: 0.7614924110651919, lng: 0.5276721791347683},
  {lat: 0.8317100392839647, lng: 0.5786269609143347},
  {lat: 0.43488095345780964, lng: 0.16061128962972407},
  {lat: 0.4223914470749749, lng: 0.17053116221908307},
  {lat: 0.46839895965679, lng: 0.5274938627171767},
  {lat: 0.45500290378679226, lng: 0.5108591472956904},
  {lat: 0.027514511562008, lng: -0.6655734952188941},
  {lat: 0.005913663176180994, lng: -0.6505377799974955},
  {lat: -0.007920588672053546, lng: -0.6728488412937806},
  {lat: -0.040371531856108284, lng: -0.2911365586483173},
  {lat: -0.06560527074351773, lng: -0.29153051980055805},
  {lat: 0.12798478336686248, lng: -0.25016459881511693},
  {lat: 0.19081209398444224, lng: 0.09951149432754217},
  {lat: 0.18095521232260864, lng: 0.11822464905904886},
  {lat: 0.18686934198103772, lng: 0.13555893975772285},
  {lat: 0.17108715690790713, lng: 0.531872360087089},
  {lat: 0.14626766680832784, lng: 0.533312341592005},
  {lat: 0.1589176041943961, lng: 0.5505921196509168},
  {lat: -0.1600718150052709, lng: -0.6681672746326651},
  {lat: -0.3303166319877237, lng: -0.6236452398677007},
  {lat: -0.03619407774984131, lng: -0.11358603722307017},
  {lat: -0.04075980033321204, lng: -0.01711389074640524},
  {lat: -0.07818333379474697, lng: 0.14607580274595747},
  {lat: -0.13452139606836105, lng: 0.44203919210813686},
  {lat: -0.15758654547541961, lng: 0.4386905223141202},
  {lat: -0.16199211678876338, lng: 0.5436894230740696},
  {lat: -0.30377849069543833, lng: -0.20986001904462984},
  {lat: -0.3075917160937415, lng: 0.059916091650644716},
  {lat: -0.3018690242471801, lng: 0.08070948592745264},
  {lat: -0.3452822629524595, lng: 0.19010830345129295},
  {lat: -0.34908841962701426, lng: 0.46913763015051135},
  {lat: -0.4177041264153106, lng: 0.4170502429024926},
  {lat: -0.47180870976129324, lng: 0.3637671700680923},
  {lat: -0.43891539612187286, lng: -0.21838550002457163},
  {lat: -0.5766697260656471, lng: -0.3231003028689284},
  {lat: -0.6847462003730201, lng: -0.26728676496564413},
  {lat: -0.7510854194062163, lng: -0.291565398689635},
  {lat: -0.7589023965447771, lng: -0.27235361026455296},
  {lat: -0.4520797285561619, lng: -0.03302631129376011},
  {lat: -0.44744565040851836, lng: 0.03182848339061462},
  {lat: -0.621141672454824, lng: -0.037857776364520486},
  {lat: -0.6896327786313531, lng: 0.2644872445618685},
  {lat: -0.7582905562171561, lng: 0.3559710178738751},
  {lat: -0.8458171129426136, lng: -0.01501718272166386},
  {lat: -0.8957049311408987, lng: -0.06686170652450807},
  {lat: -0.8973138502859453, lng: 0.037708542321337475},
  {lat: -0.8892443000033101, lng: 0.347548366748165},
  {lat: -0.7691883068413905, lng: -0.07520141399327551},
  {lat: -0.7696734745251279, lng: 0.043708872376240215},
];

const LAT_OFFSET = 0.08;    // 纬度偏移量
const LNG_OFFSET = -0.03;  // 经度偏移量

const CameraPositions = initCameraPositions.map(pos => ({
  lat: pos.lat + LAT_OFFSET,
  lng: pos.lng + LNG_OFFSET
}));

//coco 导航
// 高德地图配置
const AMAP_KEY = 'c22a6ac41c9533b51bea60de8270ac8c'
const dialogVisible = ref(false)

// 起点和终点坐标
const startPoint = [116.626525, 35.404774]
const endPoint = [116.626958,35.403434] // 改为测试点坐标！！！

// 显示导航对话框
const showNavigationDialog = () => {
  dialogVisible.value = true
}

// 初始化高德地图导航
const initAMapNavigation = async () => {
  await nextTick() // 等待对话框完全渲染
  
  try {
    // 动态加载高德地图JS
    await new Promise((resolve, reject) => {
      if (window.AMap) return resolve()
      
      const script = document.createElement('script')
      script.src = `https://webapi.amap.com/maps?v=2.0&key=${AMAP_KEY}&plugin=AMap.Walking`
      window._AMapSecurityConfig = {
        securityJsCode: "1c0c5ec5c85c7e55b60cb8f3c90dafdc",
      }
      script.onload = resolve
      script.onerror = () => reject(new Error('高德地图加载失败'))
      document.head.appendChild(script)
    })

    // 初始化地图
    const map = new AMap.Map('amap-container', {
      zoom: 17,  // 较大缩放级别
      center: startPoint,  // 初始中心点设为起点
      viewMode: '2D'
    })

    // 添加起点终点标记
    new AMap.Marker({
      position: startPoint,
      map: map,
      label: {
        content: `
          <div style="
            background: linear-gradient(135deg, #409EFF, #3375e0);
            color: white;
            padding: 6px 12px;
            border-radius: 15px;
            font-size: 14px;
            font-weight: bold;
            box-shadow: 0 2px 8px rgba(0,0,0,0.15);
            border: 2px solid white;
          ">起点</div>
        `,
        offset: new AMap.Pixel(20, -10) // 向上偏移
      }
    })
    // new AMap.Marker({
    //   position: startPoint,
    //   map: map,
    //   label: { content: "起点", offset: new AMap.Pixel(20, 20) }
    // })
    
    new AMap.Marker({
      position: endPoint,
      map: map,
      label: {
        content: `
          <div style="
            background: linear-gradient(135deg, #409EFF, #3375e0);
            color: white;
            padding: 6px 12px;
            border-radius: 15px;
            font-size: 14px;
            font-weight: bold;
            box-shadow: 0 2px 8px rgba(0,0,0,0.15);
            border: 2px solid white;
          ">终点</div>
        `,
        offset: new AMap.Pixel(20, -10) // 向上偏移
      }
    })
    // new AMap.Marker({
    //   position: endPoint,
    //   map: map,
    //   label: { content: "终点", offset: new AMap.Pixel(20, 20) }
    // })

    // 初始化步行导航
    const walking = new AMap.Walking({
      map: map,
      panel: 'amap-panel',  // 指定结果显示面板
      hideMarkers: false    // 显示标记点
    })

    // 执行路径规划
    walking.search(startPoint, endPoint, (status, result) => {
      if (status === 'complete') {
        ElMessage.success('路线规划完成')
      } else {
        ElMessage.error('路线规划失败: ' + (result?.info || '未知错误'))
      }
    })

  } catch (error) {
    ElMessage.error('地图初始化失败: ' + error.message)
    console.error('详细错误:', error)
    dialogVisible.value = false
  }
}


var map = null;

const inCameraMarkers = {};

let choosing_camera_info = ref({ name: '默认摄像头' });

const initMap = () => {
  let map = L.map('map', {
    center: [0, 0], //中心坐标
    zoom: null, //初始缩放
    minZoom: 8,
    maxZoom: 14,
    zoomControl: true, //缩放组件
    attributionControl: false, //去掉右下角logo
    zoomSnap: 0.1, // 缩放步长
  });

  L.tileLayer(MapBG).addTo(map);

  let img = new Image();
  let url = MapUrl;
  img.src = url;

  img.onload = () => {
    let w = 130;
    let h = 1000;
    // 这里是用经纬度定义的，上面是最低纬度、经度，下面是最高纬度、经度
    let bounds = [
      [-1, -0.8],
      [1, 0.8],
    ];

    // 创建地图
    L.imageOverlay(url, bounds).addTo(map);
    // 设置地图图层区域
    map.fitBounds(bounds);
  };

  // 遍历室内摄像头的坐标位置添加标记
  for (let [idx, pos] of CameraPositions.entries()) {
    let marker = L.marker([pos.lat, pos.lng])
      .addTo(map)
      .bindPopup('摄像头' + idx);
    let key = 'in-' + idx;
    inCameraMarkers[key] = { marker: marker, position: pos, index: idx, name: '室内摄像头' + idx };
    marker.key = key;

    // coco ▼▼▼ 在这里插入增强交互代码 ▼▼▼
    // 鼠标悬停显示报警状态
    marker.on('mouseover', function() {
      if (inCameraMarkers[key].isAlerting) {
        this.bindTooltip(
          `<div style="
            color: red;
            font-weight: bold;
            padding: 2px 5px;
          ">⚠️ 报警中</div>`,
          {
            permanent: false,
            direction: 'top',
            className: 'alert-tooltip',
            offset: [0, -5] // 调整提示框位置
          }
        ).openTooltip();
      }
    });

    // // 鼠标移出关闭提示
    // marker.on('mouseout', function() {
    //   this.closeTooltip();
    // });
    // ▲▲▲ 插入结束 ▲▲▲

    marker.on('click', async (e) => {
      let key = marker.key;
      let idx = inCameraMarkers[key].index;
      console.log('Marker is clicked', inCameraMarkers[key], 'idx: ' + idx);
      await cameraMenu.value.open(1);
      const menuItem = document.getElementById(marker.key);
      console.log(menuItem);
      console.log();
      await menuItem.click();
      await sleep(300);
      let hm = cameraMenu.value.$el.clientHeight;
      let hs = asideScrollbarRef.value.$el.clientHeight;
      let d0 = hm / (CameraPositions.length + 1);
      let ds = d0 * (idx + 3 - hs / d0 / 2);
      asideScrollbarRef.value.setScrollTop(ds);
    });
  }

  // 地图被点击后，输出点击位置的坐标，便于在摄像头的地方放标记
  map.on('click', (e) => {
    let position = e.latlng;
    console.log(position);
  });
};

//coco
const triggerCameraAlert = (cameraKey: string) => {
  inCameraMarkers[cameraKey].isAlerting = true;
  inCameraMarkers[cameraKey].alertTime = new Date().toLocaleString();
  alertCameraId.value = cameraKey;
  showAlertDialog.value = true;
  nextTick(() => {
    const menuItem = document.getElementById(cameraKey);
    if (menuItem) menuItem.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });


  isAlertActive.value = true // 激活表头报警状态
};

const handleAlertConfirm = () => {
  if (alertCameraId.value) {
    inCameraMarkers[alertCameraId.value].isAlerting = false;
  }
  // console.log(alertCameraId.value)

  showAlertDialog.value = false;
  alertCameraId.value = null;
  isAlertActive.value = false // 关闭表头报警状态
};


const onMenuClick = (e) => {
  let key = e.index;
  console.log(key);
  choosing_camera_info.value = inCameraMarkers[key];
  
  // 当选择摄像头0时重新连接WebSocket
  if (inCameraMarkers[key].index === 0) {
    connectCameraWS();
  }
};

// 修改WebSocket连接管理
let cameraWS = null;
let notificationWS = null;

const connectCameraWS = () => {
  if (cameraWS) {
    cameraWS.close();
    cameraWS = null;
  }
  
  let processingFrame = false;
  let reconnectAttempts = 0;
  const maxReconnectAttempts = 5;
  const baseReconnectDelay = 1000;
  
  try {
    cameraWS = new WebSocket('ws://localhost:8000/ws/camera/0');
    const video = document.getElementById('video');
    
    cameraWS.onopen = () => {
      console.log('Camera WebSocket connected');
      reconnectAttempts = 0;  // 重置重连次数
    };
    
    cameraWS.onmessage = async (event) => {
      if (event.data === "ping") return;  // 忽略ping消息
      
      if (video && choosing_camera_info.value.index === 0 && !processingFrame) {
        processingFrame = true;
        try {
          const blob = new Blob([event.data], { type: 'image/jpeg' });
          const url = URL.createObjectURL(blob);
          
          // 使用Promise处理图片加载
          await new Promise((resolve, reject) => {
            video.onload = resolve;
            video.onerror = reject;
            video.src = url;
          });
          
          URL.revokeObjectURL(url);
        } catch (error) {
          console.error('Frame processing error:', error);
        } finally {
          processingFrame = false;
        }
      }
    };

    cameraWS.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    cameraWS.onclose = () => {
      console.log('Camera WebSocket closed');
      
      // 指数退避重连
      if (reconnectAttempts < maxReconnectAttempts) {
        const delay = Math.min(1000 * Math.pow(2, reconnectAttempts), 10000);
        console.log(`Reconnecting in ${delay}ms...`);
        setTimeout(() => {
          reconnectAttempts++;
          connectCameraWS();
        }, delay);
      } else {
        console.error('Max reconnection attempts reached');
      }
    };
    
  } catch (error) {
    console.error('WebSocket connection error:', error);
  }
};

const connectNotificationWS = () => {
  if (notificationWS) {
    notificationWS.close();
  }

  notificationWS = new WebSocket('ws://localhost:8000/ws/notifications');
  
  notificationWS.onmessage = async (event) => {
    const data = JSON.parse(event.data);
    if (data.type === 'fall_detected') {
      ElNotification({
        title: '摔倒警告',
        message: `${data.data.content} - ${data.data.timestamp}`,
        type: 'warning',
        duration: 0
      });
      await fetchFallRecords();
    }
  };

  notificationWS.onclose = () => {
    console.log('Notification WebSocket closed, reconnecting...');
    setTimeout(connectNotificationWS, 1000);
  };
};

// 修改获取摔倒记录的方法
const fetchFallRecords = async () => {
  try {
    const response = await fetch('http://localhost:8000/cameras/0/fall-records');
    const data = await response.json();
    console.log('Received fall records:', data);
    
    if (Array.isArray(data)) {
      activities.value = data.map(record => ({
        id: record.record_time, // 使用record_time作为id
        timestamp: record.record_time,
        content: `用户 ${record.user} 发生摔倒`,
        images: record.images || [],
        analysis: record.analysis
      }));
      
      // 预加载图片
      activities.value.forEach(activity => {
        activity.images.forEach(img => {
          const image = new Image();
          image.src = getImageUrl(img);
        });
      });
    } else {
      console.error('Invalid response format:', data);
      activities.value = [];
    }
  } catch (error) {
    console.error('Error fetching fall records:', error);
    activities.value = [];
  }
};

// 修改时间格式化函数
const formatTime = (timestamp) => {
  if (!timestamp) return '';
  // 格式: 20250513-11-18-22
  const year = timestamp.slice(0, 4);
  const month = timestamp.slice(4, 6);
  const day = timestamp.slice(6, 8);
  const time = timestamp.slice(9);
  return `${year}-${month}-${day} ${time}`;
};

// 修改获取图片URL的方法以处理完整路径
const getImageUrl = (filename) => {
  if (!filename) return '';
  const timestamp = new Date().getTime(); // 添加时间戳防止缓存
  return `http://localhost:8000/images/${encodeURIComponent(filename)}`;
};

// 添加图片错误处理
const onImageError = (e) => {
  console.error('Image load failed:', e);
};

// 添加图片预览处理
const openImages = (images) => {
  const els = document.querySelectorAll('.el-image__inner');
  if (els && els.length > 0) {
    els[0].click();
  }
};

// 添加AI分析相关的响应式数据
const activities = ref([]); // 保存摔倒记录列表
const analysisData = ref({}); // 保存每个记录的分析结果
const analysisLoading = ref({}); // 每个记录的加载状态
const analysisPopoverVisible = ref({}); // 每个记录的弹窗显示状态

// 分析进度条颜色
const analysisProgressColor = (percentage) => {
  if (percentage < 30) {
    return '#13ce66'; // 绿色（低风险）
  } else if (percentage < 70) {
    return '#e6a23c'; // 黄色（中风险）
  } else {
    return '#f56c6c'; // 红色（高风险）
  }
};

// 获取AI分析结果
const getAnalysis = async (record_time) => {
  // 避免重复请求
  if (analysisLoading.value[record_time]) return;
  
  try {
    // 设置加载状态
    analysisLoading.value[record_time] = true;
    console.log(`开始获取分析结果: ${record_time}`);
    
    // 请求后端API获取分析结果
    const response = await fetch(`http://localhost:8000/cameras/0/fall-records/${record_time}`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json'
      }
    });
    
    if (!response.ok) {
      const errorText = await response.text();
      console.error(`API请求失败: ${response.status}`, errorText);
      throw new Error(`API请求失败: ${response.status} - ${errorText}`);
    }
    
    const data = await response.json();
    console.log('收到分析结果:', data);
    
    // 检查返回的数据结构
    if (!data.analysis) {
      console.error('返回数据中没有分析结果:', data);
      throw new Error('返回数据中没有分析结果');
    }
    
    // 更新分析数据
    analysisData.value[record_time] = data.analysis;
    console.log('更新后的分析数据:', analysisData.value[record_time]);
    
  } catch (error) {
    console.error('获取分析结果失败:', error);
    ElMessage.error(`获取分析数据失败: ${error.message}`);
  } finally {
    // 请求完成后，延迟关闭加载状态，以便用户看到结果
    setTimeout(() => {
      analysisLoading.value[record_time] = false;
    }, 500);
  }
};

// 监听摄像头切换
watch(() => choosing_camera_info.value.index, (newVal) => {
  fetchFallRecords();
});

// 清理WebSocket连接
onUnmounted(() => {
  if (cameraWS) {
    cameraWS.onclose = null;  // 移除重连逻辑
    cameraWS.close();
  }
  if (notificationWS) notificationWS.close();
});

onMounted(async () => {
  // 选中默认摄像头（摄像头0）
  choosing_camera_info.value = {
    name: '默认摄像头',
    index: 0,
    type: 'indoor',
    location: CameraPositions[60]
  };
  
  // 初始化map和摄像头连接
  initMap();
  
  //coco 自动报警测试
  // 开发环境下模拟报警（生产环境需删除）
  if (import.meta.env.DEV) {
    setTimeout(() => {
      triggerCameraAlert('in-0'); // 触发第一个摄像头报警
      console.log('模拟报警已触发，检查侧边栏和弹窗');
    }, 3000);
  }

  // 自动打开摄像头菜单并选中第一个
  cameraMenu.value?.open(1);
  const menuItem = document.getElementById('in-0');
  if (menuItem) {
    menuItem.click();
  }

  // 确保先有DOM元素再连接WebSocket
  nextTick(async () => {
    connectCameraWS();
    connectNotificationWS();
    await fetchFallRecords();  // 立即获取记录
  });
});

const isAlertActive = ref(false);
const alertCameraId = ref(null);
</script>

<style scoped>
/*coco */
.camera-content {
  display: flex;
  align-items: center;
  width: 100%;
  line-height: 1; /* 取消默认行高影响 */
}

/* 图标控制 */
.alert-icon {
  font-size: 14px;
  margin-right: 6px;
  margin-left: -2px; /* 微调图标位置 */
}

/* 文字对齐 */
.camera-text {
  flex: 1;
  text-align: left;
  padding-left: 0; /* 去除默认缩进 */
}

/* 报警标签 */
.alert-tag {
  transform: scale(0.85);
  margin-left: auto; /* 靠右显示 */
}

.alert-camera {
  background: #fff0f0;
  border-left: 3px solid red;
  animation: blink 1s infinite;
}

@keyframes blink {
  50% { opacity: 0.7; }
}

.camera-item {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
}

/* 表头报警动画 */
@keyframes alert-heading {
  0% { text-shadow: 0 0 5px rgba(245, 108, 108, 0); }
  50% { text-shadow: 0 0 5px rgba(245, 108, 108, 0.8); }
  100% { text-shadow: 0 0 5px rgba(245, 108, 108, 0); }
}

.alert-heading {
  animation: alert-heading 1.5s infinite;
}

/* 导航路径样式 */
.navigation-polyline {
  stroke-dasharray: 15, 10;
  animation: path-flow 1s linear infinite;
}

@keyframes path-flow {
  from { stroke-dashoffset: 25; }
  to { stroke-dashoffset: 0; }
}

/* 进度条动画 */
.el-progress-bar__inner {
  transition: width 0.3s ease-out;
}
/* end */

/* coco 高德 */
/* 地图容器样式 */
#amap-container {
  border-radius: 4px;
  border: 1px solid #ebeef5;
}

/* 导航信息面板样式 */
#amap-panel {
  background: white;
  padding: 10px;
  border-radius: 4px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
  font-size: 14px;
}

/* 弹窗内容区域调整 */
:deep(.el-dialog__body) {
  padding: 10px 20px !important;
}

/**coco */
/* 导航按钮 */
.navigation-container {
  display: flex;
  justify-content: center;
  padding: 20px;
  margin: 30px 0;
}

.center-button {
  width: 240px;
  height: 50px;
  font-size: 16px;
}

/* 直接染色红色标记样式 */
.leaflet-marker-icon.alert-marker {
  filter: 
    hue-rotate(290deg) 
    saturate(500%)
    drop-shadow(0 0 2px rgba(255,0,0,0.5)) !important;
  position: relative;
  z-index: 1000;
}

.no-border {
  border: none;
}

#aside-scrollbar {
  height: 90vh;
}

#map {
  height: 98%;
  width: 98%;
  margin: 0;
  /* border: 10px solid rgb(225, 184, 191); */
}

#main-container {
  height: 98vh;
  width: 98vw;
}

#main {
  height: 100%;
  width: 100%;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 0;
}

#mainAside {
  height: 95vh;
}

#main-row {
  height: 100%;
  width: 100%;
  padding: 0;
}

#aside-col {
  width: 100%;
  height: 95%;
  padding-left: 10px;
}

#cameraMenu {
  height: 95%;
}

.cameraHeader {
  padding: 0px;
  height: 5px;
}

.img-container {
  width: 98%;
  height: 98%;
  padding: 0;
  position: relative;
}

#CameraButton {
  top: 250px;
  left: 250px;
  position: absolute;
  border: none;
  cursor: pointer;
  z-index: 10; /* 确保按钮在 Canvas 上面 */
  /* transform: translate(-50%, -50%); */
}

/* 导航栏中间占位符 */
.flex-grow {
  flex-grow: 1;
}

/* ::v-deep .el-menu--vertical .el-menu-item:hover {
  color: #409eff;
  background-color: #ffffff !important;
  border-radius: 15px;
} */

/* ::v-deep .el-menu--vertical .el-menu-item.is-active {
  background-color: #f0f8ff !important;
  border-radius: 15px;
} */

/* ::v-deep .el-menu--horizontal .el-menu-item.is-active {
  background-color: #ffffff !important;
} */

#video {
  border-radius: 4px;
  margin-bottom: 10px;
  width: 100%;
  height: auto;
  object-fit: contain;
}

#detection {
  border-radius: 4px;
  margin-bottom: 10px;
  border: 1px solid #ebeef5;
}

.image-group {
  display: grid;
  grid-template-columns: repeat(1, 1fr);
  gap: 10px;
  padding: 10px;
}

.fall-image {
  width: 100%;
  border-radius: 4px;
  cursor: pointer;
  transition: transform 0.2s;
}

.fall-image:hover {
  transform: scale(1.02);
}

.record-card {
  margin-bottom: 10px;
}

.record-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.record-images {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  margin-top: 10px;
}

.image-wrapper {
  position: relative;
  width: 100%;
  aspect-ratio: 4/3;
  overflow: hidden;
  border-radius: 4px;
  background-color: #f5f7fa;
}

.fall-image {
  width: 100%;
  height: 100%;
}

.image-error,
.image-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #909399;
  font-size: 14px;
}

.image-error .el-icon,
.image-loading .el-icon {
  font-size: 24px;
  margin-bottom: 8px;
}

.fall-image:hover {
  transform: scale(1.05);
}

.record-buttons {
  display: flex;
  flex-direction: column;
  width: 100%;
  gap: 10px;
  align-items: flex-end;
  justify-content: center;
}

.record-buttons .el-button {
  width: 100%;
}

/* 分析弹窗样式 */
.analysis-popover {
  max-width: 350px;
}

.analysis-content {
  padding: 5px;
}

.analysis-loading {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.loading-text {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-top: 10px;
  color: #409eff;
}

.analysis-result {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.analysis-result h4 {
  margin: 0;
  padding-bottom: 8px;
  border-bottom: 1px solid #ebeef5;
  color: #303133;
}

.analysis-item {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.analysis-item .label {
  font-weight: bold;
  color: #606266;
}

.analysis-conclusion {
  line-height: 1.5;
  color: #606266;
  text-align: justify;
}

.suggestions-list {
  margin: 0;
  padding-left: 16px;
  color: #606266;
}

.suggestions-list li {
  margin-bottom: 5px;
}

.analysis-error {
  min-height: 150px;
  display: flex;
  justify-content: center;
  align-items: center;
}

/* 覆盖element-plus进度条样式 */
:deep(.el-progress-bar__inner) {
  transition: width 0.8s ease;
}

</style>
