<div align="center">

# dl-byhand-walkthrough

[English](./README.md) | **简体中文**

一款面向深度学习模型与训练/推理流水线的交互式代码导览 Agent Skill：自动检索真实源码，生成类似 [`byhand.ai`](https://pro.byhand.ai/) 的双栏交互网页（左侧层级架构图 + 右侧精炼 PyTorch 代码），支持**暗色 / 日间模式切换**、**图 ↔ 代码双向联动**以及实时导出可编辑 **`.drawio` XML**。

</div>

---

## 核心特性

- **真实源码与配置检索** — 自动定位本地或远程（SSH）模型模块、前向函数与 YAML/训练脚本配置（或直接解析用户上传的源码文件），不凭空捏造类名与张量维度。
- **可折叠层级架构图（SVG）** — 按模块语义着色（Embedding/划分、Attention/主干、结构算子、输出/Loss），支持平移缩放（`− / % / +`、快捷键 `0 / + / −`）及多级展开/收起（双击或 `Enter`）。
- **图 ↔ 代码双向联动** — 点击左侧模块自动滚动并在右侧代码窗**金色高亮**对应实现；点击右侧任意代码行自动展开折叠的父容器并以**蓝色高亮**左侧计算单元。
- **多配置分支切换** — 顶栏支持动态切换数据集规格、模型尺度（如 `Base` / `Large`）或训练/推理分支，同步更新架构图维度注释与 PyTorch 代码文本。
- **日间 / 暗色模式切换** — 一键切换暗色工作室风格与高对比日间浅色风格（适合汇报 PPT / 论文附图截图），主题变量完全作用域隔离，不污染宿主 `:root`。
- **一键导出 `.drawio` XML 代码** — 从实时渲染图元直接序列化标准 `<mxfile>` XML（容器转 `swimlane`、梯形投影/Loss、算子圆环、带正交拐点的连线与当前主题配色），支持一键复制 XML 或下载 `.drawio` 文件再编辑。
- **内置 QA 自动校验脚本** — 纯 Python 3 标准库工具 `scripts/walkthrough_tools.py`，支持内嵌 JS 语法检查（`node --check`）、节点↔代码行 ID 闭环校验、Draw.io XML 结构校验，并仅在图结构复杂度达标时按需触发无头浏览器多状态截图检查。

---

## 效果与功能展示

### 1. 层级架构展开与「图 → 代码」金色联动（暗色模式）

支持双击或按 `Enter` 分层展开/收起子模块（`GQA Attention + RoPE`、`SwiGLU FeedForward`）。点击左侧任意计算块（如 `Grouped-Query SDPA`），右侧代码窗会自动滚动并以**金色**高亮对应前向实现行。

![暗色模式多级展开与图到代码金色高亮联动](./assets/preview_dark_link.png)

### 2. 配置切换、日间浅色模式与「代码 → 图」自动展开

顶栏支持实时切换模型配置（如 `Base · 2048D` ↔ `Large · 4096D`）以及**暗色 / 日间模式**；点击右侧任意代码行（如第 27 行 `SwiGLU`），左侧会自动展开已折叠的父容器并以**蓝色**高亮对应算子。

![日间模式模型尺度切换与代码到图蓝色自动展开联动](./assets/preview_light_codelink.png)

### 3. 一键导出可编辑 Draw.io (`.drawio`) XML 代码

基于当前架构图的实时图元（所见即所得，完整保留当前配置维度、容器 `swimlane` 嵌套、梯形投影、正交箭头拐点与深浅配色）自动生成 `<mxfile>` XML，支持一键复制或下载 `.drawio` 文件用于论文/汇报配图再编辑。

![Draw.io XML 导出弹窗预览](./assets/preview_drawio_export.png)

---

## 目录结构

```text
dl-byhand-walkthrough/
├── README.md                            # 英文文档
├── README.zh-CN.md                      # 简体中文文档
├── LICENSE                              # MIT 开源协议
├── SKILL.md                             # Skill 核心工作流与约束指令
├── assets/                              # README 展示截图
├── references/
│   ├── theme_and_layout_spec.md         # 日间/暗色主题 Token 与 SVG 防碰撞排版规范
│   └── drawio_export_spec.md            # Scene Graph 实时录制与 Draw.io XML 序列化规范
├── scripts/
│   └── walkthrough_tools.py             # Python 标准库 CLI：validate、preview、verify-drawio
└── examples/
    └── transformer_block_byhand.html    # 通用 Pre-LN GQA + RoPE + SwiGLU 交互示例页
```

---

## 在线本地预览示例

下载或直接在现代浏览器打开 [`examples/transformer_block_byhand.html`](./examples/transformer_block_byhand.html)（零构建依赖，双击即用）：

- 左上角切换 `Base · 2048D (16H/4KV)` 与 `Large · 4096D (32H/8KV)`
- 右上角点击 `☀️ 日间` / `🌙 暗色` 切换主题配色
- 双击 `GQA Attention + RoPE` 或 `SwiGLU FeedForward`（或点击 `全部展开`）查看内部子模块
- 点击任意模块或右侧 PyTorch 代码行体验双向高亮联动
- 点击 `导出 Draw.io` 复制 `<mxfile>` XML 或下载 `.drawio` 文件

---

## 安装方法

将本仓库克隆或复制到对应 Agent 的全局或项目级 `skills` 目录即可生效：

- **Antigravity / Codex 全局**：`~/.agents/skills/dl-byhand-walkthrough/`
- **Antigravity 全局配置目录**：`~/.gemini/config/skills/dl-byhand-walkthrough/`
- **Claude Code 全局**：`~/.claude/skills/dl-byhand-walkthrough/`
- **单个项目局部**：`<your-project>/.agents/skills/dl-byhand-walkthrough/`

```bash
git clone https://github.com/Azusa5555/dl-byhand-walkthrough.git ~/.agents/skills/dl-byhand-walkthrough
```

---

## 使用提示词示例

安装后可直接在对话中这样触发：

- *"帮我用 `dl-byhand-walkthrough` 做一个类似 byhand.ai 的交互网页，讲解我这个项目中模型前向与训练 pipeline 的代码和张量维度变化。"*
- *"根据我上传的几个 PyTorch 模型文件生成可展开折叠的结构图导览，带日间模式和 Draw.io 导出。"*

---

## 校验脚本（`walkthrough_tools.py`）

依赖 Python 3.10+（仅标准库），可选配合 `uv`、`node`（`node --check`）以及本机 Edge / Chrome 执行按需截图验收：

```bash
# 校验内嵌 JS 语法、图-代码双向 ID 完整性、深浅主题与 Draw.io 导出支持
uv run scripts/walkthrough_tools.py validate --html examples/transformer_block_byhand.html --output validate.json

# 校验导出的 .drawio XML 结构与 mxCell 父子/连线引用完整性
uv run scripts/walkthrough_tools.py verify-drawio --xml sample.drawio --output drawio_check.json

# 复杂多层结构按需截取无头浏览器多状态预览图
uv run scripts/walkthrough_tools.py preview --html examples/transformer_block_byhand.html --states default,expand,light,mobile --out-dir previews --output preview.json
```

---

## 开源协议

[MIT](./LICENSE)
