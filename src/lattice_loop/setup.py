from glob import glob

from setuptools import find_packages, setup

package_name = 'lattice_loop'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/config', glob('config/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='lattice loop',
    maintainer_email='booksrcool11@gmail.com',
    description='PRMM state-lattice loop nodes (no Gazebo).',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'perception_stub = lattice_loop.perception_stub_node:main',
            'planner = lattice_loop.planner_node:main',
            'controller = lattice_loop.controller_node:main',
            'bicycle_sim = lattice_loop.bicycle_sim:main',
            'run_monitor = lattice_loop.run_monitor:main',
            'prmmviz_bridge = lattice_loop.prmmviz_bridge:main',
        ],
    },
)
