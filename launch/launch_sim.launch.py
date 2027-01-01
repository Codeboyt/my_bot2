import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch_ros.actions import Node


def generate_launch_description():

    package_name = 'my_bot2'

    pkg_path = get_package_share_directory(package_name)

    # --------------------------------------------------
    # 1. Define the robots we want to spawn
    # --------------------------------------------------

    robots = [
        {
            'name': 'robot_a_1',
            'model': 'robot_a',
            'x': '0.0',
            'y': '0.0',
        },
        {
            'name': 'robot_a_2',
            'model': 'robot_a',
            'x': '1.0',
            'y': '0.0',
        },
        {
            'name': 'robot_a_3',
            'model': 'robot_a',
            'x': '2.0',
            'y': '0.0',
        },
    ]

    # --------------------------------------------------
    # 2. Start Gazebo
    # --------------------------------------------------

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('gazebo_ros'),
                'launch',
                'gazebo.launch.py'
            )
        )
    )

    # --------------------------------------------------
    # 3. Prepare robot state publishers and spawners
    # --------------------------------------------------

    robot_launches = []

    for robot in robots:

        name = robot['name']
        model = robot['model']

        # Start the robot state publisher using rsp.launch.py
        rsp = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    pkg_path,
                    'launch',
                    'rsp.launch.py'
                )
            ),
            launch_arguments={
                'use_sim_time': 'true',
                'robot_model': model,
                'robot_name': name,
            }.items()
        )

        # Spawn the robot into Gazebo
        spawn_entity = Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=[
                '-topic', f'/{name}/robot_description',
                '-entity', name,
                '-robot_namespace', f'/{name}',
                '-x', robot['x'],
                '-y', robot['y'],
                '-z', '0.1',
            ],
            output='screen'
        )

        robot_launches.append(rsp)
        robot_launches.append(spawn_entity)

    # --------------------------------------------------
    # 4. Launch everything
    # --------------------------------------------------

    return LaunchDescription([
        gazebo,
        *robot_launches
    ])