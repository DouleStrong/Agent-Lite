import gradio as gr
import requests

# 调用 FastAPI 服务
def agent_chat(query: str):
    if not query.strip():
        return "请输入问题后再发送！"
    
    try:
        response = requests.post(
            "http://localhost:8000/chat",
            json={"query": query, "max_tokens": 500},
            timeout=20
        )
        
        if response.status_code != 200:
            return f"服务器错误 (状态码: {response.status_code}): {response.text}"
            
        data = response.json()
        
        # 格式化输出
        output = f"## 📝 查询内容\n{query}\n\n"
        
        if data.get('tool') != 'none':
            output += f"## 🔧 工具调用\n"
            output += f"**工具名称**: {data.get('tool', 'none')}\n"
            output += f"**参数**: {data.get('param', '')}\n\n"
            output += f"## 📊 执行结果\n{data.get('observation', '')}\n\n"
        else:
            output += f"## 🤖 直接回答\n{data.get('full_text', '')}\n\n"
        
        output += f"## ⏱️ 性能信息\n**延迟**: {data.get('latency_ms', 0)}ms"
        return output
    except requests.exceptions.ConnectionError:
        return "错误: 无法连接到服务器，请确保 FastAPI 服务器已启动！"
    except requests.exceptions.Timeout:
        return "错误: 请求超时，请稍后重试！"
    except Exception as e:
        return f"错误: {str(e)}"

# 创建界面
with gr.Blocks(title="Agent-Lite Demo") as demo:
    gr.Markdown("# 🤖 Agent-Lite 智能体演示")
    gr.Markdown("支持天气查询、数学计算、百科搜索")
    
    with gr.Row():
        with gr.Column(scale=1):
            input_box = gr.Textbox(
                label="输入问题", 
                placeholder="例如：北京今天天气怎么样？ 123乘以456等于多少？ 什么是量子计算？",
                lines=3
            )
            submit_btn = gr.Button("发送", variant="primary", size="lg")
            
            # 示例问题按钮
            gr.Markdown("### 📋 示例问题")
            with gr.Row(scale=1):
                example1 = gr.Button("北京天气", size="sm")
                example2 = gr.Button("数学计算", size="sm")
                example3 = gr.Button("百科搜索", size="sm")
        
        with gr.Column(scale=2):
            output_box = gr.Markdown(
                label="执行结果",
                value="## 📢 欢迎使用 Agent-Lite 智能体\n\n请在左侧输入问题，或点击示例问题按钮开始体验！"
            )
    
    # 绑定事件
    submit_btn.click(fn=agent_chat, inputs=input_box, outputs=output_box)
    input_box.submit(fn=agent_chat, inputs=input_box, outputs=output_box)
    
    # 示例问题点击事件
    example1.click(lambda: "北京今天天气怎么样？", outputs=input_box)
    example2.click(lambda: "123乘以456等于多少？", outputs=input_box)
    example3.click(lambda: "什么是量子计算？", outputs=input_box)

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860, share=False)