# Extreme Parkour 使用命令

环境：conda env `parkour`（`/opt/conda/envs/parkour`），所有命令都通过包装脚本
`scripts/run_parkour.sh` 运行（它已处理 4090 需要的 `LD_LIBRARY_PATH` 和 `PYTORCH_JIT=0`）。

## 1. 开始训练教师策略（base policy）

论文默认配置：6144 个环境、10×40 地形。

```bash
cd /root/gpufree-data/extreme-parkour

bash scripts/run_parkour.sh train.py \
  --exptid 101-01-base \
  --device cuda:0 \
  --no_wandb
```

- `--no_wandb` 必须加：代码里 wandb entity 写死为作者的 `parkour`，不加会要求登录/联网。
- `exptid` 的前 6 位 `101-01` 是运行 ID，后面的 play / resume 靠它匹配。
- 日志和 checkpoint：`repo/legged_gym/logs/parkour_new/101-01-base/`
- 默认每 100 次迭代保存一次 checkpoint。

### 后台长期运行

```bash
cd /root/gpufree-data/extreme-parkour

nohup bash scripts/run_parkour.sh train.py \
  --exptid 101-01-base --device cuda:0 --no_wandb \
  > setup-logs/train-101-01-base.log 2>&1 &

tail -f setup-logs/train-101-01-base.log
```

### 限制迭代次数

README 推荐教师训练 10k–15k 次迭代；不加 `--max_iterations` 则按配置跑 50k。

```bash
--max_iterations 15000
```

## 2. 蒸馏学生策略（distillation）

教师训完之后运行。学生使用深度相机，是最终可部署的策略。

```bash
bash scripts/run_parkour.sh train.py \
  --exptid 101-02-distill --device cuda:0 --no_wandb \
  --resume --resumeid 101-01 --delay --use_camera
```

## 3. 在仿真中播放

```bash
# 教师策略
bash scripts/run_parkour.sh play.py --exptid 101-01 --web

# 学生策略
bash scripts/run_parkour.sh play.py --exptid 101-02 --web --delay --use_camera
```

- `--web`：无显示器时在浏览器中查看。
- 播放学生策略必须带 `--use_camera`，否则网络结构不匹配、权重加载失败。
- 教师策略在 8k 迭代之后才引入动作延迟，播放这一阶段的 checkpoint 要加 `--delay`。
- 学生策略训练时带 `--delay`，播放时也要带。

## 4. 显存不足时

只降低环境数量，不要降低地形行数：

```bash
--num_envs 4096
```

> `--rows` 小于 6 会触发课程学习的索引越界（默认 `max_init_terrain_level = 5`），
> 这是代码本身的约束。

## 5. 查看训练曲线

这个 fork 没有启用 TensorBoard（`SummaryWriter` 被注释），`--no_wandb` 又关闭了 wandb，
所以用脚本解析文本日志画图：

```bash
/opt/conda/envs/parkour/bin/python \
  /root/gpufree-data/extreme-parkour/scripts/plot_curves.py
```

输出：

- `plots/train-101-01-base.png`：9 张子图（总奖励、episode 长度、地形等级、跟踪奖励、
  惩罚项、动作噪声、value/surrogate loss、迭代耗时）
- `plots/train-101-01-base.csv`：原始数据，可直接用于其他分析

续训后日志的轮数会从 0 重新计；用偏移把多段日志拼成一条连续曲线：

```bash
/opt/conda/envs/parkour/bin/python scripts/plot_curves.py \
  --log setup-logs/train-101-01-base.log \
  --log setup-logs/train-101-03-base-cont.log:6000 \
  --label "101-01-base → 101-03-base-cont (total)" \
  --out plots/train-resume-to-8000.png
```

`--log` 后面的 `:6000` 是轮数偏移；图上虚线标出续训点，说明环境状态（地形课程、滑动平均）是从零恢复的。

训练过程中可以随时重复运行，脚本会解析到日志的最新一次迭代。在 VSCode 里直接打开 PNG 即可查看。

## 6. 修改上游代码（repo/）的 patch 流程

`repo/` 被父仓库忽略，本地修改必须导出成 patch 并提交到父仓库：

```bash
bash scripts/make_patch.sh
git add patches/ && git commit -m "patch: 描述改动"
```

应用 patch 到干净的上游 checkout：

```bash
git -C repo apply patches/0001-....patch
```

详见 [patches/README.md](patches/README.md)。

## 7. 常用路径

| 内容 | 路径 |
|---|---|
| 源码 | `/root/gpufree-data/extreme-parkour/repo` |
| Isaac Gym | `/root/gpufree-data/extreme-parkour/isaacgym` |
| 训练日志 | `/root/gpufree-data/extreme-parkour/repo/legged_gym/logs/parkour_new/` |
| 安装日志 | `/root/gpufree-data/extreme-parkour/setup-logs/` |
| wheel 缓存 | `/root/gpufree-data/extreme-parkour/wheels/` |
