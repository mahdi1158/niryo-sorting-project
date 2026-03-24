from setuptools import find_packages, setup

package_name = 'niryo_decision'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),

    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],

    install_requires=['setuptools'],
    zip_safe=True,

    maintainer='mahdi',
    maintainer_email='mahdi@todo.todo',
    description='Decision node for Niryo sorting system',
    license='Apache License 2.0',

    entry_points={
        'console_scripts': [
            'decision_node = niryo_decision.decision_node:main',
        ],
    },
)