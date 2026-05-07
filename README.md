\# RAG Roleplay System



基于 RAG 的多角色扮演智能对话系统。



本项目用于学习和实践一个完整的 RAG 工程链路：



```text

用户问题

→ 角色选择

→ 知识库检索

→ 相关性过滤

→ 可选 rerank

→ prompt\_builder 拼接最终提示词

→ LLM 回答

→ 返回 answer / references / debug\_trace

```



当前项目重点不是只做一个“能回答问题”的 Demo，而是把它逐步工程化：



```text

1\. 能上传知识库

2\. 能切分 chunk

3\. 能写入 Milvus

4\. 能按角色绑定知识库检索

5\. 能构造 Prompt

6\. 能调用 MiMo / mock LLM

7\. 能返回 references

8\. 能输出 debug\_trace

9\. 能用 pytest 自动回归测试

10\. 能用 dev.py 统一管理开发命令

```



\---



\## 1. 当前核心能力



\### 1.1 多角色对话



当前系统支持通过 `role\_id` 选择角色。



示例角色：



```text

role\_id = 3

role\_name = 法律顾问

role\_type = lawyer

kb\_id = abc123

```



角色信息通常来自普通数据库，不是 Milvus。



角色字段含义：



```text

role\_id      角色 ID，用来定位具体角色

role\_name    角色名称，例如“法律顾问”

role\_type    角色类型，例如 lawyer / doctor / friend

kb\_id        当前角色绑定的知识库 ID

```



\---



\### 1.2 RAG 检索链路



核心链路：



```text

/chat

→ app/api/routes/chat.py

→ app/services/chat\_service.py

→ app/rag/retriever.py

→ Milvus

→ app/rag/reranker.py

→ app/services/prompt\_builder.py

→ app/services/llm\_service.py

```



其中：



```text

/chat               对话入口

/kb/upload          上传 PDF 并写入知识库

/search             搜索知识库 chunk

/roles              查看角色

prompt\_builder.py   拼接角色、人设、历史、知识库资料、用户问题

retriever.py        从 Milvus 检索相关 chunk

llm\_service.py      调用 MiMo 或 mock LLM

```



\---



\### 1.3 references



`references` 不是知识库本身，而是：



```text

本次问题从知识库里检索出来、最终用于回答的资料片段

```



示例：



```json

"references": \[

&#x20; {

&#x20;   "file\_name": "xxx.pdf",

&#x20;   "page\_num": 2,

&#x20;   "text": "第四条 个人信息是以电子或者其他方式记录的...",

&#x20;   "kb\_id": "abc123",

&#x20;   "score": 1.1

&#x20; }

]

```



如果：



```json

"references": \[]

```



通常说明：



```text

1\. 没有检索到资料

2\. 检索到了但被过滤掉了

3\. 角色没有绑定正确 kb\_id

4\. Milvus 没有数据

5\. query 和当前知识库不相关

```



\---



\### 1.4 context 和 references 的区别



```text

context     进入 prompt 的知识库资料，给 LLM 看

references 返回给前端/用户看的引用来源

```



一句话：



```text

context 是给模型用的；

references 是给用户和调试用的。

```



\---



\### 1.5 prompt\_used



`prompt\_used` 是最终送给 LLM 的完整提示词。



它通常包括：



```text

1\. 角色设定

2\. 角色类型

3\. 角色描述

4\. 行为规则

5\. 历史对话

6\. 知识库资料

7\. 用户问题

8\. 回答要求

```



如果 `prompt\_used` 为空，常见原因是：



```text

1\. 没有相关 context

2\. 系统提前跳过 LLM

3\. role\_id 不存在

4\. /chat 在无资料情况下直接返回

```



\---



\## 2. 当前项目结构



当前推荐结构：



```text

rag-roleplay-system/

├── app/

│   ├── api/

│   │   └── routes/

│   │       ├── chat.py

│   │       ├── kb.py

│   │       ├── roles.py

│   │       ├── search.py

│   │       ├── prompt.py

│   │       └── conversations.py

│   ├── core/

│   │   └── config.py

│   ├── db/

│   │   ├── base.py

│   │   ├── models.py

│   │   └── session.py

│   ├── rag/

│   │   ├── chunker.py

│   │   ├── embedder.py

│   │   ├── milvus\_store.py

│   │   ├── pdf\_parser.py

│   │   ├── reranker.py

│   │   ├── retriever.py

│   │   └── text\_cleaner.py

│   ├── services/

│   │   ├── chat\_service.py

│   │   ├── llm\_service.py

│   │   ├── memory\_service.py

│   │   ├── prompt\_builder.py

│   │   └── role\_service.py

│   ├── prompts/

│   │   ├── friend.txt

│   │   ├── doctor.txt

│   │   └── lawyer.txt

│   └── main.py

├── scripts/

│   ├── test\_all.py

│   └── test\_all.ps1

├── tests/

│   ├── test\_chat\_fast\_mock.py

│   ├── test\_chat\_regression.py

│   └── test\_milvus\_connection.py

├── .vscode/

│   ├── settings.json

│   └── tasks.json

├── .gitignore

├── dev.py

├── docker-compose.yml

├── pytest.ini

├── README.md

└── requirements.txt

```



