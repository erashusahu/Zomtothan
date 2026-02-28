# CSAO (Cart-Stage Add-On) Recommender
## Final Submission Report

This document outlines our architectural, analytical, and business framework for the Cart-Stage Add-On Recommender problem. It addresses the 6 core dimensions of the evaluation criteria.

---

### 1. Data Preparation & Feature Engineering (20%)
To realistically represent the messy, real-world reality of food delivery, we generated synthetic data via `src/data_generator.py`. This script captures:
*   **Temporal & City Biases:** Bengaluru spikes heavily between 7 AM - 9 AM (breakfast), while Mumbai shows significant late-night ordering volume (11 PM - 2 AM).
*   **Dietary & Category Traps:** We simulate specific cart drop-offs (e.g., the "Bread-Gravy Trap" where Butter Chicken is added but Naan is missing).
*   **Cold Start Handling:** 5% of all generated data simulates generic 'NEW_USER' IDs. By assigning cluster-inherited embeddings, we prevent the 'empty shelf' problem even for first-time app openers. 
*   **Feature Pipeline:** Our features are retrieved across three latency pipelines: 24h Vertex AI (User DNA), Hourly Redis L1 Cache (Restaurant metrics), and real-time in-memory sequence computations (Cart State).

---

### 2. Ideation & Problem Formulation (15%)
We do not frame this as a traditional static classification or pure Matrix Factorization problem. We frame this as a **Real-Time Sequential Contextual Multi-Objective Ranking** problem. 

*   **Sequential Logic:** The order an item is added to the cart matters. If Biryani is added *after* a drink, the intent differs than if a drink is added *after* Biryani. This is why we rely on sequence-aware models.
*   **Constraints:** To handle the constraint of diversity and fairness, we break the pipeline into two stages: pure candidate retrieval (O(k)), and MT-BST ranking. Hard business rules (e.g. forcing >=1 drink representation and price-variety bounds) are deterministically executed in the final 15ms.

---

### 3. Model Architecture & The "AI Edge" (20%)
**The chosen architecture is a Two-Stage Pipeline utilizing a Multi-Task Behavior Sequence Transformer (MT-BST) supported by an Offline LLM.**

*   **Why MT-BST?:** Standard industry baselines (LightGBM) ignore item-order. Deeper sequence models (DIEN) violate the 240ms latency requirement. A 2-Layer Transformer efficiently captures the cart state interaction at <90ms inference cost. 
*   **The "AI Edge" (Offline LLM Processing):** Instead of manually labeling tens of thousands of menu items, we push the entire restaurant catalog through a Gemini pipeline *offline* to generate 128d semantic Item Embeddings. This correctly positions "Salan" next to "Gravy" in the vector-space mathematically, bypassing the need to wait for sufficient user click behavior to map the relationship.

---

### 4. Model Evaluation & Fine-Tuning Strategy (15%)
Our evaluation methodology rests on strict temporal data splits (train on days 1-21, validate on days 22-28) to prevent lookahead leakage in seasonal ordering shifts.

*   **Primary Offline Metrics:** `NDCG@8` (Ranking quality) and `Expected Calibration Error (ECE)`. 
*   **Why ECE?** Because our revenue re-ranker multiplies price against the probability of add (P-Add). If the model's logits are miscalibrated (saying 90% probability when reality is 10%), the revenue optimization layer will completely fail and over-recommend expensive items.
*   **Fine-Tuning Trade-offs:** To maintain the 240ms P99 SLA, we clamp candidate recall at strictly 80 unique items. 

---

### 5. System Design & Production Readiness (15%)
We achieve a <240ms inference budget via the following strict stage-gates (see `src/csao_pipeline.py`):
1.  **[T+15ms] Hydration:** Parallel fetch from Redis and Vertex AI.
2.  **[T+40ms] Candidate Recall:** *Crucial Innovation:* We execute a *single* Cart-Level ANN FAISS query rather than looping over individual cart items, reducing latency from O(N×k) to O(k). 
3.  **[T+140ms] Scoring:** MT-BST inference on the reduced 80 candidates.
4.  **[T+190ms] Re-Rank & Rules:** Applying contextual bandits and deterministic filters.
5.  **[T+240] Response:** Final payload to UI.

If Redis or the GPU cluster stalls, the system falls back to a 10ms LightGBM popularity-ranker ensuring the user never experiences a checkout blocking freeze.

---

### 6. Business Impact & A/B Testing Design (15%)
By replacing fixed price-weighting with dynamic tiering (Premium users receive a `β = 0.35` multiplier on predicted AOV lift, Budget users receive `β = 0.08`), we maximize **AOV Lift** without triggering the guardrail metric (**Cart Abandonment Rate**).

**A/B Test Design:**
*   Control: Current LightGBM baseline
*   Treatment A: Full MT-BST Pipeline
*   Treatment B: MT-BST Pipeline *without* the LinUCB Bandit layer (to measure if exploration specifically lifts Value-Per-Impression).

We project an AOV lift of +₹22/order, while solving the "cold-start empty shelf" business concern.
