# Hardware-Aware Gradient Reduction Benchmark (OpenMP in C)

## Project Overview
This project investigates how different OpenMP synchronization strategies impact performance and scalability for ML-style gradient reduction workloads. 

We simulate gradient accumulation similar to a linear regression training step and compare multiple synchronization mechanisms.

## Implemented Strategies
- Serial baseline
- Atomic updates
- Manual reduction (thread-local accumulation + merge)

## Methodology
Synthetic dataset:
- Samples (N): 1,000,000
- Feature Dimension (D): 64

Benchmarks were executed across varying thread counts:
1, 2, 4, 8, 16

Metrics collected:
- Runtime (seconds)
- Speedup (T₁ / Tₚ)
- Efficiency (Speedup / Threads)

## Key Findings
- Atomic operations introduce significant overhead due to contention
- Manual reduction scales efficiently by minimizing shared-memory synchronization
- Reduction-based strategies outperform frequent shared updates

## How to Run

### Build
```bash
make
