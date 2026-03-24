from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'niryo_vision'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),

    data_files=[
        # REQUIRED for ROS2
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),

        # Include launch files
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*.py')),

        # Include config files (optional but good practice)
        (os.path.join('share', package_name, 'config'),
            glob('config/*.yaml')),
    ],

    install_requires=[
        'setuptools',
        'opencv-python',
        'numpy'
    ],

    zip_safe=True,

    maintainer='mahdi',
    maintainer_email='mahdi@todo.todo',

    description='Niryo vision node (camera bridge for AI pipeline)',
    license='Apache License 2.0',

    tests_require=['pytest'],

    entry_points={
        'console_scripts': [
            # 🔥 THIS IS CRITICAL
            'vision_node = niryo_vision.vision_node:main',
            'dummy_camera = niryo_vision.dummy_camera:main',
        ],
    },
)