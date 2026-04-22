from geometry_msgs.msg import PoseStamped,Pose
from nav2_simple_commander.robot_navigator import BasicNavigator,TaskResult
import rclpy
from rclpy.node import Node
import rclpy.time
from tf2_ros import TransformListener, Buffer
from tf_transformations import euler_from_quaternion,quaternion_from_euler
import math
from autopartol_interfaces.srv import SpeechText
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import os
class PartolNode(BasicNavigator):
    def __init__(self,node_name='partol_node'):
        super().__init__(node_name)
        self.declare_parameter('initial_point',[0.0, 0.0, 0.0])
        self.declare_parameter('target_points',[0.0, 0.0, 0.0, 1.0, 1.0, 1.57])
        self.declare_parameter('img_save_path','')
        self.initial_point_ = self.get_parameter('initial_point').value
        self.target_points_ = self.get_parameter('target_points').value
        self.img_save_path_ = self.get_parameter('img_save_path').value
        self.nav = BasicNavigator()
        self.buffer_ = Buffer()
        self.listener_ = TransformListener(self.buffer_, self)
        self.speech_client_ = self.create_client(SpeechText,'speech_text')
        self.cv_bridge = CvBridge()
        self.latest_img_ = None
        self.img_sub_ = self.create_subscription(Image,'/camera_sensor/image_raw',self.img_callback,1)
    def img_callback(self,msg):
        self.latest_msg_ = msg
    def record_img(self):
        if self.latest_img_ is not None:
            try:
                result = self.buffer_.lookup_transform(
                    "map", "base_link",
                    rclpy.time.Time(),
                    rclpy.time.Duration(seconds=1)
                )
                x = result.transform.translation.x
                y = result.transform.translation.y
                import os
                cv_image = self.cv_bridge_.imgmsg_to_cv2(self.latest_img_)
                if self.img_save_path_ and not os.path.exists(self.img_save_path_):
                    os.makedirs(self.img_save_path_)
                filename = f'{self.img_save_path_}/img_{x:3.2f}_{y:3.2f}.png'
                cv2.imwrite(filename, cv_image)
                self.get_logger().info(f'保存图像: {filename}')
            except Exception as e:
                self.get_logger().error(f'保存图像失败: {str(e)}')
        else:
            self.get_logger().warn('没有图像数据')

            
    def get_pose_by_xyyaw(self, x, y, yaw):
        pose = PoseStamped()
        pose.header.frame_id = 'map'
        pose.pose.position.x = x
        pose.pose.position.y = y
        quat = quaternion_from_euler(0,0,yaw)
        pose.pose.orientation.x = quat[0]
        pose.pose.orientation.y = quat[1]
        pose.pose.orientation.z = quat[2]
        pose.pose.orientation.w = quat[3]
        return pose
    def init_robot_pose(self):
        self.initial_point_ = self.get_parameter('initial_point').value 
        init_pose = self.get_pose_by_xyyaw(self.initial_point_[0],self.initial_point_[1],self.initial_point_[2])
        self.nav.setInitialPose(init_pose)
        self.nav.waitUntilNav2Active()
    def get_target_points(self):
        points = []
        self.target_points_ = self.get_parameter('target_points').value
        for index in range(int(len(self.target_points_)/3)):
            x = self.target_points_[index*3]
            y = self.target_points_[index*3+1]
            yaw = self.target_points_[index*3+2]
            points.append([x,y,yaw])
            self.get_logger().info(f"获取到目标点{index}->{x},{y},{yaw}")
        return points
    def nav_to_pose(self,target_point):
        self.goToPose(target_point)
        while not self.isTaskComplete():
            feedback = self.getFeedback()
            self.get_logger().info(f'剩余距离:{feedback.distance_remaining}')
        result = self.getResult()
        self.get_logger().info(f'导航结果:{result}')
    def get_current_pose(self):
        while rclpy.ok():
            try:
                result = self.buffer_.lookup_transform("map", "base_link", 
                                    rclpy.time.Time(seconds=0), rclpy.time.Duration(seconds=1))
                transform = result.transform
                self.get_logger().info(f"平移:{transform.translation}")
                return transform
            except Exception as e:
                self.get_logger().warn(f"不能够获取坐标变换，原因: {str(e)}")
    def speech_text(self,text):
        while not self.speech_client_.wait_for_service(timeout_sec=1.0): 
            self.get_logger().info('语音服务未上线，等待中...   ')
            request = SpeechText.Request()
            request.text = text
            future = self.speech_client_.call_async(request)
            rclpy.spin_until_future_complete(self, future)
            if future.result() is not None:
                response = future.result
                if response.result == True:
                    self.get_logger().info(f'语音合成成功{text}')
                else:
                    self.get_logger().warn(f'语音合成失败{text}')
            else:
                self.get_logger().warn(f'语音合成服务响应失败{text}')
def main(args=None):
    rclpy.init(args=args)    
    partol = PartolNode()
    partol.speech_text('正在准备初始化位置')
    partol.init_robot_pose()
    partol.speech_text('位置初始化完成')
    while rclpy.ok():
        points = partol.get_target_points()
        for point in points:
            x,y,yaw = point[0],point[1],point[2]
            target_pose = partol.get_pose_by_xyyaw(x,y,yaw)
            partol.speech_text(f'正在准备前往{x},{y}目标点')
            partol.nav_to_pose(target_pose)
            partol.speech_text(f'已经到达目标点{x},{y},正在准备记录图像')
            partol.record_img()
            partol.speech_text(f'图像记录完成')
    rclpy.shutdown()


