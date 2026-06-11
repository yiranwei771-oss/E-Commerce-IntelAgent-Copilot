import os
from typing import Annotated, TypedDict
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_openai import ChatOpenAI
from tools import query_ecommerce_data_and_plot, analyze_reviews_rag

# =======================================================
# 💡 切换为阿里云百炼官方兼容端点 (企业级工程解耦)
# =======================================================
os.environ["OPENAI_API_BASE"] = "https://dashscope.aliyuncs.com/compatible-mode/v1"
os.environ["OPENAI_API_KEY"] = "sk-84c03c29746b499aa68e96b2e8cfe9d1"  # ⚠️ 请去百炼后台右上角获取真实API Key

# 初始化大模型，绑定 tools.py 里写好的“作图”与“RAG”工具
llm = ChatOpenAI(model="qwen-plus").bind_tools([query_ecommerce_data_and_plot, analyze_reviews_rag])

# =======================================================
# 1. 定义状态 (State) 
# =======================================================
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

# =======================================================
# 2. 定义图节点 (Nodes) 
# =======================================================
def chatbot_node(state: AgentState):
    print("\n[🧠 Brain] 大脑正在思考下一步决策...")
    response = llm.invoke(state["messages"])
    return {"messages": [response]}

def tools_node(state: AgentState):
    """工具执行节点：完美的参数全兼容与官方标准执行模式"""
    print("\n[🛠️ Tools] 工具节点被唤醒，开始执行外部函数...")
    last_message = state["messages"][-1]
    tool_outputs = []
    
    # 遍历大模型释放的工具调用电信号
    for tool_call in last_message.tool_calls:
        tool_name = tool_call["name"]
        arguments = tool_call["args"]
        print(f"-> 正在调用工具: {tool_name}，大模型释放的原始参数: {arguments}")
        
        # =======================================================
        # 💡 终极修复：直接投喂 arguments 满足 Pydantic 校验，
        # 并使用标准的工具 invoke 机制运行！
        # =======================================================
        if tool_name == "query_ecommerce_data_and_plot":
            try:
                # 直接把大模型生成的全量字典（包含 sql_query, chart_title 等）直接投喂，满足 Pydantic 校验
                res = query_ecommerce_data_and_plot.invoke(arguments)
            except Exception as e:
                # 备用容错：如果上一行因为任何原因报错，利用状态机捕获并返回，触发 Self-Correction 机制
                res = f"工具执行失败，错误原因: {str(e)}"
            
        elif tool_name == "analyze_reviews_rag":
            try:
                res = analyze_reviews_rag.invoke(arguments)
            except Exception as e:
                res = f"工具执行失败，错误原因: {str(e)}"
        else:
            res = f"错误：未找到名为 {tool_name} 的工具。"
            
        tool_outputs.append(ToolMessage(content=str(res), tool_call_id=tool_call["id"]))
    
    return {"messages": tool_outputs}

# =======================================================
# 3. 定义条件边 (Conditional Edges)
# =======================================================
def route_after_chatbot(state: AgentState):
    last_message = state["messages"][-1]
    if getattr(last_message, "tool_calls", None):
        return "call_tools"
    return "end"

# =======================================================
# 4. 构建 LangGraph 工作流
# =======================================================
workflow = StateGraph(AgentState)
workflow.add_node("chatbot", chatbot_node)
workflow.add_node("tools", tools_node)

workflow.add_edge(START, "chatbot")
workflow.add_conditional_edges(
    "chatbot",
    route_after_chatbot,
    {
        "call_tools": "tools",
        "end": END
    }
)
workflow.add_edge("tools", "chatbot") # 自我纠错环路

app = workflow.compile()

if __name__ == "__main__":
    print("--- 正在组装 LangGraph 电商智能状态机大脑 ---")
    test_query = "帮我分析一下订单表里销量最高的商品并画个柱状图，另外最近这款商品好评度是不是下降了？为什么？"
    print(f"\n[User Request]: {test_query}")
    
    events = app.stream({"messages": [HumanMessage(content=test_query)]})
    for event in events:
        for node_name, output in event.items():
            print(f"\n=== 节点 [{node_name}] 执行完毕 ===")
            last_msg = output["messages"][-1]
            if isinstance(last_msg, AIMessage) and last_msg.content:
                print(f"[AI Final Response]:\n{last_msg.content}")