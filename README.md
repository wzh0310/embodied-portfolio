# embodied-portfolio

具身智能方向的作品集主页、技术博客、面试速答卡与简历。

## 技术链路（四仓闭环）

四仓围绕**同一主线：面向桌面操作的具身智能算法研究**。以 MuJoCo `PushCube-v0`（Panda 推立方体到红色目标圆盘）为统一任务载体，纯仿真算法验证，不涉及底层控制或实机部署。

| 环节 | 仓库 | 职责 |
|---|---|---|
| ① 环境与数据 | [mujoco-studio-lab](https://github.com/wzh0310/mujoco-studio-lab) | 场景、Gym / LeRobot 环境、专家轨迹与 224×224 观测 |
| ② 策略学习 | [embodied-policy-zoo](https://github.com/wzh0310/embodied-policy-zoo) | BC / ACT / PPO / IQL / DT 统一训练、评估与消融基准 |
| ③ 世界模型 / VLA | [vla-world-model-lab](https://github.com/wzh0310/vla-world-model-lab) | RSSM 动力学、想象策略、语言条件化、OpenVLA LoRA 微调 |
| ④ 汇总展示 | **本仓库 embodied-portfolio** | 主页 / 博客 / 速答卡 / 简历，汇总前三仓结果 |

链路顺序：`mujoco-studio-lab` → `embodied-policy-zoo` → `vla-world-model-lab` → `embodied-portfolio`。统一术语：`PushCube` 任务、`PushCube-v0` 环境、观测 `image` 224×224×3 + `state` 13 维、动作 `[dx,dy,dz,gripper]`、成功判据 < 0.03 m、conda 环境 `mujoco` / `lerobot` / `vla`、兄弟仓路径由 `STUDIO_LAB_ROOT` 推导。

## 结构

- `index.html` —— GitHub Pages 主页，项目入口与核心亮点
- `blog/` —— 技术博客（含《从零搭建具身智能算法验证全流程：从仿真环境到世界模型》）
- `cards/` —— 30 道速答卡
- `resume/` —— 简历

## 项目列表

### 1. 具身世界模型实验室（vla-world-model-lab）

- **代码**：https://github.com/wzh0310/vla-world-model-lab
- **定位**：基于 Dreamer 范式的轻量化具身世界模型，在 MuJoCo PushCube 离线轨迹上完成 RSSM 动力学、多步开环想象、奖励 / 价值头与想象策略全链路验证。
- **核心亮点**：
  - 20 步开环想象测试集 SSIM **0.7511**、奖励 MAE **0.0242**，均超过自设门槛；
  - 同口径动力学消融中 RSSM 20 步 PSNR **23.71 dB**，纯前馈 MLP 基线仅 **17.61 dB**；
  - KL 与 free bits 消融证明：移除 KL 后预测从第 1 步即崩塌，`free_bits` 调参带来 **+5.7 dB** 提升；
  - 完整实现想象策略训练（λ-return + PPO + 熵正则），探针回报 **-0.04 → +0.85**，并如实记录真实环境 0% 成功率的 sim-to-real 瓶颈；
  - 想象步长、奖励头、样本效率与 50 场景泛化测试全套消融，结论有机器可读数据与图表支撑；
  - 接入 OpenVLA 7B 完成视觉-语言-动作推理全链路：单帧推理、单步闭环、回合级闭环（bf16 单步 0.305 s / 3.65 Hz，int4 显存 4.55 GB），并如实记录零样本 0/3 成功率的域差距瓶颈与三项问题排查；
  - 构建自定义 VLA 数据集：25 条专家轨迹 / 928 帧、5 类共 20 条英文指令模板全覆盖、起点 ±0.05 m 随机化、带时间戳与达标筛选，对接 LoRA 微调字段规范；
  - 完成回合级语言指令标注与三元组配对：指令-图像序列-动作序列一一对应、帧内共享同一指令，产出数据索引表（JSON/CSV）与 task_index 映射，校验全部通过。
  - 完成数据预处理与标准化：按模型 processor 双视觉主干口径对齐图像（DINOv2 / SigLIP 双视图），动作 min-max 归一化到 [-1,1] 并落盘复用参数，按类别分层划分 20 训练 / 5 验证，产出 PyTorch Dataset + DataLoader 可直接加载的数据集，28 项校验全通过。
  - 完成 LeRobot v0.7.0 格式适配：转换为标准 Parquet（字段严格对齐 episode_index/frame_index/timestamp/observation.images.main/observation.language_instruction/action），用官方 LeRobotDataset 接口加载验证，42 项校验全通过，可直接复用其训练生态。
  - 数据集质量优化与增强至 v1.0：3 条轨迹逐帧质量抽查全通过（排查出归一化跳变假象并修正判据），训练集加图像增强（亮度/对比度/高斯噪声）与同义指令扩充（20→2980 帧），验证集保持不变作基线，产出统计报告，19 项校验全通过。
  - 搭建基于 peft 的 OpenVLA LoRA 微调骨架：只挂 LLM 主干线性层（可训练参数 1.05%）、视觉塔冻结、不做量化；4D→7D 动作空间严格对齐并注册自采数据 unnorm_key，A6000 实测单步前向/反向/验证/保存全链路通过。
- **技术栈**：PyTorch、MuJoCo、Gymnasium、RSSM、DreamerV2、OpenVLA、LoRA、LeRobot、HDF5、Matplotlib。
- **详细文档**：项目 `README.md` 与 `docs/` 目录。

### 2. MuJoCo 仿真工作台（mujoco-studio-lab）

Panda 推立方体环境、EGL 离屏渲染、奖励设计与轨迹导出，为世界模型与策略库提供统一数据来源。

### 3. 具身策略算法库（embodied-policy-zoo）

BC / ACT / PPO / IQL / DT 统一实现与评估，提供世界模型样本效率对比与泛化基准。

---

> 所有项目聚焦算法层验证，不涉及底层机器人控制或实机部署。


## 技术博客

- **《从零搭建具身智能算法验证全流程：从仿真环境到世界模型》**
  - 渲染页：[`blog/index.html`](blog/index.html)；Markdown 源文：[`blog/从仿真环境到世界模型.md`](blog/从仿真环境到世界模型.md)
  - 主线：背景与动机 → 四仓架构 → 环境踩坑 → 模仿学习要点 → 世界模型与语言条件化受控实验 → 轻量化 VLA 泛化边界 → 总结与规划
  - 所有指标来自四个仓库的真实实验；负面结果与不可比口径如实保留。

## 本地预览

依赖：Python >= 3.9，仅标准库（见 `requirements.txt` / `environment.yml`）。

```bash
python demo.py --dry-run      # 打印预览地址
python demo.py --port 8080    # 启动本地预览
```

监听地址、端口与站点目录在 `configs/default.yaml` 中配置，说明见 `configs/README.md`。


## 代码质量与测试

- 格式：Python 源码统一用 `black`（行宽 88）格式化；`isort` 使用 black profile，
  但含 `sys.path` 注入或显式导入顺序依赖的入口脚本会跳过，以免破坏环境注册副作用。
- 测试：在对应 conda 环境、仓库根目录执行 `pytest` 一键运行（配置见 `pytest.ini`）。
  覆盖环境重置/步进/观测维度、数据集读取与批次格式、模型前向与多步想象。
- 开发工具版本见 `requirements-dev.txt`；许可证见 `LICENSE`（MIT）。
