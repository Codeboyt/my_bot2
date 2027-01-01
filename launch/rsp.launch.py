import os
import xacro

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch_ros.actions import Node


def launch_setup(context, *args, **kwargs):

    # Resolve launch arguments
    use_sim_time = LaunchConfiguration('use_sim_time') # LaunchConfiguration('use_sim_time').perform(context).lower() == 'true'
    robot_model = LaunchConfiguration('robot_model').perform(context)
    robot_name = LaunchConfiguration('robot_name').perform(context)

    # Package path
    pkg_path = get_package_share_directory('my_bot2')

    # Robot description path
    xacro_file = os.path.join(
        pkg_path,
        'description',
        'urdf',
        'robots',
        robot_model,
        f'{robot_model}.urdf.xacro'
    )

    # Process Xacro file
    robot_description_config = xacro.process_file(xacro_file).toxml()

    # Robot State Publisher
    node_robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        namespace=robot_name,
        output='screen',
        parameters=[
            {
                'robot_description': robot_description_config,
                'use_sim_time': use_sim_time,
                'frame_prefix': f'{robot_name}/'
            }
        ]
    )

    return [node_robot_state_publisher]


def generate_launch_description():

    return LaunchDescription([

        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use simulation time'),

        DeclareLaunchArgument(
            'robot_model',
            default_value='robot_a',
            description='Robot model to load'),

        DeclareLaunchArgument(
            'robot_name',
            default_value='robot_a',
            description='Unique name for this robot instance'),

        OpaqueFunction(function=launch_setup)
    ])