\---



\## 3. 关键目录说明



\### app/api/routes



接口入口层。



主要作用：



```text

接收 HTTP 请求

校验请求参数

调用 service 层

返回响应

```



常见文件：



```text

chat.py     /chat 对话接口

kb.py       /kb/upload、/kb/documents 知识库接口

search.py   /search 检索接口

roles.py    /roles 角色接口

```



\---



\### app/services



业务编排层。



主要作用：



```text

把多个模块串起来，完成完整业务流程

```



核心文件：



```text

chat\_service.py      /chat 总指挥

prompt\_builder.py    拼最终 prompt

llm\_service.py       调用 MiMo 或 mock

role\_service.py      读取角色

memory\_service.py    写入会话记忆

```



\---



\### app/rag



RAG 核心层。



主要作用：



```text

PDF 解析

文本清洗

文本切分

向量化

写入 Milvus

从 Milvus 检索

rerank

```



核心文件：



```text

pdf\_parser.py      解析 PDF

chunker.py         切分 chunk

embedder.py        embedding

milvus\_store.py    写入 / 管理 Milvus

retriever.py       从 Milvus 搜索

reranker.py        对候选结果重排

```



\---



\### app/db



普通数据库层。



普通数据库不是知识库本身，它主要存：



```text

角色

知识库记录

文档记录

会话记录

元数据

```



Milvus 才是向量知识库，存的是 chunk 和 embedding。



\---



\### tests



测试目录。



当前有三类测试：



```text

test\_chat\_fast\_mock.py       快速 mock 测试，不依赖真实 MiMo / Milvus

test\_chat\_regression.py      真实链路测试，依赖 Milvus / MiMo / rerank

test\_milvus\_connection.py    Milvus 连接测试

```



\---



\### scripts



脚本目录。



```text

test\_all.py     Python 版测试启动器，推荐日常使用

test\_all.ps1    PowerShell 版测试启动器，可选使用

```



推荐优先使用：



```powershell

python scripts/test\_all.py fast

```



\---



\## 4. 环境变量



项目根目录需要 `.env`。



示例：



```env

LLM\_PROVIDER=mimo

LLM\_BASE\_URL=https://api.xiaomimimo.com/v1

LLM\_MODEL=mimo-v2.5-pro

LLM\_API\_KEY=你的真实key



MILVUS\_HOST=127.0.0.1

MILVUS\_PORT=19530

```



注意：



```text

.env 里可能有真实 API Key，不能提交到 Git。

```



`.gitignore` 已经配置忽略：



```text

.env

.env.local

.env.\*.local

```



如果要给别人示例，可以新建：



```text

.env.example

```



里面只放假的示例值。



\---



\## 5. 启动项目



\### 5.1 进入项目根目录



```powershell

cd C:\\Users\\huangping\\Desktop\\rag-roleplay-system

```



确认目录：



```powershell

pwd

```



应该看到：



```text

C:\\Users\\huangping\\Desktop\\rag-roleplay-system

```



\---



\### 5.2 启动后端



推荐用统一入口：



```powershell

python dev.py server

```



等价于：



```powershell

python -m uvicorn app.main:app --reload

```



启动成功后，会看到类似：



```text

Uvicorn running on http://127.0.0.1:8000

Application startup complete.

```



\---



\### 5.3 打开 Swagger



浏览器打开：



```text

http://127.0.0.1:8000/docs

```



或者运行：



```powershell

python dev.py docs

```



Swagger 里可以测试：



```text

/chat

/search

/kb/upload

/kb/documents

/roles

```



\---



\## 6. 常用开发命令



\### 查看项目路径



```powershell

python dev.py where

```



用途：



```text

确认当前 dev.py 是否在正确项目根目录

查看 app / tests / scripts / pytest.ini 位置

```



\---



\### 快速测试



