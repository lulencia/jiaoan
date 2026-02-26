# AI 课程设计工作台 2.0 (Course Design Workbench)

这是一个基于 Streamlit 和 LLM (DeepSeek/OpenAI) 构建的智能课程设计辅助工具。旨在帮助教师高效完成从学情分析、大纲策划到具体教案生成的全流程工作。

## 🌟 核心功能 (V2.0)

1.  **学情分析 (Step 1)**
    *   **内置规则库**：集成文本研读、设计前提、学生认知三维规则。
    *   **自定义规则**：支持上传 `.md` 或 `.txt` 格式的个性化规则文件（如特定班级学情）。
    *   **智能对话**：针对生成的分析报告进行多轮对话调整。

2.  **大纲策划 (Step 2)**
    *   **积木式组装**：AI 生成多个方案，用户可通过复选框（Checkbox）自由组合不同方案中的课程。
    *   **结构化输出**：底层采用 JSON 格式确保数据一致性。

3.  **内容填充 (Step 3)**
    *   **逐课打磨**：针对选中的每一节课，单独生成详细教案（包含导学视频脚本、课堂练习、总结升华）。
    *   **实时预览**：流式输出，所见即所得。
    *   **精细调优**：支持对单节课教案进行指令式修改（如“语言更幽默一点”）。

## 📂 项目结构

```
honglou/
├── honglou_app.py       # 主应用程序入口
├── requirements.txt     # 项目依赖文件
├── rules/               # 内置规则库目录
│   ├── wenben.md        # 文本研读规则
│   ├── shejiqianti.md   # 设计前提规则
│   └── xeusheng.md      # 学生认知规则
├── README.md            # 项目说明文档
└── .streamlit/
    └── secrets.toml     # API 密钥配置文件 (不上传到 GitHub)
```

## 🚀 快速启动

### 1. 本地运行

1.  **安装依赖**：
    ```bash
    pip install -r requirements.txt
    ```

2.  **配置 API Key**：
    在 `.streamlit/secrets.toml` 中填入你的 API Key：
    ```toml
    [api]
    key = "sk-xxxxxxxx"
    base_url = "https://api.siliconflow.cn/v1"
    model = "deepseek-ai/DeepSeek-V3"
    ```

3.  **启动应用**：
    ```bash
    python -m streamlit run honglou_app.py
    ```

### 2. 部署到 Streamlit Cloud

1.  将本项目（包含 `rules/` 目录）推送到 GitHub。
2.  在 Streamlit Cloud 中选择该仓库。
3.  在 **Advanced Settings** -> **Secrets** 中，将 `.streamlit/secrets.toml` 的内容复制进去。
4.  点击 Deploy 即可。
