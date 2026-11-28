# Phase 5a/5b verdict

## Zenoh 1000/s
- C1: p99 per session [0.993, 0.839, 0.903] ms; pooled median 0.903 [0.824, 1.166] (96.5% OS-CI); useful 99.43%; invalid 2295; between-session share of log-p99 variance 0% (F=0.50)
- C1J: p99 per session [1.055, 1.63, 0.594] ms; pooled median 1.055 [0.611, 1.400] (96.5% OS-CI); useful 99.44%; invalid 2295; between-session share of log-p99 variance 44% (F=5.01)
- N: p99 per session [0.978, 0.766, 0.977] ms; pooled median 0.909 [0.703, 1.053] (96.5% OS-CI); useful 99.44%; invalid 0; between-session share of log-p99 variance 0% (F=0.40)
- C2: p99 per session [1.234, 1.025, 0.751] ms; pooled median 0.929 [0.722, 1.234] (96.5% OS-CI); useful 99.44%; invalid 0; between-session share of log-p99 variance 50% (F=6.10)
- Q1: C2/C1: s1 1.24 [0.81, 2.30]; s2 1.22 [0.55, 1.79]; s3 0.83 [0.64, 0.94] → **stable pass**
- payload: C1J/C1: s1 1.06 [0.67, 1.29]; s2 1.94 [0.73, 3.03]; s3 0.66 [0.51, 1.38] → **not attributed**
- check: N/C1J: s1 0.93 [0.54, 1.26]; s2 0.47 [0.36, 1.25]; s3 1.64 [0.78, 2.04] → **not attributed**
- frame: C2/N: s1 1.26 [0.92, 3.37]; s2 1.34 [0.75, 1.80]; s3 0.77 [0.62, 1.03] → **no stable frame cost**

## Zenoh 5000/s
- C1: p99 per session [0.627, 0.445, 0.313] ms; pooled median 0.431 [0.313, 0.612] (96.5% OS-CI); useful 99.51%; invalid 10605; between-session share of log-p99 variance 30% (F=3.14)
- C1J: p99 per session [0.496, 0.401, 0.374] ms; pooled median 0.401 [0.333, 0.555] (96.5% OS-CI); useful 99.51%; invalid 10605; between-session share of log-p99 variance 0% (F=0.32)
- N: p99 per session [0.365, 0.69, 0.38] ms; pooled median 0.401 [0.359, 0.690] (96.5% OS-CI); useful 99.51%; invalid 0; between-session share of log-p99 variance 24% (F=2.59)
- C2: p99 per session [0.529, 0.643, 0.608] ms; pooled median 0.608 [0.425, 0.968] (96.5% OS-CI); useful 99.51%; invalid 0; between-session share of log-p99 variance 0% (F=0.12)
- Q1: C2/C1: s1 0.84 [0.44, 2.39]; s2 1.45 [0.81, 2.28]; s3 1.95 [1.03, 5.61] → **unstable**
- payload: C1J/C1: s1 0.79 [0.41, 1.84]; s2 0.90 [0.57, 1.89]; s3 1.19 [0.84, 2.71] → **not attributed**
- check: N/C1J: s1 0.74 [0.45, 1.16]; s2 1.72 [0.65, 2.82]; s3 1.02 [0.45, 2.66] → **not attributed**
- frame: C2/N: s1 1.45 [0.81, 2.84]; s2 0.93 [0.56, 1.90]; s3 1.60 [0.61, 4.61] → **no stable frame cost**

## MQTT 1000/s
- C1: p99 per session [0.988, 0.896, 0.912] ms; pooled median 0.912 [0.803, 1.347] (96.5% OS-CI); useful 99.44%; invalid 2295; between-session share of log-p99 variance 0% (F=0.29)
- C1J: p99 per session [0.933, 1.035, 0.748] ms; pooled median 0.903 [0.718, 1.087] (96.5% OS-CI); useful 99.44%; invalid 2295; between-session share of log-p99 variance 1% (F=1.03)
- N: p99 per session [1.439, 1.01, 0.71] ms; pooled median 1.010 [0.789, 1.439] (96.5% OS-CI); useful 99.44%; invalid 0; between-session share of log-p99 variance 34% (F=3.55)
- C2: p99 per session [1.595, 1.136, 0.834] ms; pooled median 1.066 [0.834, 1.595] (96.5% OS-CI); useful 99.43%; invalid 0; between-session share of log-p99 variance 2% (F=1.08)
- Q1: C2/C1: s1 1.61 [0.71, 2.32]; s2 1.27 [0.73, 6.66]; s3 0.91 [0.54, 1.65] → **unstable**
- payload: C1J/C1: s1 0.94 [0.50, 1.57]; s2 1.16 [0.77, 1.34]; s3 0.82 [0.49, 1.24] → **not attributed**
- check: N/C1J: s1 1.54 [0.82, 2.37]; s2 0.98 [0.85, 1.70]; s3 0.95 [0.70, 1.67] → **not attributed**
- frame: C2/N: s1 1.11 [0.69, 2.02]; s2 1.13 [0.61, 5.91]; s3 1.17 [0.67, 2.12] → **no stable frame cost**

## MQTT 5000/s
- C1: p99 per session [1.14, 1.35, 0.953] ms; pooled median 1.105 [0.953, 1.350] (96.5% OS-CI); useful 99.50%; invalid 10605; between-session share of log-p99 variance 28% (F=2.94)
- C1J: p99 per session [1.422, 1.376, 1.72] ms; pooled median 1.401 [1.164, 2.001] (96.5% OS-CI); useful 99.50%; invalid 10605; between-session share of log-p99 variance 0% (F=0.45)
- N: p99 per session [1.366, 1.328, 1.579] ms; pooled median 1.366 [1.196, 1.579] (96.5% OS-CI); useful 99.48%; invalid 0; between-session share of log-p99 variance 4% (F=1.19)
- C2: p99 per session [2.353, 1.738, 2.069] ms; pooled median 1.783 [1.447, 2.641] (96.5% OS-CI); useful 99.51%; invalid 0; between-session share of log-p99 variance 0% (F=0.52)
- Q1: C2/C1: s1 2.06 [0.83, 4.63]; s2 1.29 [0.69, 1.96]; s3 2.17 [1.33, 22.87] → **stable fail**
- payload: C1J/C1: s1 1.25 [0.76, 4.44]; s2 1.02 [0.54, 1.49]; s3 1.81 [0.76, 3.21] → **not attributed**
- check: N/C1J: s1 0.96 [0.27, 1.19]; s2 0.97 [0.66, 2.78]; s3 0.92 [0.62, 2.18] → **not attributed**
- frame: C2/N: s1 1.72 [0.78, 4.82]; s2 1.31 [0.45, 1.99]; s3 1.31 [0.75, 13.81] → **frame > 1.25 in all sessions**

## 5b durable receiver (D-Zenoh, session 1)
- 100/s: useful 99.60%, p50 0.47 ms, p99 1.16 ms, invalid 0, n=5, useful runs [99.6, 99.0, 99.6, 99.6, 99.4]
- 1000/s: useful 0.00%, p50 1722.28 ms, p99 2749.28 ms, invalid 0, n=5, useful runs [0.0, 0.0, 0.0, 0.0, 0.0]
