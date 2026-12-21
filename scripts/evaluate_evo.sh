#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
EVO_BIN="${ROOT_DIR}/.venv/bin"
GT="${ROOT_DIR}/results/gt_long_corridor.tum"
EST="${1:-${ROOT_DIR}/results/est_genz_icp_long_corridor.tum}"
OUT_DIR="${ROOT_DIR}/results"

if [[ ! -f "${GT}" ]]; then
  echo "Missing ground truth: ${GT}" >&2
  exit 1
fi
if [[ ! -f "${EST}" ]]; then
  echo "Missing estimated trajectory: ${EST}" >&2
  exit 1
fi

echo "=== Running evo_ape (SE(3) alignment, translation part) ==="
"${EVO_BIN}/evo_ape" tum "${GT}" "${EST}" -va --t_max_diff 0.05 \
  --save_results "${OUT_DIR}/ape_results.zip" \
  --save_plot "${OUT_DIR}/ape_plot.png" \
  --no_warnings

echo "=== Running evo_rpe (SE(3) alignment, frame-to-frame delta=1) ==="
"${EVO_BIN}/evo_rpe" tum "${GT}" "${EST}" -va --t_max_diff 0.05 \
  --save_results "${OUT_DIR}/rpe_results.zip" \
  --save_plot "${OUT_DIR}/rpe_plot.png" \
  --no_warnings

echo "=== Generating trajectory overlay plot ==="
"${EVO_BIN}/evo_traj" tum "${EST}" --ref "${GT}" -va --t_max_diff 0.05 \
  --plot_mode xy \
  --save_plot "${OUT_DIR}/traj_xy.png" \
  --no_warnings

echo "Saved evaluation plots and archives to ${OUT_DIR}"