日常改代码后优先跑：



```powershell

python dev.py fast

```



理想结果：



```text

5 passed

ALL SELECTED TESTS PASSED: fast

PASSED

```



这个测试不依赖真实 MiMo，不依赖真实 Milvus，不依赖真实 reranker。



\---



\### Milvus 连接测试



怀疑 Docker / Milvus 有问题时跑：



```powershell

python dev.py milvus

```



理想结果：



```text

尝试连接 Milvus: 127.0.0.1:19530

连接成功！Milvus 版本：v2.4.0

1 passed

```



\---



\### 真实链路测试



改了 RAG、Milvus、rerank、prompt、LLM 调用后跑：



```powershell

python dev.py integration

```



理想结果：



```text

5 passed

ALL SELECTED TESTS PASSED: integration

PASSED

```



这个测试会真实走：



```text

FastAPI

→ /chat

→ role 查询

→ Milvus 检索

→ 过滤

→ rerank

→ prompt\_builder

→ MiMo

→ debug\_trace

```



所以它比 fast 慢。



\---



\### 全部测试



```powershell

python dev.py all

```



运行顺序：



```text

fast

milvus

integration

```



\---



\## 7. scripts/test\_all.py 用法



除了 `dev.py`，也可以直接用脚本：



```powershell

python scripts/test\_all.py fast

python scripts/test\_all.py milvus

python scripts/test\_all.py integration

python scripts/test\_all.py all

```



兼容旧写法：



```powershell

python scripts/test\_all.py --mode fast

```



推荐记短写法：



```powershell

python scripts/test\_all.py fast

```



\---



\## 8. pytest 分类



项目使用 pytest marker 分类测试。



配置文件：



```text

pytest.ini

```



内容逻辑：



```ini

\[pytest]

testpaths = tests

python\_files = test\_\*.py

python\_functions = test\_\*

addopts = --strict-markers

markers =

&#x20;   fast: 快速 mock 测试，不依赖真实 Milvus / MiMo / reranker

&#x20;   integration: 真实链路测试，依赖 Milvus / MiMo / reranker

&#x20;   milvus: Milvus 连接测试

```



手动运行方式：



```powershell

python -m pytest -q tests -m fast -s

python -m pytest -q tests -m milvus -s

python -m pytest -q tests -m integration -s

```



说明：



```text

passed      通过的测试

deselected  被 marker 排除的测试，不是错误

failed      失败的测试

warning     警告，不一定是失败，但需要关注

```



\---



\## 9. VS Code 任务



项目配置了：



```text

.vscode/settings.json

.vscode/tasks.json

```



\### 9.1 settings.json



作用：



```text

让 VS Code 新终端尽量从项目根目录打开

统一文件编码为 utf8

减少站错目录的问题

```



\### 9.2 tasks.json



支持这些任务：



```text

RAG: fast tests

RAG: milvus test

RAG: integration tests

RAG: all tests

RAG: start server

RAG: open docs

RAG: where

```



运行方式：



```text

Ctrl + Shift + P

→ Tasks: Run Task

→ 选择任务

```



推荐最常用：



```text

RAG: fast tests

```



\---



\## 10. /chat 请求示例



\### 10.1 法律问题



请求：



```json

{

&#x20; "session\_id": "default\_session",

&#x20; "role\_id": 3,

&#x20; "query": "什么是个人信息？",

&#x20; "history": "",

&#x20; "top\_k": 5,

&#x20; "use\_rerank": false

}

```



期望：



```text

decision = answer\_with\_references

retrieval\_scope = role\_kb

used\_global\_fallback = false

references\_count > 0

provider = mimo

llm\_success = true

```



\---



\### 10.2 无关问题



请求：



```json

{

&#x20; "session\_id": "default\_session",

&#x20; "role\_id": 3,

&#x20; "query": "高血压能不能喝咖啡？",

&#x20; "history": "",

&#x20; "top\_k": 5,

&#x20; "use\_rerank": false

}

```



期望：



```text

decision = no\_relevant\_context

retrieval\_scope = role\_kb

used\_global\_fallback = false

references\_count = 0

provider = skipped

llm\_success = false

error = no\_relevant\_context

```



\---



\### 10.3 错误角色



请求：



```json

{

&#x20; "session\_id": "default\_session",

&#x20; "role\_id": 9999,

&#x20; "query": "什么是个人信息？",

&#x20; "history": "",

&#x20; "top\_k": 5,

&#x20; "use\_rerank": false

}

```



期望：



