from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    print("=== ARRANQUE SENSOR LIDAR RPLIDAR - TFG ÁLVARO ===")

    lidar_node = Node(
        package='sllidar_ros2',
        executable='sllidar_node',
        name='sllidar_node',
        parameters=[{
            'serial_port': '/dev/rplidar',
            'serial_baudrate': 115200,
            'frame_id': 'laser_link',
            'inverted': False,
            'angle_compensate': True
        }],
        output='screen'
    )

    return LaunchDescription([
        lidar_node
    ])
