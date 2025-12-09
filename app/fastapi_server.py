import os
import sys
import json
import time
import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入推理功能
from scripts.react_inference import react_inference_api
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 加载prompt模板
with open("prompts/react.txt", "r", encoding="utf-8") as f:
    prompt_template = f.read().strip()

# 创建FastAPI应用
app = FastAPI(title="Agent-Lite API", version="1.0", description="智能体工具调用API")

# 请求模型
class ChatRequest(BaseModel):
    query: str
    max_tokens: int = 500

# 响应模型
class ChatResponse(BaseModel):
    query: str
    tool: str
    param: str
    observation: str
    latency_ms: int
    full_text: str

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """智能体聊天接口"""
    try:
        start_time = time.time()
        
        # 调用推理功能
        result = react_inference_api(request.query, prompt_template)
        
        # 计算延迟
        latency_ms = int((time.time() - start_time) * 1000)
        
        # 构造响应
        response = ChatResponse(
            query=result["query"],
            tool=result["tool_name"],
            param=result["param"],
            observation=result["observation"],
            latency_ms=latency_ms,
            full_text=result["full_text"]
        )
        
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """健康检查接口"""
    return {"status": "healthy", "message": "Agent-Lite API is running"}

if __name__ == "__main__":
    # 启动服务
    uvicorn.run(
        app="fastapi_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
