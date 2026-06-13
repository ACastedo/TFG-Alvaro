from launch import LaunchDescription
from launch.actions import ExecuteProcess

def generate_launch_description():
    print("=== ARRANQUE SISTEMA DE VISIÓN LIGERO - TFG ÁLVARO ===")

    camara_5g_node = ExecuteProcess(
        cmd=['python3', '/root/scripts/camara_5g.py'],
        output='screen'
    )

    return LaunchDescription([
        camara_5g_node
    ])
