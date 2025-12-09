# Agent-Lite

基于 ReAct 范式的轻量级智能体，1.3B 参数模型即可实现工具调用，成本降低 90%。

## 性能指标

| 模型 | Prompt 方法 | 工具准确率 | 参数准确率 | 整体成功率 |
|------|-------------|------------|------------|------------|
| qwen-plus | Zero-shot | 93.33% | 73.33% | 73.33% |
| qwen-plus | Few-shot | **100.00%** | **86.67%** | **86.67%** |

## 🚀 快速开始

```bash
git clone https://github.com/DouleStrong/Agent-Lite.git
cd Agent-Lite
pip install -r requirements.txt

# 设置 API Key (DashScope)
echo "DASHSCOPE_API_KEY=sk-xxxxx" &gt; .env

# 运行评测
python scripts/react_inference_api.py

# API 服务

## 启动服务
python app/fastapi_server.py

## 调用接口
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "北京天气？"}'

![alt text](image.png)