```text

decision = role\_not\_found

references\_count = 0

provider = None

llm\_success = None

error = 角色不存在

```



\---



\## 11. debug\_trace 字段说明



`debug\_trace` 是 `/chat` 的链路检查报告。



字段说明：



```text

decision              系统本次回答决策

role\_id               用户选择的角色 ID

role\_name             角色名称

role\_type             角色类型

kb\_id                 当前角色绑定的知识库 ID

query                 用户问题

top\_k                 最终希望返回的资料数量

use\_rerank            是否启用重排

recall\_num            实际召回数量

retrieval\_scope       检索范围，role\_kb 或 global

used\_global\_fallback  是否退回全局检索

route\_warning         路由风险提醒

raw\_retrieved\_count   原始检索数量

filtered\_count        过滤后数量

final\_context\_count   最终进入 prompt 的资料数量

references\_count      返回给用户的引用数量

max\_evidence\_score    最高证据分数

min\_evidence\_score    最低证据分数

avg\_evidence\_score    平均证据分数

evidence\_warning      证据质量提醒

provider              使用的模型提供方

llm\_success           LLM 是否成功

error                 错误信息

```



\---



\## 12. decision 含义



```text

answer\_with\_references      有 references，并成功回答

answer\_without\_references   有回答，但没有 references

no\_retrieval\_result         原始检索没有结果

no\_relevant\_context         检索到了，但过滤后没有相关资料

no\_context                  最终没有 context

role\_not\_found              role\_id 不存在

llm\_error                   LLM 调用失败

empty\_answer                没有生成有效回答

```



\---



\## 13. evidence\_warning 含义



```text

null / None          证据状态正常

no\_references        没有引用资料

low\_evidence\_score   证据分数偏低

```



注意：



```text

Milvus score 不一定永远是 0 到 1。

不同 metric\_type 下 score 含义不同。

当前 evidence\_warning 只是调试提醒，不是最终质量判断。

```



\---



\## 14. top\_k 和 recall\_num



```text

top\_k       最终希望给用户/模型的资料数量

recall\_num  实际先从 Milvus 召回的数量

```



当前逻辑：



```text

use\_rerank = false

→ recall\_num = top\_k



use\_rerank = true

→ recall\_num = top\_k \* 3

```



原因：



```text

rerank 需要先多召回一些候选资料，再从里面选出最相关的 top\_k。

```



\---



\## 15. chunk 是什么



chunk 是从文档里切出来的小文本块。



完整流程：



```text

PDF

→ 解析文本

→ 清洗文本

→ 切成 chunk

→ embedding

→ 写入 Milvus

```



为什么要 chunk：



```text

1\. 原文太长，不能直接全部塞给模型

2\. 检索时需要找到最相关的小片段

3\. chunk 越合理，RAG 回答越稳定

```



\---



\## 16. embedding 维度



当前本地 embedding 是：



```text

768 维

```



重要规则：



```text

embedding 生成的维度必须和 Milvus collection 里的 vector 字段维度一致。

```



如果不一致，常见报错：



```text

dimension mismatch

field schema not match

embedding field not found

```



\---



\## 17. Milvus 和 Docker



Docker 的作用：



```text

帮你把 Milvus、etcd、MinIO 等依赖服务打包运行起来。

```



你可以粗略理解为：



```text

Docker 帮你一次性装好并运行一组复杂服务，避免你手动安装一堆依赖。

```



常用检查命令：



```powershell

docker ps

Test-NetConnection 127.0.0.1 -Port 19530

python dev.py milvus

```



如果看到：



```text

Fail connecting to server on xxx:19530

```



通常说明：



```text

1\. Milvus 没启动

2\. Docker Desktop 没开

3\. 端口不对

4\. app 配置里的 MILVUS\_HOST / MILVUS\_PORT 不对

```



\---



\## 18. 常见报错



\### 18.1 找不到脚本



报错：



```text

can't open file 'C:\\\\Users\\\\huangping\\\\scripts\\\\test\_all.py'

```



原因：



```text

你站在 C:\\Users\\huangping，不在项目根目录。

```



解决：



```powershell

cd C:\\Users\\huangping\\Desktop\\rag-roleplay-system

python scripts/test\_all.py fast

```



\---



\### 18.2 PowerShell 不允许运行 ps1



报错：



```text

因为在此系统上禁止运行脚本

UnauthorizedAccess

PSSecurityException

```



解决：



```powershell

Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

.\\scripts\\test\_all.ps1 -Mode fast

```



更推荐直接用 Python 版：



```powershell

python scripts/test\_all.py fast

```



