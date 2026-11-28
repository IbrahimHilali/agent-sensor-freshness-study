"""Phase 2 matrix (PROTOCOL.md, Phase 2): conditions plain | tls | fanout3 | loss1.

Usage: python3 run2.py OUT_DIR [reps] [rates...]
Results: OUT_DIR/<config>__<condition>__<rate>__r<rep>[.s<i>].json
"""
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PP_SRC = os.environ.get("PP_SRC", "/home/user/physical-protocols/src")
ENV = dict(os.environ, PYTHONPATH=PP_SRC)
PY = sys.executable
TLS = "/tmp/msp-bench-tls"     # world-readable copy: Mosquitto drops privileges
CONFIGS = [("C2-MQTT", "mqtt"), ("C2-Zenoh", "zenoh"), ("C2-ROS2", "ros2"), ("C3-MPCC", "mpcc")]
CONDITIONS = ["plain", "tls", "fanout3", "loss1"]
LOSS_RULES = [
    ["-p", "tcp", "--dport", "7700:8999"],
    ["-p", "tcp", "--sport", "7700:8999"],
    ["-p", "udp", "--dport", "7400:33000"],
]


def iptables(action):
    for rule in LOSS_RULES:
        subprocess.run(["iptables", action, "INPUT", "-i", "lo", *rule, "-m", "statistic",
                        "--mode", "random", "--probability", "0.01", "-j", "DROP"], check=True)


def make_tls():
    if os.path.exists(os.path.join(TLS, "client.key")):
        return
    os.makedirs(TLS, exist_ok=True)
    sh = f"""
cd {TLS}
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout ca.key -out ca.pem -days 30 -subj /CN=bench-ca
for r in server client; do
  openssl req -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout $r.key -out $r.csr -subj /CN=$r
  printf 'subjectAltName=IP:127.0.0.1,DNS:localhost\\nbasicConstraints=CA:FALSE\\nextendedKeyUsage=serverAuth,clientAuth\\n' > $r.ext
  openssl x509 -req -in $r.csr -CA ca.pem -CAkey ca.key -CAcreateserial -out $r.pem -days 30 -extfile $r.ext
done
chmod 755 . ; chmod 644 *"""
    subprocess.run(["bash", "-c", sh], check=True, capture_output=True)


def wait_file(path, timeout=20):
    t0 = time.monotonic()
    while not os.path.exists(path) and time.monotonic() - t0 < timeout:
        time.sleep(0.05)


def run_one(transport, cond, rate, out, port):
    tmp = tempfile.mkdtemp()
    nsubs = 3 if cond == "fanout3" else 1
    tls = [f"tls={TLS}"] if cond == "tls" else []
    outs = [out] if nsubs == 1 else [out[:-5] + f".s{i}.json" for i in range(nsubs)]
    if transport == "ros2":
        subprocess.run([os.path.join(HERE, "ros2run.sh"), "msp", str(rate), os.path.dirname(out),
                        os.path.basename(out), PP_SRC, str(nsubs), "1" if cond == "tls" else "0"],
                       timeout=240, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return outs
    broker = None
    if transport == "mqtt":
        conf = os.path.join(tmp, "mq.conf")
        with open(conf, "w") as f:
            f.write(f"listener {port} 127.0.0.1\nallow_anonymous true\nmax_queued_messages 1000\n"
                    "max_inflight_messages 1000\npersistence false\n")
            if cond == "tls":
                f.write(f"cafile {TLS}/ca.pem\ncertfile {TLS}/server.pem\nkeyfile {TLS}/server.key\n"
                        "require_certificate true\ntls_version tlsv1.3\n")
        broker = subprocess.Popen(["mosquitto", "-c", conf], stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL)
        time.sleep(0.5)
    subs = []
    sub_ports = [port] * nsubs if transport == "mqtt" else [port + 1 + i for i in range(nsubs)]
    for i in range(nsubs):
        ready = os.path.join(tmp, f"ready{i}")
        subs.append((subprocess.Popen(
            [PY, os.path.join(HERE, "pubsub.py"), "sub", transport, "msp", str(rate), outs[i],
             f"port={sub_ports[i]}", f"ready={ready}", *tls], env=ENV,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL), ready))
    for _, ready in subs:
        wait_file(ready)
    if transport == "zenoh":
        time.sleep(1.0)
    pub_opts = [f"port={port}"] if transport == "mqtt" else [
        "ports=" + ",".join(str(p) for p in sub_ports)]
    try:
        subprocess.run([PY, os.path.join(HERE, "pubsub.py"), "pub", transport, "msp", str(rate),
                        *pub_opts, *tls], env=ENV, timeout=150, check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for p, _ in subs:
            p.wait(timeout=90)
    finally:
        for p in [s for s, _ in subs] + [broker]:
            if p and p.poll() is None:
                p.kill()
        shutil.rmtree(tmp, ignore_errors=True)
    return outs


def main():
    out_dir = sys.argv[1]
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    rates = [int(r) for r in sys.argv[3:]] or [1000, 5000]
    os.makedirs(out_dir, exist_ok=True)
    make_tls()
    rng = random.Random(20261128)
    port = 7700
    cells = [(c, cond) for c in CONFIGS for cond in CONDITIONS]
    for rep in range(1, reps + 1):
        for rate in rates:
            order = cells[:]
            rng.shuffle(order)
            for (name, transport), cond in order:
                out = os.path.join(out_dir, f"{name}__{cond}__{rate}__r{rep}.json")
                port = 7700 + (port - 7700 + 10) % 1200
                t0 = time.monotonic()
                ok = False
                for attempt in (1, 2):   # re-run once only if a process failed to produce results
                    if cond == "loss1":
                        iptables("-A")
                    try:
                        outs = run_one(transport, cond, rate, out, port)
                    except subprocess.TimeoutExpired:
                        outs = []
                    finally:
                        if cond == "loss1":
                            iptables("-D")
                    ok = bool(outs) and all(os.path.exists(o) for o in outs)
                    if ok:
                        break
                    with open(os.path.join(out_dir, "failures.log"), "a") as f:
                        f.write(f"{name} {cond} {rate} r{rep} attempt {attempt}: missing results\n")
                    port = 7700 + (port - 7700 + 10) % 1200
                print(f"r{rep} {rate:>5}/s {name:<9} {cond:<8} {time.monotonic() - t0:5.1f}s "
                      f"{'ok' if ok else 'FAILED'}", flush=True)


if __name__ == "__main__":
    main()
