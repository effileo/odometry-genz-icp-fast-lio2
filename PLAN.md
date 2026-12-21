# Execution Plan — Odometry Assignment (Combination 7)

**Student ID:** `UGR/7071/16`  
**Assigned Combination:** **7** (LiDAR Group — *Paper 2 + Paper 4*)  
- **Paper 2:** **GenZ-ICP** (LiDAR only) — Lee et al., *IEEE RA-L* 2024 | ROS 2 repo: `cocel-postech/genz-icp`  
- **Paper 4:** **FAST-LIO2** (LiDAR + IMU) — Xu et al., *IEEE T-RO* 2022 | ROS 2 repo: `SaxionMechatronics/FAST_LIO_ROS2`  
**Environment:** Ubuntu 24.04.5 LTS, ROS 2 Jazzy, Intel i7-1165G7 (8 cores), 15 GiB RAM (no NVIDIA GPU).

> **Note on Bonus Column:** Your sheet entry `Part2` is not a bonus option, and **Part 5** (handheld camera) is only open to the Camera group. For Combination 7, **Part 6 (Additional Analysis, up to +3 marks, individual)** is the eligible bonus work—we will tackle it after completing the 15-mark core deliverables.

---

## Phase 1: Literature Review & Method Selection (Parts 1 & 2)
- [ ] Download/read both papers in full (**GenZ-ICP** and **FAST-LIO2**).
- [ ] Draft **Section 2 (Background — Part 1, 2 marks)**: ~0.5 page Visual Odometry + ~0.5 page LiDAR Odometry (pipeline, drift sources, IMU role, 1 failure case + cause each).
- [ ] Draft **Section 3 (The Two Papers — Part 2, 3 marks)**: 6-field form for both papers (problem, 4–6 step method, sensors/datasets, metric, main result with table & page, 1 limitation).
- [ ] Identify a shared benchmark sequence (or primary sequence if none overlap) and pick the primary paper to replicate in Part 3.

## Phase 2: Workspace, ROS 2 Build & Benchmark Run (Part 3.1 & 3.2)
- [ ] Set up clean Git repository layout (`ros2_ws/`, `configs/`, `scripts/`, `results/`, `report/`, `README.md`).
- [ ] Clone and compile the primary ROS 2 package on ROS 2 Jazzy; log all issues, causes, fixes, and parameter overrides (Part 3.1).
- [ ] Download benchmark sequence + ground truth (convert ROS 1 bag to ROS 2 if needed).
- [ ] Run node + visualize trajectory in **RViz** + record **screen recording** (Part 3.2).

## Phase 3: Evaluation & Comparison (Part 3.3, 3.4 & Part 4)
- [ ] Install `evo`, compute **ATE** and **RPE** against ground truth, and generate trajectory/error plots (Part 3.3).
- [ ] Compare measured metrics against the paper's reported results on the same sequence and explain differences (Part 3.4).
- [ ] Build the two-paper comparison table + 1-paragraph performance explanation (Part 4).

## Phase 4: Report & Submission Packaging
- [ ] Write and compile the **PDF technical report** (≤ 10 pages excluding References & Appendices, 100–150 word Abstract, IEEE `[1], [2]` citations).
- [ ] Push configs, scripts, results, and reproducible `README.md` to GitHub/GitLab.
- [ ] Verify screen recording file.

## Phase 5 (Later — Optional Bonus): Part 6 Additional Analysis (+3 marks)
- [ ] Run the second paper on the same sequence (or test a second sequence / parameter sweep), evaluate with `evo`, and document in **Appendix B**.

