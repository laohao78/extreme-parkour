# Extreme Parkour — 复现工作区 (RTX 4090)

本仓库是 CMU 论文 **Extreme Parkour with Legged Robots** 的复现与运行记录。
在 Isaac Gym 中用大规模强化学习训练 Unitree A1 四足机器人完成跳跃、跨越沟壑、
上下台阶等高难度跑酷动作，并通过教师-学生蒸馏得到**只依赖单目深度相机 +
本体感知**的可部署策略。

- 论文：<https://arxiv.org/abs/2309.14341>
- 上游代码：<https://github.com/chengxuxin/extreme-parkour>
- 项目主页：<https://extreme-parkour.github.io>

## 环境

- RTX 4090 24 GB，Ubuntu 20.04
- conda 环境：`/opt/conda/envs/parkour`（Python 3.8）
- torch `1.10.0+cu113`，Isaac Gym Preview 4
- 4090 是 sm_89，torch 自带的 NVRTC 11.3 不支持。修复方式：pip 安装
  `nvidia-cuda-nvrtc-cu11==11.8.89`，并在 `scripts/run_parkour.sh` 中把它放在
  `LD_LIBRARY_PATH` 最前面。**不要**用 `PYTORCH_JIT=0`（会慢约 3 倍）。

## 目录

| 路径 | 内容 |
|---|---|
| `repo/` | 上游源码 clone（独立 git 仓库，被父仓库 ignore） |
| `isaacgym/` | Isaac Gym Preview 4（本地安装） |
| `scripts/` | 运行/安装/绘图/patch/守护脚本 |
| `patches/` | 对 `repo/` 的本地修改（patch 形式） |
| `weights/` | 最终教师与学生权重 |
| `plots/` | 训练曲线（PNG + CSV） |
| `setup-logs/` | 运行日志（不纳入版本库） |

## 训练结果

- **教师 / 基座策略**（特权高度扫描）：总计 **15000 轮**
  - 6000 轮无延迟基础训练 + 2000 轮无延迟续训 + 7000 轮带 20 ms 动作延迟
  - 权重：`weights/teacher_101-04_total15000.pt`
- **学生蒸馏**（深度相机 + 动作延迟）：总计约 **5000 轮**
  - 200 + 4600 + 200 轮（最后 200 轮用于在终点保存 checkpoint）
  - 权重：`weights/student_101-06_total5000.pt`（含 depth encoder / depth actor）
- 曲线见 `plots/`，绘图脚本 `scripts/plot_curves.py`

## 运行

所有命令都通过包装脚本执行（自动处理 4090 的 NVRTC 路径）：

```bash
# 教师策略（特权高度扫描）
bash scripts/run_parkour.sh play.py --exptid 101-04 --delay

# 学生策略（深度相机）
bash scripts/run_parkour.sh play.py --exptid 101-06 --delay --use_camera
```

- 播放使用**原生 Isaac Gym 窗口**，不要加 `--web`（会额外启用浏览器流与相机）
- `play.py` 已改为无限循环；关闭 Isaac 窗口或 Ctrl+C 结束
- 原生窗口按键：`F` 自由/跟随相机，`[` `]` 切换机器人，`Space` 暂停
- 训练命令示例见 `mainuse.md`

## Patch

`repo/` 被父仓库排除，本地修改按顺序以 patch 保存在 `patches/`：

| patch | 内容 |
|---|---|
| `0001-*` | 可视化 132 点高度扫描 |
| `0002-visualization.patch` | 彩色相机视角、干净相机画面、紧凑相机 gizmo |
| `0003-viewer-follow.patch` | 修复跟随相机偏移导致看不到机器人 |
| `0004-play-oom.patch` | 修复学生 play 推理显存泄漏（OOM） |
| `0005-play-infinite.patch` | play 去掉 10 episode 上限 |

应用到干净的上游 checkout（commit 见 `SOURCE.txt`）：

```bash
git -C repo apply patches/0001-...patch
git -C repo apply patches/0002-visualization.patch
# ...
```

## 已知问题

- 6× 相机分辨率（636×360）会触发 `start_access_image_tensors` 卡死，
  已回到 106×60。提高传感器分辨率本身也不会提升策略，因为网络输入固定为 58×87。
- 原生 viewer 下如果跳过 `step_graphics`，相机 tensor 同步可能死锁；
  当前配置（106×60、无 `--web`）实测稳定，但仍有理论风险。
- play 需要窗口/事件循环；无头环境应使用 `--headless` 或录制方式。

## 致谢

上游实现与论文作者：Xuxin Cheng, Kexin Shi, Ananye Agarwal, Deepak Pathak。
