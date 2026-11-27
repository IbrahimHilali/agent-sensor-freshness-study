#!/usr/bin/env bash
# Run one ROS 2 configuration (subscriber and publisher) inside ros:jazzy-ros-base.
# Usage: ros2run.sh MODE RATE OUT_DIR OUT_NAME PP_SRC
set -eo pipefail
mode=$1 rate=$2 out=$3 name=$4 src=$5
here=$(cd "$(dirname "$0")" && pwd)
docker run --rm --network host --ipc host -e ROS_DOMAIN_ID=$((RANDOM % 100 + 1)) \
  -e ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST \
  -v "$here":/h:ro -v "$src":/pp:ro -v "$out":/out ros:jazzy-ros-base bash -c "
    source /opt/ros/jazzy/setup.bash
    export PYTHONPATH=/pp:\$PYTHONPATH
    python3 /h/pubsub.py sub ros2 $mode $rate /out/$name ready=/tmp/ready &
    for i in \$(seq 100); do [ -f /tmp/ready ] && break; sleep 0.1; done
    python3 /h/pubsub.py pub ros2 $mode $rate
    wait || true"
