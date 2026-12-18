# 从一次歌词解析读懂 LyricLens

先打开[运行说明](README.md)，用 Demo 跑通页面。接下来做一个小实验。输入下面的歌词，点「开始解析歌词」，再分别查看「逐句翻译」和「押韵与结构」。

```text
[Verse]
First line

[Chorus]
Sing it twice
Sing it twice
```

你应该看到三行正文，最后两行相同。方括号中的文字标记段落，空行分隔段落。它们都不占正文行号。记住这个例子，后面的校验和测试都围绕这个规则。

## 一次点击经过了哪些代码

| 在哪里看 | 搜索哪个名字 | 这里负责什么 |
| --- | --- | --- |
| [static/index.html](static/index.html) | `runAnalyze` | 读取标题、歌词、语言和开关。请求期间禁用按钮，结束后恢复 |
| [static/index.html](static/index.html) | `buildClientDemoFallback` | 网页开启 Demo 时，在浏览器本地生成预览，歌词不会发到模型 |
| [app.py](app.py) | `AnalyzeRequest` | 网页关闭 Demo 后，把 JSON 发往 `/api/analyze`。FastAPI 在进入处理函数之前先验证请求 |
| [app.py](app.py) | `analyze_lyrics` | 决定使用 Demo、服务器配置或用户提供的配置 |
| [prompts.py](prompts.py) | `SYSTEM_PROMPT` 和 `build_user_prompt` | 说明模型需要返回哪些字段，把歌词和目标语言组织成消息 |
| [provider.py](provider.py) | `request_analysis` | 通过 OpenAI Python SDK 发送请求，处理超时、认证失败和格式兼容问题 |
| [app.py](app.py) | `LyricAnalysisResult` 和 `check_lyric_order` | 检查返回值的结构和每一行原文 |
| [static/index.html](static/index.html) | `renderResult` | 把结果显示在四个页签。普通文字使用 `textContent` 或 `escapeHtml`，避免把歌词当 HTML 执行 |

FastAPI 负责接收 HTTP 请求，Uvicorn 负责监听端口并运行 FastAPI。`uvicorn app:app` 中，第一个 `app` 指文件 `app.py`，第二个指该文件内的 `app = FastAPI(...)` 对象。

## 为什么还要检查模型输出

给模型的提示词相当于填写说明。模型仍可能漏掉重复副歌，或把两行合在一起。Pydantic 可以在展示结果之前检查字段类型、范围和字段之间的关系。

下面的示例可在项目根目录的 Python 交互窗口中执行。

```python
from app import _lyric_lines

lyrics = "[Verse]\nFirst line\n\n[Chorus]\nSing it twice\nSing it twice"
expected = _lyric_lines(lyrics)
assert expected == ["First line", "Sing it twice", "Sing it twice"]

missing = ["First line", "Sing it twice"]
assert set(missing) == set(expected)
assert missing != expected
```

`set` 会合并重复内容。直接比较列表才能保留顺序和重复次数。后端把翻译中的 `original` 与押韵中的 `text` 分别排成列表，两者都要和输入相等。还会检查行号是否从 1 连续递增。这样即使模型在两个模块中恰好都漏掉了同一句，接口也会返回 502。

检查通过只能说明数据结构和原文对齐。翻译是否地道、押韵是否准确仍需人工判断。

## 为什么密钥和地址要一起判断

一个人有权把自己的密钥发给自己选择的服务。服务器保管的密钥只能在部署者指定的地址使用。

| 请求情况 | 结果 |
| --- | --- |
| `demo=true` 或双方都没有密钥 | Demo，不访问模型 |
| 使用默认地址，未提供个人密钥 | 如果服务器配置了密钥，就用服务器配置 |
| 使用默认地址，提供个人密钥 | 使用个人密钥 |
| 另填地址，只有服务器有密钥 | 返回 400，不连接目标地址 |
| 另填地址，同时提供个人密钥 | 校验公网 HTTPS 地址，只发送个人密钥和必要的请求头 |

在 [app.py](app.py) 中找到下方分支。即使用户提供的地址只比默认地址多一个尾部斜杠，默认分支也会直接使用服务器保存的地址。

```python
if custom:
    if not user_key:
        raise HTTPException(400, "使用自定义 API 地址时，请同时填写自己的 API Key。")
    api_key, base_url = user_key, cfg.base_url
else:
    api_key, base_url = user_key or DEFAULT_API_KEY, DEFAULT_BASE_URL
```

