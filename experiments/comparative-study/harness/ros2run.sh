#!/usr/bin/env bash
# Run one ROS 2 configuration (subscribers and publisher) inside ros:jazzy-ros-base.
# Usage: ros2run.sh MODE RATE OUT_DIR OUT_NAME PP_SRC [SUBS] [SECURE]
#   SUBS    number of subscribers (default 1); subscriber i writes OUT_NAME with .json -> .s<i>.json when SUBS>1
#   SECURE  1 = SROS2 (DDS-Security: authentication, encryption, access control), strategy Enforce
set -eo pipefail
mode=$1 rate=$2 out=$3 name=$4 src=$5 subs=${6:-1} secure=${7:-0}
here=$(cd "$(dirname "$0")" && pwd)
docker run --rm --network host --ipc host -e ROS_DOMAIN_ID=$((RANDOM % 100 + 1)) \
  -e ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST \
  -v "$here":/h:ro -v "$src":/pp:ro -v "$out":/out ros:jazzy-ros-base bash -c "
    source /opt/ros/jazzy/setup.bash
    export PYTHONPATH=/pp:\$PYTHONPATH
    if [ $secure = 1 ]; then
      ros2 security create_keystore /tmp/ks >/dev/null
      ros2 security create_enclave /tmp/ks /msp_bench_pub >/dev/null
      for i in \$(seq 0 \$(($subs - 1))); do ros2 security create_enclave /tmp/ks /msp_bench_sub\$i >/dev/null; done
      export ROS_SECURITY_KEYSTORE=/tmp/ks ROS_SECURITY_ENABLE=true ROS_SECURITY_STRATEGY=Enforce
    fi
    for i in \$(seq 0 \$(($subs - 1))); do
      f=$name; [ $subs -gt 1 ] && f=\${f%.json}.s\$i.json
      ROS_SECURITY_ENCLAVE_OVERRIDE=/msp_bench_sub\$i python3 /h/pubsub.py sub ros2 $mode $rate /out/\$f name=\$i ready=/tmp/ready\$i &
    done
    for i in \$(seq 0 \$(($subs - 1))); do
      for t in \$(seq 200); do [ -f /tmp/ready\$i ] && break; sleep 0.1; done
    done
    ROS_SECURITY_ENCLAVE_OVERRIDE=/msp_bench_pub python3 /h/pubsub.py pub ros2 $mode $rate subs=$subs
    wait || true"
