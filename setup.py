# SPDX-FileCopyrightText: 2026 Seiya Fukushima
# SPDX-License-Identifier: MIT

import os
from glob import glob

from setuptools import find_packages, setup

package_name = 'sector_delta'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Seiya Fukushima',
    maintainer_email='seiya.motor31@gmail.com',
    description='Publishes the time delta against the theoretical best lap',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'sector_delta = sector_delta.sector_delta_node:main',
            'demo_sector_publisher = sector_delta.demo_sector_publisher:main',
        ],
    },
)
