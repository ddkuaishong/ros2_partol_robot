# 自动巡逻机器人 (Auto Patrol Robot)

基于 ROS2 Humble 的自动巡逻机器人系统，支持语音播报和图像记录功能。

## 功能特性

- 🚀 **自动导航巡逻**：按照预设目标点自动巡逻
- 🗣️ **语音播报**：到达目标点时自动语音播报
- 📷 **图像记录**：在目标点自动拍照保存
- 🗺️ **SLAM 导航**：基于 Nav2 的导航框架

## 项目结构

```
chapter7_ws/
├── src/
│   ├── autopartol_interfaces/    # 自定义接口（语音服务）
│   │   └── srv/
│   │       └── SpeechText.srv    # 语音服务定义
│   ├── autopartol_robot/         # 主功能包
│   │   ├── launch/
│   │   │   └── autopartol.launch.py    # 启动文件
│   │   ├── config/
│   │   │   └── partol_config.yaml      # 配置文件
│   │   └── autopartol_robot/
│   │       ├── partol_node.py    # 巡逻节点
│   │       └── speaker.py        # 语音节点
│   └── ...
├── build/                        # 编译目录
├── install/                      # 安装目录
└── log/                          # 日志目录
```

## 依赖安装

### 系统依赖
```bash
# ROS2 Humble
sudo apt install ros-humble-desktop

# Nav2 导航框架
sudo apt install ros-humble-nav2-bringup

# 语音合成
sudo apt install espeak-ng
pip3 install pyttsx3

# 图像处理
pip3 install opencv-python
```

### ROS2 依赖
```bash
# 接口生成工具
sudo apt install ros-humble-rosidl-default-generators
sudo apt install ros-humble-rosidl-default-runtime
```

## 编译构建

```bash
cd ~/chapter7/chapt7_ws

# 编译所有包
colcon build

# 或只编译特定包
colcon build --packages-select autopartol_interfaces autopartol_robot

# 加载环境
source install/setup.bash
```

## 使用方法

### 1. 启动仿真环境（Gazebo）
```bash
ros2 launch bot_description gazebo_sim.launch.py
```

### 2. 启动导航和巡逻
```bash
# 启动巡逻系统（包含语音和图像功能）
ros2 launch autopartol_robot autopartol.launch.py
```

### 3. 单独测试语音服务
```bash
# 启动语音节点
ros2 run autopartol_robot speaker

# 调用语音服务
ros2 service call /speech_text autopartol_interfaces/SpeechText '{text: "你好"}'
```

## 配置文件

编辑 `autopartol_robot/config/partol_config.yaml`：

```yaml
partol_node:
  ros__parameters:
    # 初始位置 [x, y, yaw]
    initial_point: [0.0, 0.0, 0.0]
    
    # 目标点列表 [x1, y1, yaw1, x2, y2, yaw2, ...]
    target_points: [0.0, 0.0, 0.0, 1.0, 1.0, 1.57, 4.5, 1.5, 1.57]
    
    # 图像保存路径
    img_save_path: '/home/chaoyu/images'
```

## 话题和服务

### 发布的话题
- `/cmd_vel` - 机器人速度指令
- `/rosout` - 日志输出

### 订阅的话题
- `/camera_sensor/image_raw` - 相机图像
- `/scan` - 激光雷达数据
- `/odom` - 里程计数据

### 服务
- `/speech_text` - 语音播报服务 (autopartol_interfaces/SpeechText)

## 常见问题

### 1. 语音服务调用卡住
**问题**：调用 `/speech_text` 服务时无响应

**解决**：检查 `espeak-ng` 是否安装：
```bash
sudo apt install espeak-ng
```

### 2. 图像保存失败
**问题**：提示"没有图像数据"

**解决**：
1. 检查相机话题是否有数据：
   ```bash
   ros2 topic hz /camera_sensor/image_raw
   ```
2. 确保图像保存路径存在且有写入权限

### 3. 导航失败
**问题**：机器人不移动或导航失败

**解决**：
1. 确认 Nav2 已正确启动
2. 检查目标点是否在地图范围内
3. 查看导航日志：
   ```bash
   ros2 topic echo /rosout | grep partol
   ```

## 开发说明

### 添加新的目标点
在配置文件中添加 `[x, y, yaw]` 坐标：
```yaml
target_points: [x1, y1, yaw1, x2, y2, yaw2, x3, y3, yaw3]
```

### 修改语音播报内容
编辑 `partol_node.py` 中的 `speech_text()` 调用：
```python
self.speech_text('自定义播报内容')
```

## 作者

- **chaoyu** - 初始开发

## 许可证

TODO: 添加许可证信息

## 致谢

- ROS2 社区
- Nav2 导航框架
- Gazebo 仿真平台
