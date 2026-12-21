# Odometry from Papers to Real Data — Combination 7 (GenZ-ICP & FAST-LIO2)

**Student:** Fita Alemayehu (`UGR/7071/16`)  
**Combination:** 7 (LiDAR Group)  
- **Paper 1 (Replicated in Part 3):** **GenZ-ICP** — D. Lee, H. Lim, and S. Han, *"GenZ-ICP: Generalizable and Degeneracy-Robust LiDAR Odometry Using an Adaptive Weighting,"* IEEE Robotics and Automation Letters (RA-L), 2024. (`cocel-postech/genz-icp`)
- **Paper 2 (Comparison):** **FAST-LIO2** — W. Xu, Y. Cai, D. He, J. Lin, and F. Zhang, *"FAST-LIO2: Fast Direct LiDAR-Inertial Odometry,"* IEEE Transactions on Robotics (T-RO), vol. 38, no. 4, pp. 2053–2073, 2022. (`SaxionMechatronics/FAST_LIO_ROS2`)

---

## Repository Structure
```text
.
├── configs/                 # Saved GenZ-ICP YAML configuration used in the run
├── data/                    # Instructions/scripts for downloading SubT-MRS Long_Corridor & GT
├── papers/                  # Reference PDFs (or links in report)
├── report/                  # Technical report source and compiled PDF
├── results/                 # Ground truth (.tum), estimated trajectory (.tum), evo archives & plots
├── ros2_ws/                 # ROS 2 Jazzy colcon workspace (src/genz-icp)
└── scripts/                 # Helper scripts for GT conversion, ROS 2 recording, and evo evaluation
```

---

## Reproducing the Run (Ubuntu 24.04 / ROS 2 Jazzy)

### 1. System Prerequisites
- Ubuntu 24.04.5 LTS
- ROS 2 Jazzy (`/opt/ros/jazzy`)
- Python tools (`rosbags`, `evo`) in an isolated `.venv` (via `uv` or `python3 -m venv`):
  ```bash
  uv venv .venv --python 3.12
  uv pip install --python .venv/bin/python rosbags evo
  ```

### 2. Clone & Build `genz_icp`
```bash
mkdir -p ros2_ws/src
git clone https://github.com/cocel-postech/genz-icp.git ros2_ws/src/genz-icp
source /opt/ros/jazzy/setup.bash
cd ros2_ws
colcon build --packages-select genz_icp --cmake-args -DCMAKE_BUILD_TYPE=Release --symlink-install
source install/setup.bash
```

### 3. Prepare Dataset & Ground Truth (`SubT-MRS Long_Corridor`)
1. Download `subt_mrs_long_corridor.zip` (ROS 1 `.bag` containing `/velodyne_points`) and `SubT_MRS_Hawkins_Long_Corridor_RC.zip` (`ground_truth_path.csv`) into `data/`.
2. Convert the ROS 1 `.bag` to ROS 2 `.db3`:
   ```bash
   .venv/bin/rosbags-convert --src data/subt_mrs_long_corridor.bag --dst data/subt_mrs_long_corridor_ros2
   ```
3. Convert the ground-truth CSV to TUM format:
   ```bash
   python3 scripts/convert_gt_to_tum.py
   ```

### 4. Run GenZ-ICP + RViz + Trajectory Recorder
In **Terminal 1** (GenZ-ICP + RViz):
```bash
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/setup.bash
ros2 launch genz_icp odometry.launch.py topic:=/velodyne_points config_file:=long_corridor.yaml visualize:=true
```
In **Terminal 2** (Trajectory Recorder):
```bash
source /opt/ros/jazzy/setup.bash
python3 scripts/record_odometry.py --topic /genz/odometry --output results/est_genz_icp_long_corridor.tum
```
In **Terminal 3** (Replay ROS 2 Bag):
```bash
source /opt/ros/jazzy/setup.bash
ros2 bag play data/subt_mrs_long_corridor_ros2
```
Stop Terminal 2 (`Ctrl+C`) once bag playback completes.

> **Headless Zero-Drop Evaluation Run:** To avoid `KeepLast(1)` scan drops caused by concurrent RViz cloud serialization and screen recording on CPU, run:
> ```bash
> python3 scripts/run_clean_eval.py --rate 0.8 --visualize false
> ```

### 5. Quantitative Evaluation (`evo`)
```bash
bash scripts/evaluate_evo.sh results/est_genz_icp_long_corridor.tum
```
Outputs `results/ape_results.zip`, `results/rpe_results.zip`, `results/ape_plot_raw.png`, `results/rpe_plot_raw.png`, and `results/traj_xy_trajectories.png`.

### 6. Part 6 Bonus: `planarity_threshold` Sensitivity Sweep
```bash
python3 scripts/run_clean_eval.py --rate 0.8 --visualize false --config "$(pwd)/configs/long_corridor_pt00.yaml" --output results/part6/est_pt00.tum
python3 scripts/run_clean_eval.py --rate 0.8 --visualize false --config "$(pwd)/configs/long_corridor_pt035.yaml" --output results/part6/est_pt035.tum
.venv/bin/python scripts/plot_part6.py
```

