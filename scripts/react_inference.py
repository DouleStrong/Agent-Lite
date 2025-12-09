import json
import os
import sys
from tqdm import tqdm
from openai import OpenAI
from dotenv import load_dotenv

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 加载 .env 中的 API Key
load_dotenv()
api_key = os.getenv("DASHSCOPE_API_KEY")

# 配置 DashScope 客户端（兼容 OpenAI API）
client = OpenAI(
    api_key=api_key,
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

# 从tools.api导入工具定义和工具映射
from tools.api import weather, calculator, wikipedia, tools, TOOL_MAP

def react_inference_api(query: str, prompt_template: str) -> dict:
    """调用 Qwen API 进行工具调用推理"""
    prompt = prompt_template.format(query=query)
    
    print(f"\n=== 开始处理查询 ===")
    print(f"查询：{query}")
    print(f"使用的 Prompt：{prompt}")
    
    # 调用 API（使用工具调用格式）
    print(f"\n--- 调用 Qwen API ---")
    response = client.chat.completions.create(
        model="qwen-plus",  # 使用支持工具调用的模型
        messages=[{"role": "user", "content": prompt}],
        tools=tools,  # 传递工具定义
        tool_choice="auto",  # 让模型自动选择是否调用工具
        temperature=0.1,
        max_tokens=500
    )
    
    # 提取生成内容
    message = response.choices[0].message
    print(f"API 返回的消息：{message}")
    
    # 解析工具调用
    tool_name = "none"
    param = ""
    observation = ""
    
    if message.tool_calls:
        # 模型选择了调用工具
        tool_call = message.tool_calls[0]
        tool_name = tool_call.function.name
        print(f"\n--- 模型选择调用工具 ---")
        print(f"工具名称：{tool_name}")
        print(f"工具参数：{tool_call.function.arguments}")
        
        # 解析参数
        if tool_name in TOOL_MAP:
            try:
                args = json.loads(tool_call.function.arguments)
                print(f"解析后的参数：{args}")
                # 根据工具名称传递相应参数
                if tool_name == "weather":
                    param = args.get("city", "")
                    print(f"执行工具：{tool_name}({param})")
                    observation = TOOL_MAP[tool_name](param)
                elif tool_name == "calculator":
                    param = args.get("expr", "")
                    print(f"执行工具：{tool_name}({param})")
                    observation = TOOL_MAP[tool_name](param)
                elif tool_name == "wikipedia":
                    param = args.get("keyword", "")
                    print(f"执行工具：{tool_name}({param})")
                    observation = TOOL_MAP[tool_name](param)
                print(f"工具执行结果：{observation}")
            except json.JSONDecodeError as e:
                observation = f"参数解析错误：{str(e)}"
                print(f"参数解析错误：{str(e)}")
    else:
        # 模型直接回答了问题
        print(f"\n--- 模型直接回答 ---")
        print(f"回答内容：{message.content}")
        full_text = message.content
    
    print(f"\n=== 处理完成 ===")
    
    return {
        "query": query,
        "tool_name": tool_name,
        "param": param,
        "observation": observation,
        "full_text": message.content
    }

# 评测
if __name__ == "__main__":
    # 加载 prompt 模板
    with open("prompts/react.txt", "r", encoding="utf-8") as f:
        template = f.read().strip()
    
    # 加载评测数据
    with open("data/tool_samples.jsonl", "r", encoding="utf-8") as f:
        samples = [json.loads(line) for line in f]
    
    # 运行
    results = []
    correct_tool = 0
    correct_param = 0
    
    for sample in tqdm(samples):
        query = sample["query"]
        expected_tool = sample["expected_tool"]
        expected_param = sample["expected_param"]
        
        # 推理
        result = react_inference_api(query, template)
        print(result)
        
        # 对比
        tool_match = result["tool_name"] == expected_tool
        param_match = result["param"] == expected_param
        
        if tool_match:
            correct_tool += 1
        if tool_match and param_match:
            correct_param += 1
        
        results.append({
            "query": query,
            "expected": {"tool": expected_tool, "param": expected_param},
            "predicted": {"tool": result["tool_name"], "param": result["param"]},
            "tool_match": tool_match,
            "param_match": param_match,
            "observation": result["observation"]
        })
    
    # 统计
    total = len(samples)
    tool_acc = correct_tool / total
    param_acc = correct_param / total
    
    print(f"\n工具选择准确率：{tool_acc:.2%}")
    print(f"参数提取准确率：{param_acc:.2%}")
    print(f"整体成功率：{param_acc:.2%}")
    
    # 保存结果
    os.makedirs("results", exist_ok=True)
    with open("results/react_baseline_api.json", "w", encoding="utf-8") as f:
        json.dump({
            "tool_accuracy": tool_acc,
            "param_accuracy": param_acc,
            "overall_success": param_acc,
            "results": results
        }, f, ensure_ascii=False, indent=2)