\---



\### 18.3 pytest 扫到整个用户目录



现象：



```text

AppData

Cookies

PermissionError: \[WinError 5] 拒绝访问

788 errors during collection

```



原因：



```text

你没有站在项目根目录，pytest 从 C:\\Users\\huangping 开始乱扫。

```



解决：



```powershell

cd C:\\Users\\huangping\\Desktop\\rag-roleplay-system

python dev.py fast

```



或者指定 tests：



```powershell

python -m pytest -q tests -m fast -s

```



\---



\### 18.4 SyntaxError: Perhaps you forgot a comma?



常见原因：



```text

Python 字典里两个字段之间少了英文逗号

```



错误示例：



```python

"llm\_success": True

"error": None

```



正确示例：



```python

"llm\_success": True,

"error": None

```



\---



\### 18.5 Input should be a valid string



常见原因：



```text

接口或函数需要字符串，但你传了 None / dict / list / int

```



排查：



```text

1\. 看报错指向哪个字段

2\. 检查 Swagger 请求体

3\. 检查 Pydantic schema

4\. 检查传给 LLM / embedding 的值是不是字符串

```



\---



\### 18.6 latin-1 codec can't encode characters



常见原因：



```text

HTTP headers 里出现中文

```



处理思路：



```text

1\. 不要把中文放到 header

2\. 中文放 body JSON

3\. 确保 JSON 使用 utf-8

```



\---



\## 19. Git 存档规则



提交前固定流程：



```powershell

python dev.py fast

python dev.py milvus

python dev.py integration

git status --short

```



确认没有问题后，再提交。



推荐提交：



```powershell

git add .gitignore

git add README.md

git add pytest.ini

git add dev.py

git add scripts/test\_all.py

git add scripts/test\_all.ps1

git add tests/test\_chat\_fast\_mock.py

git add tests/test\_chat\_regression.py

git add tests/test\_milvus\_connection.py

git add .vscode/settings.json

git add .vscode/tasks.json



git commit -m "Add developer workflow and test automation"

```



\---



\## 20. 不应该提交的文件



这些通常不应该进 Git：



```text

.env

venv/

.venv/

\_\_pycache\_\_/

.pytest\_cache/

data/

uploads/

logs/

\*.log

\*.db

\*.sqlite

\*.sqlite3

```



原因：



```text

.env       可能有 API Key

venv       体积大，可重新安装

\_\_pycache\_\_ Python 自动生成

data       本地上传资料，不一定适合入库

logs       运行日志，可再生成

db 文件     本地运行数据，容易污染项目

```



\---



\## 21. 推荐日常开发流程



\### 改普通业务逻辑



```powershell

python dev.py fast

```



通过后再继续。



\---



\### 改 RAG 主链路



涉及这些文件时：



```text

chat\_service.py

retriever.py

reranker.py

prompt\_builder.py

llm\_service.py

milvus\_store.py

embedder.py

```



跑：



```powershell

python dev.py fast

python dev.py integration

```



\---



\### 怀疑 Milvus / Docker 出问题



```powershell

docker ps

python dev.py milvus

```



\---



\### 启动后端手动测 Swagger



```powershell

python dev.py server

```



浏览器打开：



```text

http://127.0.0.1:8000/docs

```



\---



\## 22. 当前阶段测试状态



截至当前阶段，推荐目标状态：



```text

fast         5 passed

milvus       1 passed

integration  5 passed

warnings     0

```



当前测试入口：



```powershell

python dev.py fast

python dev.py milvus

python dev.py integration

python dev.py all

```



\---



\## 23. 学习路线备注



当前阶段你已经完成：



```text

Day60–Day67：/chat debug\_trace、RAG 证据质量、无资料跳过 LLM

Day68–Day73：回归测试、pytest、fast mock 测试

Day74–Day75：README、pytest marker 分类

Day76–Day79：PowerShell / Python 测试启动器

Day80–Day81：dev.py、VS Code tasks

Day82：Git checkpoint 准备

```



下一阶段建议：



```text

1\. 不再大改主链路

2\. 先 Git commit 保存稳定状态

3\. 再开始学习每个文件的职责和调用关系

4\. 每次改代码前先跑 python dev.py fast

```



\---



\## 24. 最重要的三条命令



日常第一条：



```powershell

python dev.py fast

```



真实链路检查：



```powershell

python dev.py integration

```



启动后端：



```powershell

python dev.py server

```



记住一句：



```text

测试通过后再 commit；commit 是项目的安全存档点。

```

