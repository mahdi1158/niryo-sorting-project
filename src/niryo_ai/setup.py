from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'niryo_ai'

setup(
    name=package_name,
    version='0.0.0',

    packages=find_packages(exclude=['test']),

    # ✅ Install non-Python files (VERY IMPORTANT)
    data_files=[
        # ROS2 package index
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),

        # Package manifest
        ('share/' + package_name, ['package.xml']),

        # Launch files
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*.py')),

        # Config files
        (os.path.join('share', package_name, 'config'),
            glob('config/*.yaml')),

        # Model files (.pth)
        (os.path.join('share', package_name, 'models'),
            glob('models/*.pth')),
    ],

    # ✅ Dependencies
    install_requires=[
        'setuptools',
        'torch',
        'torchvision',
        'opencv-python',
        'numpy',
        'PyYAML',
    ],

    zip_safe=True,

    maintainer='mahdi',
    maintainer_email='mahdi@todo.todo',

    description='Niryo Ned2 anomaly detection AI node using ResNet autoencoder',

    license='Apache License 2.0',

    tests_require=['pytest'],

    # ✅ ROS2 executable
    entry_points={
        'console_scripts': [
            'anomaly_node = niryo_ai.inference_node:main',
            'sim_ai_node = niryo_ai.simulated_ai_node:main',  # simulation
        ],
    },
)