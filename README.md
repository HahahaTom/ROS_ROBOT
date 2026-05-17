# 基于ROS2(TogetheROS.Bot)的激光SLAM麦轮导航小车项目实战 (适配 RDK 平台)

## 1. 项目介绍
本项目适合在 RDK (X3/Ultra/X5) 等高性能平台上实现 SLAM 建图和导航功能。项目已针对 RDK 系统环境进行了适配，移除了 IMU 相关依赖，采用纯轮式里程计与激光雷达融合的方案，简化了硬件连接与软件配置。

## 2. 使用说明

### 2.1 ⚙️ 所需硬件
- **主控**：RDK X3 / RDK Ultra / RDK X5 (已适配 TogetheROS.Bot)
- **雷达**：思岚 A2M12 (或其他兼容 ROS2 的激光雷达)
- **语音模块**：亚博智能 Cl1302 (可选)
- **小车底盘**：麦轮底盘 (含 STM32 驱动)

### 2.2 安装依赖与编译项目
本项目运行于 TogetheROS.Bot (基于 ROS2 Humble) 环境。

| 文件夹📂 | 主要功能🔔 |
|-----------|---------------|
| mc_ws | 麦轮底盘控制系统 (包含里程计发布) |  
| radar_ws | 激光雷达驱动 |
| urdf_mac_ws | 机器人 URDF 模型 (已移除 IMU 定义) |
| slam_nv2_ws | SLAM 建图和导航系统 (已适配无 IMU 环境) |

#### 1. 克隆代码仓库
```bash
cd ~ && git clone <仓库地址>
```

#### 2. 雷达配置
- 确定雷达串口 ID：
```bash
ls /dev/serial/by-id/
```
- 修改 `radar_ws/src/launch/` 下的启动文件，将 `/dev/ttyUSB0` 替换为你的雷达设备 ID。
- 编译并运行：
```bash
source /opt/tros/setup.bash
cd ~/ROS_SLAM/radar_ws
colcon build --symlink-install
source install/setup.bash
ros2 launch rplidar_ros view_rplidar_a2m12_launch.py
```

#### 3. URDF 模型加载
```bash
source /opt/tros/setup.bash
cd ~/ROS_SLAM/urdf_mac_ws
colcon build --symlink-install
source install/setup.bash
ros2 launch urdf_show robot_with_lidar_launch.py
```

#### 4. 底盘控制与里程计 (mc_ws)
- 修改 `mc_ws/src/mc_chassis/mc_chassis/serial_comm_node.py` 中的 STM32 串口 ID。
- 编译并运行：
```bash
source /opt/tros/setup.bash
cd ~/ROS_SLAM/mc_ws
colcon build --symlink-install
source install/setup.bash
ros2 launch mc_chassis text.launch.py
```

#### 5. SLAM 建图与导航 (slam_nv2_ws)
- 确保已安装 Cartographer：
```bash
sudo apt install ros-humble-cartographer ros-humble-cartographer-ros -y
```
- 编译并运行建图：
```bash
source /opt/tros/setup.bash
cd ~/ROS_SLAM/slam_nv2_ws
colcon build --symlink-install
source install/setup.bash
ros2 launch slam_nav2 cartographer_launch.py
```
- 保存地图：
```bash
ros2 run nav2_map_server map_saver_cli -f ~/ROS_SLAM/slam_nv2_ws/src/slam_nav2/maps/my_map
```
- 运行导航：
```bash
ros2 launch slam_nav2 nav2.launch.py
```

## 3. 平台适配说明
- **环境要求**：建议使用 Ubuntu 22.04 + TogetheROS.Bot (Humble)。
- **路径适配**：所有路径已从 `/home/pi/` 适配为当前 RDK 用户常用路径。
- **传感器**：移除了 IMU 滤波相关工作空间，里程计计算已调整为纯轮速解算，Cartographer 配置也同步调整为 `use_imu_data = false`。
