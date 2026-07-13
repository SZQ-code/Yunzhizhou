# Cloud Agent 最小 Neo4j 实施计划

## 阶段 1：仓库与密钥安全

1. 更新根目录 `.gitignore`，忽略 Python 缓存、运行日志和 `app/agent/.env`。
2. 新增 `app/agent/.env.example`，保留完整配置项但不含真实密钥。
3. 从 Git 索引移除 `app/agent/.env`，保留本地文件。
4. 删除本轮运行产生的未跟踪 `*.cpython-312.pyc`。

## 阶段 2：工具降级和 SSE 错误边界

1. 修改 `app/agent/tools/graph_tool.py`：
   - Neo4j 初始化失败后不在备用路径中再次连接。
   - 使用参数化关键词查询，避免拼接用户输入。
   - 所有数据库故障转换为稳定工具结果，不向 LangGraph 抛出。
2. 修改 `app/agent/agents/product_agent.py`：
   - 图谱不可用时明确要求继续调用向量检索。
3. 修改 `app/service/chat_service.py`：
   - 捕获 Agent 执行异常。
   - 始终返回用户可理解的 SSE 内容和 `done=true`。

## 阶段 3：Neo4j 与导入工具

1. 新增 `app/agent/scripts/import_knowledge_graph.py`：
   - 接受一个或多个 JSON 文件。
   - 校验节点标签、关系类型和边引用完整性。
   - 使用参数化属性和 `MERGE` 增量导入。
   - 输出导入后的节点、关系数量。
2. 使用 `neo4j:5.26-community` 创建 `cloud-agent-neo4j` 容器：
   - 仅绑定 `127.0.0.1:7474` 和 `127.0.0.1:7687`。
   - 使用命名卷 `cloud-agent-neo4j-data`。
   - 安装 APOC 插件，满足 LangChain 图谱 Schema 探测要求。
3. 将本地 `.env` 指向 Neo4j 和现有本地 Milvus。
4. 导入：
   - `mock_data/ecs_product_info.json`
   - `mock_data/ecs_network_security.json`

## 阶段 3.5：向量模型兼容

1. 将文档检索、长期记忆和语义缓存统一到 OpenAI 兼容 Embedding 接口。
2. 使用 `text-embedding-v4`、1024 维向量，并创建独立的 v4 集合，避免与旧维度 Schema 冲突。
3. 重新导入本地 Markdown 产品文档并验证向量检索来源。

## 阶段 4：验证

1. 运行 Python 语法与导入检查。
2. 运行前端 `npm run build`。
3. 验证 Neo4j Browser、Bolt 连接、节点数、关系数和重复导入幂等性。
4. 重启 FastAPI，验证前端、OpenAPI 和真实聊天请求。
5. 停止 Neo4j，验证聊天仍返回完整 SSE；随后重新启动容器。
6. 检查 Git 状态，确认没有真实密钥和生成缓存进入提交。

## 阶段 5：提交

1. 审查差异，仅暂存本次实现文件和 `.env` 的索引删除。
2. 提交实现和验证所需文件。
3. 保持前端、后端、Neo4j 和 Milvus 处于可使用状态。
