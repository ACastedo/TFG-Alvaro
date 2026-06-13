import os
from ament_index_python.packages import get_package_share_path, get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.substitutions import Command, LaunchConfiguration
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    print("=== ARRANQUE SISTEMA MOTRIZ - TFG ALVARO (REDES 5G/WIFI) ===")

    urdf_path = get_package_share_path('yahboomcar_description') / 'urdf/yahboomcar_R2.urdf.xacro'
    imu_filter_config = os.path.join(get_package_share_directory('yahboomcar_bringup'), 'param', 'imu_filter_param.yaml')
    
    pub_odom_tf_arg = DeclareLaunchArgument('pub_odom_tf', default_value='false',
                                            description='Publicar TF de odom a base_footprint')

    robot_description = ParameterValue(Command(['xacro ', str(urdf_path)]), value_type=str)

    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description}]
    )

    joint_state_publisher_node = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher'
    )

    driver_node = Node(
        package='yahboomcar_bringup',
        executable='Ackman_driver_R2',
    )

    base_node = Node(
        package='yahboomcar_base_node',
        executable='base_node_R2',
        parameters=[{'pub_odom_tf': LaunchConfiguration('pub_odom_tf')}]
    )

    imu_filter_node = Node(
        package='imu_filter_madgwick',
        executable='imu_filter_madgwick_node',
        parameters=[imu_filter_config]
    )

    ekf_node = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            get_package_share_directory('robot_localization'), 'launch', 'ekf_x1_x3_launch.py')])
    )

    delayed_nav_nodes = TimerAction(
        period=5.0,
        actions=[imu_filter_node, ekf_node]
    )

    return LaunchDescription([
        pub_odom_tf_arg,
        robot_state_publisher_node,
        joint_state_publisher_node,
        driver_node,
        base_node,
        delayed_nav_nodes
    ])
