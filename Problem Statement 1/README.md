# Kitchen Prep Time (KPT) Signal Fusion Architecture

This repository contains the implementation of the 5-layer KPT Signal Fusion architecture, designed to reconstruct the true food readiness time by intelligently fusing multiple independent signals.

The core premise shifts the dispatch problem from a "pure machine learning modeling" approach to a "signal quality and fusion" approach—similar to sensor fusion in autonomous vehicles.

## Architecture

The logic is built across 5 distinct layers in the `src/` directory:

1.  **Layer 1: Data Sources (`data_sources.py`)**
    *   Simulates the incoming raw signals including rider telemetry (pickup vs timestamp), merchant behavior patterns (accept latency, backlog), order items, and area-wide neighbor signals.
2.  **Layer 2: Signal Reliability Engine (`signal_reliability.py`)**
    *   Tracks historical merchant bias (whether they tap early or late) and detects real-time kitchen overload by observing behavioral spikes like delayed order acceptance. 
3.  **Layer 3: Feature Store (`feature_store.py`)**
    *   Retrieves historical records, calculates an intrinsic order complexity score (1-10 depending on item category), and derives non-merchant hidden load penalties (nearby dense riders, weather).
4.  **Layer 4: KPT Prediction Model (`kpt_model.py`)**
    *   The core fusion engine. It weights independent readiness signals (Hardware shelf sensors vs. QR Scans vs. raw merchant taps) based on their proven confidence, down-weighting merchants with high historical bias.
5.  **Layer 5: Dispatch Optimizer (`dispatch_optimizer.py`)**
    *   Uses the corrected KPT to recommend a dispatch time that minimizes rider dwell time at the restaurant.

### Core Orchestrator
The `pipeline.py` script ties these layers together to run a full end-to-end simulation of an order, demonstrating the baseline KPT error compared to the newly fused KPT.

## Running the Simulation

This project relies purely on standard Python libraries. No external dependencies (like `pandas` or `numpy`) are required to demonstrate the architecture!

To run the full simulation locally:

```bash
python src/pipeline.py
```

*This will output a logged workflow showing the baseline merchant KPT vs the corrected KPT derived via the signal fusion engine.*

## Running Unit Tests

The functionality of the individual fusion models, complexity scoring, and bias tracking are verified via unit tests. To run them:

```bash
python -m unittest discover -s tests
```
