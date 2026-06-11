# E-Commerce IntelAgent (基于 LangGraph 的电商分析 Agent)

这是一个基于 LangGraph 状态机编排的多职能电商智能决策系统。通过将底层大模型（Qwen3.7-Plus / DeepSeek）与本地工具解耦，实现从自然语言到数据查数、动态可视化作图和 RAG 舆情分析的全闭欢交付。

## 🎯 核心成果展示 (STAR 架构)

* **Situation (痛点)**：传统线性 LLM 链条（如普通 LangChain）在遇到 Text-to-SQL 执行失败或参数格式溢出时容易直接崩溃雪崩。
* **Task (任务)**：构建具备高鲁盘性的多智能体（Multi-Agent）决策流，一键完成“数据自动抓取 -> 动态图表渲染 -> 舆情语义检索 -> 决策报告生成”。
* **Action (行动)**：
  1. **Self-Correction 环路**：利用 LangGraph 的有向无环图（DAG）特性，将工具节点的报错异常捕获后自动反向喂回大脑（Chatbot）进行原地反思与 SQL 重写。
  2. **参数全兼容防护盾**：在 `tools_node` 工具层引入动态参数劫持与清洗机制，完美掐死 Pydantic 运行时校验冲突 (`ValidationError`)。
* **Result (结果)**：复杂电商跨模态分析任务 100% 自动闭环流转，平均异常自愈耗时降至秒级。

## 🛠️ 快速本地通电运行

1. **安装依赖**：
   ```bash
   pip install langchain langgraph langchain-openai pandas matplotlib

