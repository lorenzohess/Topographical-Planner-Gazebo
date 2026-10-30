from glob import glob

from setuptools import find_packages, setup

package_name = 'lattice_loop_gz'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/scripts', glob('scripts/*')),
        ('share/' + package_name + '/urdf', glob('urdf/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='lattice loop',
    maintainer_email='booksrcool11@gmail.com',
    description='Gazebo side of the lattice loop.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'gz_stepper = lattice_loop_gz.stepper:main',
            'slide_test = lattice_loop_gz.slide_test:main',
            'rock_cases = lattice_loop_gz.rock_cases:main',
            'rock_survey = lattice_loop_gz.rock_survey:main',
        ],
    },
)
