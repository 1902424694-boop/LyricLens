# LyricLens

LyricLens is an open-source lyrics analyzer for music lovers, translators and songwriters. It combines line-by-line translation, a mood chart, rhyme and structure analysis, and songwriting ideas in a single browser interface.

**Quick start** · Use Python 3.11 or newer. In a virtual environment, run `python -m pip install -r requirements.txt` and `python -m uvicorn app:app --host 127.0.0.1 --port 8000`. Open [the studio](http://127.0.0.1:8000/). Demo works without a key. Live mode needs an OpenAI-compatible Chat Completions endpoint. Keep the service private unless you add authentication and rate limits.

## 先体验 Demo

LyricLens 可以逐句对照歌词、查看情绪曲线和意象色板、拆解押韵与段落，也可以提供和弦走向和改写建议。网页使用原生 HTML、Tailwind CSS 和 Chart.js，后端使用 FastAPI。项目已附带页面所需的样式、图表和示例，运行时无需 Node.js 或外部 CDN。

- **只看演示**时，解压完整项目，直接打开 [static/index.html](static/index.html)。请保留旁边的 `assets` 目录。
- **使用后端或学习接口**时，按下方步骤启动服务。首页默认打开 Demo，点击「载入示例歌词」中的任一首，再切换右侧四个页签。
- **第一次读源码**时，参考[开发与测试指南](DEVELOPMENT.md)。它用一首带重复副歌的短歌词串起前端、接口、模型和测试。

| 示例 | 原文 → 内置译文 | 正文行数 |
| --- | --- | ---: |
| Neon Rain on Line 4 | 英文 → 中文 | 10 |
| 晚风车站 | 中文 → 英文 | 8 |
| Midnight Seoul | 韩英混合 → 中文 | 6 |

Demo 在完整歌词与目标语言都匹配时才显示内置译文。它忽略空行和行首尾空格，保留段落标题、标点和大小写。修改歌词或换成其他目标语言后会显示「仅展示原文」。自定义歌词的音节、情绪和押韵为规则预览，真正的翻译与深入分析需要实时模型。

## Windows 安装和运行

推荐先安装 [Python 3.12](https://www.python.org/downloads/windows/)，项目最低要求 Python 3.11。将源码 ZIP 完整解压，在包含 `app.py`、`requirements.txt` 和 `static` 的文件夹中打开 PowerShell。使用 Git 的开发者也可以在克隆的仓库中运行相同命令。

```powershell
py -3.12 --version
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000
```

打开 [http://127.0.0.1:8000/](http://127.0.0.1:8000/)。保持终端窗口打开，按 `Ctrl+C` 可以停止服务。下次进入同一目录，执行最后一行即可。

`.venv` 是项目专用的 Python 环境。直接运行其中的 `python.exe` 可以避开 PowerShell 脚本执行策略的限制，无需修改系统设置。

- 如果已安装 Python 3.11，把前两行的 `-3.12` 改为 `-3.11`。如果没有 `py` 命令，先确认 `python --version` 为 3.11 或更高，再把 `py -3.12` 换成 `python`。
- 如果出现 `No module named uvicorn`，确认安装依赖与启动使用的是同一个 `.venv\Scripts\python.exe`。
- 如果 8000 端口被占用，将最后一行的端口改为 `8001`，浏览器也改用 [http://127.0.0.1:8001/](http://127.0.0.1:8001/)。
- 如果找不到 `static/assets/samples.js`，检查是否完整解压。Git 用户可以执行 `git ls-files static` 确认前端已纳入版本管理。

## macOS 和 Linux

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

## 配置实时模型

**通过服务器配置**时，先在项目根目录复制[环境变量模板](.env.example)。如果已有 `.env`，直接编辑它。

```powershell
# Windows PowerShell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

```bash
# macOS / Linux
test -f .env || cp .env.example .env
```

在 `.env` 中填写同一服务商的三个参数。密钥只写入本地 `.env` 或部署平台的密钥管理功能。修改后重启后端，打开网页的「API 设置」，关闭 Demo，三个输入框都留空，点击「应用设置」再解析。

| 变量 | 作用 |
| --- | --- |
| `OPENAI_API_KEY` | 服务器保管的密钥。留空且用户也没有提供密钥时，使用 Demo |
| `OPENAI_BASE_URL` | 可信的服务根地址，默认 `https://api.openai.com/v1`，无需附加 `/chat/completions` |
| `OPENAI_MODEL` | 模型标识，默认 `gpt-4o-mini`。请确认账号对所选模型有权限 |

模板中附有 DeepSeek、Gemini 兼容端点、通义千问和 Ollama 的示例。使用本地 Ollama 时，由运行后端的人在 `.env` 中指定 `http://localhost:11434/v1`、本机已安装的模型名，以及本地服务所需的密钥或占位值。容器里的 `localhost` 指向容器本身。

**通过网页临时配置**时，请使用自己信任的 LyricLens 服务，关闭 Demo 并先选服务商或填地址，再填模型和相应的个人密钥。更改地址会清空输入框中的旧密钥。网页不会主动把密钥写入本地存储。通过 FastAPI 使用实时分析时，密钥和歌词都会经过后端，歌词和分析指令会发给所选模型服务。直接打开 HTML 的独立预览只能使用浏览器允许跨域访问的 HTTPS 服务，推荐通过 FastAPI 运行实时分析。

### 部署边界

- 服务器的密钥只用于它自己配置的地址。指定其他地址需要自带密钥，且仅允许解析到公网的 HTTPS 地址。禁止自动跟随跳转，模型客户端不读取系统代理环境变量。需要访问内网服务时，请由部署者配置默认地址。
- 网页和 API 默认使用同一个来源。浏览器中，请通过同一协议、域名和端口访问。部署在反向代理后时，正确传递主机名和协议，只信任已知代理。
- **应用没有内置登录或限流。** 能访问后端的人可能消耗服务器密钥的额度。公开部署前请配置 HTTPS、身份验证、限流、请求体大小限制、模型预算和出站网络策略。避免记录请求正文、授权头或调试日志。不要把私密文件放进公开提供的 `static/`。
- `.gitignore` 和 `.dockerignore` 分别保护 Git 提交和镜像构建上下文。它们不能抹掉已有历史。密钥一旦误公开，应立即向服务商撤销并更换。

## 接口与自检

| 请求 | 用途 |
| --- | --- |
| `GET /` | 打开工作台 |
| `GET /api/health` | 查看服务、后端密钥配置状态与默认模式。不会测试模型是否可用 |
| `POST /api/analyze` | 提交 JSON，返回 `meta`、`translation`、`emotion`、`rhyme_structure` 和 `inspiration` |

服务运行时也可以访问 [FastAPI 交互文档](http://127.0.0.1:8000/docs)。在另一个 PowerShell 窗口尝试下方请求。`demo = $true` 会阻止访问外部模型。

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/health
$payload = @{
    lyrics = "[Verse]`nFirst line`n[Chorus]`nSing it twice`nSing it twice"
    target_language = "Chinese"
    demo = $true
} | ConvertTo-Json
$result = Invoke-RestMethod -Uri http://127.0.0.1:8000/api/analyze -Method Post -ContentType "application/json" -Body $payload
$result.translation.lines | Format-Table index, section, original
```

预期三行，序号连续，最后两行均保留。`lyrics` 去除首尾空白后需有 4 至 12000 个字符，且至少有一行正文。`title` 可选，最长 120 个字符。`target_language` 默认为 `Chinese`，网页另提供 `English`、`Japanese` 和 `Korean`。`config` 可选，包含 `api_key`、`base_url` 和 `model`。请求应使用 `Content-Type: application/json`。

| 状态码 | 排查方向 |
| --- | --- |
| 400 / 415 / 422 | 核对自定义地址、JSON 请求头、歌词长度和字段类型 |
| 401 / 403 | 核对密钥、模型权限和网页来源 |
| 429 | 检查额度或等待限流解除 |
| 502 | 检查模型地址、兼容性、输出格式和歌词完整性 |
| 504 | 上游超时，稍后重试或缩短歌词 |

## 运行自动化测试

在项目根目录执行。测试使用模拟上游，无需真实密钥或已启动的服务器。

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
```

macOS / Linux 激活虚拟环境后，把上述命令中的 `.\.venv\Scripts\python.exe` 改成 `python`。测试内容及单独运行某项的方法见[开发与测试指南](DEVELOPMENT.md)。

## Docker

在 Windows 上使用 [Docker Desktop 和 WSL 2](https://docs.docker.com/desktop/setup/install/windows-install/)，选择 Linux 容器。Linux 用户可以使用 Docker Engine 和 Compose 插件。先运行 `docker version`，确认输出包含 Server，再用 `docker compose version` 确认 Compose 可用。

如果刚在 Windows 启用了“虚拟机平台”，请先保存工作并重新启动电脑。打开 Docker Desktop 后，在 PowerShell 运行 `docker info --format '{{.OSType}}'`，显示 `linux` 就可以启动项目。Windows 上的自动化测试会模拟不同的换行符、Windows 容器和引擎未就绪的情况。

**Windows 双击启动**。打开 Docker Desktop，等待引擎就绪。完整解压项目后，双击 [start-docker.cmd](start-docker.cmd)，在浏览器中打开脚本显示的地址。关闭命令行窗口后服务会继续运行。双击 [stop-docker.cmd](stop-docker.cmd) 可停止服务。

启动脚本会优先导入同一目录中的 `lyriclens-linux-amd64.tar.gz`。只使用来源可信的镜像。找不到这个文件时，脚本会从源码构建。修改代码后，请移走旧镜像文件或直接使用下面的构建命令，否则再次双击会重新加载旧版本。

在包含 [compose.yaml](compose.yaml) 的项目根目录运行下列命令。首次构建会下载 Python 基础镜像和依赖，Demo 无需创建 `.env`。

```bash
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps
```

看到 `healthy` 后打开 [http://127.0.0.1:8080/](http://127.0.0.1:8080/)。容器内的服务监听 8000，电脑端只开放本机的 8080，方便同时运行本地 Python 版本。Compose 使用非 root 用户、只读文件系统和临时目录。容器的健康检查会定期访问 `/api/health`。

- 要换端口，在项目根目录的 `.env` 中设置 `LYRICLENS_PORT=8081`，再执行 `docker compose up -d --wait`。
- 实时模式使用上文的三个 `OPENAI_*` 变量。Compose 在启动时传入配置，修改后重新执行 `docker compose up -d --wait`。请勿把真实密钥写入镜像、Compose 文件或提交到 Git。分享配置检查结果时只使用 `docker compose config --quiet`，避免输出密钥。
- 运行 `docker compose logs --tail 80` 查看最近日志。运行 `docker compose down` 停止并移除本项目容器和网络，保留镜像。
- 使用默认端口时，运行 `python tests/smoke_docker.py` 可从主机检查首页、资源、Demo 重复行及无效输入。此脚本只依赖 Python 标准库，强制使用 Demo。如果换了端口，运行脚本前请在终端中设置同名环境变量。

也可以直接使用 Docker 命令运行同一镜像。

```bash
docker build -t lyriclens:local .
docker run --rm -p 127.0.0.1:8080:8000 lyriclens:local
```

[GitHub Actions](.github/workflows/checks.yml) 在 Windows 和 Linux 上运行 Python 测试，还会构建镜像并启动 Compose 检查接口。由分支推送触发的 Docker 任务成功后，可在该次运行的 Artifacts 中下载 `lyriclens-linux-amd64`，保留 7 天。解压下载的 ZIP 后，使用 `docker load -i lyriclens-linux-amd64.tar.gz` 导入镜像，再在项目目录运行 `docker compose up -d --no-build --wait`。工作流不会对外部署应用。

## License

[MIT](LICENSE) · [Third-party licenses](static/assets/LICENSES.txt)
