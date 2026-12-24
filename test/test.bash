#!/bin/bash
# SPDX-FileCopyrightText: 2026 Seiya Fukushima
# SPDX-License-Identifier: MIT

dir=~
[ "$1" != "" ] && dir="$1"   # 引数があれば、ros2_ws のある場所にする

cd "$dir/ros2_ws" || exit 1
source /opt/ros/jazzy/setup.bash
colcon build --packages-select sector_delta || exit 1
source install/setup.bash

# 1. 計算部分の単体テスト
python3 -m pytest src/sector_delta/test/test_delta_calculator.py || exit 1

# 2. launch でノードを起動し、delta が配信されることを確認
timeout 20 ros2 launch sector_delta demo.launch.py > /tmp/sector_delta_launch.log 2>&1
cat /tmp/sector_delta_launch.log
grep 'delta: ' /tmp/sector_delta_launch.log || exit 1

# 3. 不正なセクター番号と reset サービスで、ノードが落ちないことを確認
#    (バックグラウンドのプロセスは SIGINT を無視するので、直接起動して SIGTERM で止める)
./install/sector_delta/lib/sector_delta/sector_delta > /tmp/sector_delta_node.log 2>&1 &
pid=$!
sleep 3
timeout 30 ros2 topic pub --once /sector std_msgs/msg/UInt8 "{data: 9}"
timeout 30 ros2 service call /reset std_srvs/srv/Empty
sleep 1
kill $pid
wait $pid 2>/dev/null
cat /tmp/sector_delta_node.log
grep 'sector must be in 1..3: 9' /tmp/sector_delta_node.log || exit 1
grep 'Reset sector bests' /tmp/sector_delta_node.log || exit 1

exit 0
