# Odometry from Papers to Real Data: Combination 7 (GenZ-ICP & FAST-LIO2)

**Student:** Fita Alemayehu (`UGR/7071/16`)  
**Combination:** 7 (LiDAR Group)  
- **Paper 1 (Replicated in Part 3):** **GenZ-ICP**: D. Lee, H. Lim, and S. Han, *"GenZ-ICP: Generalizable and Degeneracy-Robust LiDAR Odometry Using an Adaptive Weighting,"* IEEE Robotics and Automation Letters (RA-L), vol. 10, no. 1, pp. 152–159, 2025. ([arXiv:2411.06766](https://arxiv.org/abs/2411.06766), `cocel-postech/genz-icp`)
- **Paper 2 (Comparison):** **FAST-LIO2**: W. Xu, Y. Cai, D. He, J. Lin, and F. Zhang, *"FAST-LIO2: Fast Direct LiDAR-Inertial Odometry,"* IEEE Transactions on Robotics (T-RO), vol. 38, no. 4, pp. 2053–2073, 2022. ([arXiv:2107.06829](https://arxiv.org/abs/2107.06829), `SaxionMechatronics/FAST_LIO_ROS2`)

---

## Results Summary

| Source | ATE RMSE [m] | RPE RMSE [m] |
| --- | ---: | ---: |
| Lee et al. (Table VI, p. 6) | 1.99 | 0.09 |
| Ours (ROS 2 Jazzy, `0.8x`, 2,769/2,777 scans) | 2.09 | 0.10 |

Full report: [report/Odometry_Assignment_Combination7_UGR_7071_16.pdf](report/Odometry_Assignment_Combination7_UGR_7071_16.pdf)  
RViz2 screen recording (0.5x playback, 1920x1080, 32 MB): [genz_icp_long_corridor.webm](https://github.com/effileo/odometry-genz-icp-fast-lio2/releases/download/v1.0/genz_icp_long_corridor.webm)

---

## Repository Structure
```text
.
├── configs/                 # GenZ-ICP parameters for each run and the RViz layout
├── data/                    # Ground truth CSV; the downloaded bag goes here (see step 3)
├── report/                  # Technical report source and compiled PDF
├── results/                 # Ground truth (.tum), estimated trajectory (.tum), evo archives & plots
├── ros2_ws/                 # Created in step 2, not stored in the repository
└── scripts/                 # GT conversion, recording, evaluation, plots, and report build
```

---

## Reproducing the Run (Ubuntu 24.04 / ROS 2 Jazzy)

### 1. System Prerequisites
- Ubuntu 24.04.5 LTS
- ROS 2 Jazzy (`/opt/ros/jazzy`)
- Python tools (`rosbags`, `evo`) in an isolated `.venv` (via `uv` or `python3 -m venv`):
  ```bash
  uv venv .venv --python 3.12
  uv pip install --python .venv/bin/python rosbags==0.11.11 evo==1.38.3
  ```

### 2. Clone & Build `genz_icp`
```bash
mkdir -p ros2_ws/src
git clone https://github.com/cocel-postech/genz-icp.git ros2_ws/src/genz-icp
git -C ros2_ws/src/genz-icp checkout ba0e648
source /opt/ros/jazzy/setup.bash
cd ros2_ws
colcon build --packages-select genz_icp --cmake-args -DCMAKE_BUILD_TYPE=Release --symlink-install
source install/setup.bash
```

### 3. Prepare Dataset & Ground Truth (`SubT-MRS Long_Corridor`)
1. Download the `SubT-MRS Long_Corridor` bag ([SharePoint direct download](https://postechackr-my.sharepoint.com/:u:/g/personal/daehanlee_postech_ac_kr/EduGeuaT5ypBvSQY539XFEgBRSsQSUopeNjalk9jJqyq5Q?e=2IM8ed&download=1)), save it as `data/subt_mrs_long_corridor.zip`, and unzip it into `data/` to obtain `data/subt_mrs_long_corridor.bag`. Ground truth (`ground_truth_path.csv`, from [Google Drive](https://drive.google.com/drive/folders/1KyM_OO14G6z4NeDZdEfa7hntLLhfdAPp)) is already included in `data/`. See also the [SubT-MRS dataset page](https://superodometry.com/iccv23_challenge_Mul).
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

> **Clean 1920x1080 RViz2 Screen Recording (`0.5x` playback):** Requires `xserver-xephyr`, `xinput`, `gstreamer1.0-tools`, and `gstreamer1.0-plugins-good`:
> ```bash
> python3 scripts/run_benchmark.py
> ```
> This runs GenZ-ICP + RViz2 (`configs/genz_icp_recording.rviz`) inside an isolated nested `Xephyr` display and records `results/genz_icp_long_corridor.webm` + `results/est_genz_icp_rviz_run.tum` without desktop popup interference (see the [v1.0 release video](https://github.com/effileo/odometry-genz-icp-fast-lio2/releases/download/v1.0/genz_icp_long_corridor.webm)).
>
> **Headless Near-Complete (99.7%) Evaluation Run:** To avoid `KeepLast(1)` scan drops caused by concurrent RViz cloud serialization and screen recording on CPU, run:
> ```bash
> python3 scripts/run_clean_eval.py --rate 0.8 --visualize false
> ```

### 5. Quantitative Evaluation (`evo`)
```bash
bash scripts/evaluate_evo.sh results/est_genz_icp_long_corridor.tum
```
Outputs `results/ape_results.zip`, `results/rpe_results.zip`, `results/ape_plot_raw.png`, `results/rpe_plot_raw.png`, and `results/traj_xy_trajectories.png` (the three plots are not stored in the repository).

Plot the report's Figs. 2-3, which compare the recorded RViz run and the headless run with ground truth (`results/fig2_trajectory.png`, `results/fig3_errors.png`):
```bash
.venv/bin/python scripts/plot_results.py
```

### 6. Part 6 Bonus: `planarity_threshold` Sensitivity Sweep
```bash
python3 scripts/run_clean_eval.py --rate 0.8 --visualize false --config "$(pwd)/configs/long_corridor_pt00.yaml" --output results/part6/est_pt00.tum
python3 scripts/run_clean_eval.py --rate 0.8 --visualize false --config "$(pwd)/configs/long_corridor_pt035.yaml" --output results/part6/est_pt035.tum
.venv/bin/python scripts/plot_part6.py
```

