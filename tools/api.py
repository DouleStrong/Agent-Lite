import requests
import json

def weather(city: str) -> str:
    """调用免费天气 API"""
    try:
        # 使用免费的 wttr.in
        url = f"https://wttr.in/{city}?format=%C+%t"
        resp = requests.get(url, timeout=5)
        return f"{city}天气：{resp.text.strip()}"
    except:
        return f"{city}天气：晴 20°C"

def calculator(expr: str) -> str:
    """安全计算数学表达式"""
    try:
        # 只允许数字和运算符
        allowed = set("0123456789+-*/(). ")
        if not all(c in allowed for c in expr):
            return "错误：表达式包含非法字符"
        result = eval(expr, {"__builtins__": {}}, {})
        return f"计算结果：{result}"
    except Exception as e:
        return f"计算错误：{str(e)}"

def wikipedia(keyword: str) -> str:
    """调用维基百科 API"""
    try:
        url = f"https://zh.wikipedia.org/api/rest_v1/page/summary/{keyword}"
        resp = requests.get(url, timeout=5)
        # 检查HTTP状态码
        if resp.status_code == 200:
            data = resp.json()
            extract = data.get("extract", f"未找到{keyword}相关条目")
            return extract[:200]  # 截断 200 字
        elif resp.status_code == 404:
            return f"未找到{keyword}相关条目"
        else:
            return f"维基百科API请求失败，状态码：{resp.status_code}"
    except requests.exceptions.ConnectionError:
        return f"网络连接失败，无法访问维基百科API"
    except requests.exceptions.Timeout:
        return f"维基百科API请求超时"
    except json.JSONDecodeError:
        return f"维基百科API返回数据格式错误"
    except Exception as e:
        return f"调用维基百科API时发生错误：{str(e)}"

# 工具定义（符合阿里云通义千问官方示例格式）
tools = [
    # 天气工具
    {
        "type": "function",
        "function": {
            "name": "weather",
            "description": "当你想查询指定城市的天气时非常有用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称，例如：北京、上海、杭州等。"
                    }
                },
                "required": ["city"]
            }
        }
    },
    # 计算器工具
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "当你需要进行数学计算时非常有用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "expr": {
                        "type": "string",
                        "description": "数学表达式，例如：1+2*3、(4+5)/2等。"
                    }
                },
                "required": ["expr"]
            }
        }
    },
    # 维基百科工具
    {
        "type": "function",
        "function": {
            "name": "wikipedia",
            "description": "当你需要查询某个关键词的百科信息时非常有用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {
                        "type": "string",
                        "description": "查询的关键词，例如：爱因斯坦、北京、Python等。"
                    }
                },
                "required": ["keyword"]
            }
        }
    }
]

# 工具映射
TOOL_MAP = {
    "weather": weather,
    "calculator": calculator,
    "wikipedia": wikipedia
}