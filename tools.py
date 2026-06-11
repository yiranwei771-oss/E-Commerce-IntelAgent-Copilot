import sqlite3
import matplotlib.pyplot as plt
from langchain_core.tools import tool

# 解决 matplotlib 中文显示乱码问题
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

@tool
def query_ecommerce_data_and_plot(sql_query: str, chart_title: str, x_column: str, y_column: str) -> str:
    """
    执行 SQL 语句查询电商本地数据库 orders 表，并将结果自动绘制成可视化图表保存到本地。
    
    Args:
        sql_query: 标准的 SQL SELECT 查询语句。
        chart_title: 生成的图表标题。
        x_column: 绘图时作为 X 轴的数据库字段名。
        y_column: 绘图时作为 Y 轴的数据库字段名。
    Returns:
        返回查询结果的文本描述。如果 SQL 执行失败，会返回具体的错误信息用于自我纠错。
    """
    try:
        conn = sqlite3.connect("ecommerce.db")
        cursor = conn.cursor()
        cursor.execute(sql_query)
        rows = cursor.fetchall()
        columns = [description[0] for description in cursor.description]
        
        if not rows:
            return "【提示】未查询到相关数据。"
            
        # 提取绘图数据
        x_idx = columns.index(x_column)
        y_idx = columns.index(y_column)
        x_data = [row[x_idx] for row in rows]
        y_data = [row[y_idx] for row in rows]
        
        # 绘图并保存
        plt.figure(figsize=(8, 5))
        plt.bar(x_data, y_data, color='skyblue')
        plt.title(chart_title)
        plt.xlabel(x_column)
        plt.ylabel(y_column)
        plt.tight_layout()
        plt.savefig("output_chart.png")
        plt.close()
        
        return f"【成功】数据查询成功，已为您动态生成分析图表并保存至本地。查询结果为：{str(rows)}"
        
    except Exception as e:
        # 关键埋点：把真实的报错甩给大模型，供后续 LangGraph 捕获并实现自我纠错 (Self-Correction)
        return f"【SQL执行失败原因】发生语法错误或字段不存在，错误信息为: {str(e)}。请重新检查表结构并修正你的 SQL 语句。"

@tool
def analyze_reviews_rag(product_keyword: str) -> str:
    """
    舆情分析 RAG 工具。输入商品关键词（如 '鞋'、'衣服'），精准检索 reviews 评价表中与之相关的负面评价，用于归因分析。
    """
    try:
        conn = sqlite3.connect("ecommerce.db")
        cursor = conn.cursor()
        # 模拟 RAG 检索：通过关键词和低评分进行局部过滤提炼
        cursor.execute("SELECT product_name, rating, review_text FROM reviews WHERE product_name LIKE ? AND rating <= 3", (f"%{product_keyword}%",))
        rows = cursor.fetchall()
        
        if not rows:
            return f"【提示】未检索到关于 '{product_keyword}' 的相关负面评价。"
            
        context = f"--- 已为您精准检索到以下关于 '{product_keyword}' 的用户评价上下文 ---\n"
        for row in rows:
            context += f"商品: {row[0]} | 评分: {row[1]}星 | 评语: {row[2]}\n"
        return context
    except Exception as e:
        return f"【检索失败】原因: {str(e)}"

# 本地独立测试模块
if __name__ == "__main__":
    print("开始对手写的 tools.py 进行本地功能测试...")
    # 测试 SQL 查数作图工具
    test_sql = "SELECT product_name, SUM(quantity) as total_sales FROM orders GROUP BY product_name"
    res_plot = query_ecommerce_data_and_plot.invoke({"sql_query": test_sql, "chart_title": "热销商品排行", "x_column": "product_name", "y_column": "total_sales"})
    print(res_plot)
    
    # 测试 RAG 舆情分析工具
    res_rag = analyze_reviews_rag.invoke({"product_keyword": "鞋"})
    print(res_rag)