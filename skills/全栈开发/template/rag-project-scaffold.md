# RAG 项目脚手架模板

## 目录结构

```
my-rag-app/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 入口
│   │   ├── config.py            # 配置（模型、向量库、分块参数）
│   │   ├── ingestion/           # 文档导入
│   │   │   ├── loader.py        # 文档解析
│   │   │   ├── chunker.py       # 分块
│   │   │   └── embedder.py      # 向量化 + 入库
│   │   └── retrieval/           # 检索
│   │       ├── retriever.py     # 检索策略（Hybrid / HyDE）
│   │       ├── reranker.py      # 重排序
│   │       └── generator.py     # LLM 生成
│   ├── tests/
│   └── requirements.txt
├── frontend/                    # 前端（可选）
│   └── ...
├── data/                        # 文档存放
│   └── source/
├── evals/                       # 评估
│   ├── dataset.json            # 评估集
│   └── run_evals.py            # RAGAS / DeepEval
└── docker-compose.yml
```

## 起步命令

```bash
# 后端
pip install fastapi uvicorn chromadb llama-index litellm sentence-transformers

# 评估
pip install ragas deepeval

# 启动
uvicorn app.main:app --reload
```