**为什么还要检查自定义地址？** 服务器可能能访问普通访客看不到的内网服务。如果访客能让它随意代发请求，就可能滥用这项权限。这类风险称为服务端请求伪造（SSRF）。

[provider.py](provider.py) 先检查地址格式，再让 DNS 把域名解析成 IP。只要其中一个地址不符合公网条件，就拒绝本次请求。连接时直接使用已检查的 IP，同时保留原域名供服务器识别网站和 HTTPS 验证证书。这样可以避免检查后再次查询域名得到不同的地址。客户端也不会跟随重定向。可延伸阅读 [OWASP 的 SSRF 防护指南](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)。

**为什么移除允许所有来源的配置？** 页面和接口都由同一个服务提供，正常使用无需跨域。浏览器用跨来源资源共享（CORS）规则判断其他来源的网页能否读取响应。它无法确认调用者身份，直接发送 HTTP 请求的程序也可以省略 Origin。部署到公网仍需要认证和限流。参考 [FastAPI 的 CORS 说明](https://fastapi.tiangolo.com/tutorial/cors/)。

## 一次失败应该发几个请求

密钥错误时重复发送不会让密钥生效，还可能消耗额度。项目将 [OpenAI SDK 的自动重试](https://github.com/openai/openai-python#retries) 设为 `max_retries=0`。只有当服务以 400 或 422 明确表示不支持 `response_format` 时，才去掉这个可选参数再试一次。第二次失败就结束。

用户看到的是固定、可操作的错误提示。上游异常、模型原文和请求验证详情都可能包含私人信息。`invalid_request` 只根据错误字段挑选提示，避免直接返回整个请求。参见 [FastAPI 的请求验证异常处理](https://fastapi.tiangolo.com/tutorial/handling-errors/#override-request-validation-exceptions)。

## 如何读懂一条自动化测试

打开 [tests/test_app.py](tests/test_app.py)，搜索 `test_no_blind_retries_or_leaked_errors`。测试用虚构的密钥和预设的错误响应替代真实模型服务，同时让实际 SDK 组装请求。它记录发了几次请求，再检查三个条件。

1. 接口的状态码是否符合预期。
2. 请求列表中是否只有一条记录。
3. 返回给网页的内容里是否没有测试密钥和服务商的原始错误详情。

Windows 安装开发依赖后，可以只运行相关的几个测试，观察每个用例的名字和结果。

```powershell
.\.venv\Scripts\python.exe -m pytest -v -k "no_blind_retries or response_format or never_send_server_key"
.\.venv\Scripts\python.exe -m pytest -v -k "demo or bad_model_data"
```

`assert` 表示程序必须满足的条件。`pytest.mark.parametrize` 会把同一个检查应用到不同输入。`monkeypatch` 在测试期间临时替换网络或配置，测试结束后自动恢复。因此测试通过能证明代码在这些输入下的行为，无法证明某家外部服务今天一定可用。

## 修改代码后怎样检查发布内容

1. 运行 `python -m py_compile app.py prompts.py provider.py` 检查语法，再运行 `python -m pytest -q` 检查行为。这里的 `python` 指项目虚拟环境里的解释器。
2. 在浏览器中测试示例、切换语言、重复副歌和只有段落标题的输入。查看四个页签，并在浅色和深色主题中确认图表可读。
3. 修改示例时，维护 [static/assets/samples.js](static/assets/samples.js) 中的 `lyrics` 和 `result`。保留 `const SAMPLES = ` 开头和末尾分号，中间使用严格 JSON。浏览器直接加载它，后端只解析 JSON 并在启动时校验示例。
4. 如果引入新的 Tailwind 类，用 Node.js 的 `npx tailwindcss@3.4.17 -c tailwind.config.cjs -o static/assets/studio.css --minify` 重新生成样式。运行项目本身无需这一步。更新 Chart.js 时同时检查[第三方许可](static/assets/LICENSES.txt)。
5. 在独立分支上检查下面的 Git 输出。第一条显示工作区修改，第二条列出已受 Git 跟踪的前端文件，第三条说明哪些规则忽略本机配置，最后两条用来审查准备提交的内容。

```bash
git status --short --branch
git ls-files static
git check-ignore -v .env .venv/pyvenv.cfg
git diff --cached --stat
git diff --cached --check
```

Git 只会把已提交的文件提供给其他人。提交后可以用 `git archive --format=zip -o ../lyriclens-check.zip HEAD` 导出一份干净源码，在新目录解压后重新启动。这样最容易发现只存在于自己电脑上的文件。准备好后再通过拉取请求（Pull Request）审阅修改和自动检查结果。
