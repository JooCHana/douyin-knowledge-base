# 全自动抖音收藏夹知识库系统

本项目读取**当前账号本人有权访问的收藏内容**，自动抓取元数据、下载原声、在本机用 Whisper 转写，再通过本机 Ollama 整理为 Markdown，最终导出 TXT、Excel 和 ZIP。视频和逐字稿不会上传到云端。

> 抖音网页接口可能调整，且可能触发登录验证。请合理控制频率，仅处理自己的收藏并遵守平台规则。所谓“100% 准确转写”在技术上无法保证；本项目默认使用高准确率的 `large-v3`，并完整保留原始转写，便于校对。

## 一、目录结构

```text
douyin-knowledge-base/
├─ douyin_kb/              # Python 源码
├─ config.example.yaml     # 配置模板
├─ cookies.txt             # 用户自行放置，不提交版本库
├─ install.bat/start.bat   # Windows 安装/运行
├─ install.sh/start.sh     # macOS/Linux 安装/运行
├─ requirements.txt
└─ output/
   ├─ state.db             # 增量处理状态
   ├─ diagnostics/         # 收藏接口原始响应，排错用
   ├─ notes/分类/          # 单条 Markdown
   ├─ 知识库总表.xlsx
   ├─ 知识库汇总.txt
   └─ 全部MD笔记.zip
```

## 二、Windows 从零部署

1. 安装 64 位 Python 3.10–3.12，安装时勾选“Add Python to PATH”。有 NVIDIA 显卡建议先安装匹配的 CUDA；没有也能用 CPU，只是较慢。
2. 可选但强烈建议安装 [Ollama](https://ollama.com/)，然后在命令行执行 `ollama pull qwen3:8b`。内存较小可改用更小的中文模型，并同步修改 `config.yaml`。
3. 双击 `install.bat`。它会创建隔离环境并安装依赖；Windows 默认直接调用系统 Microsoft Edge，无需额外下载 Chromium。
4. 首次运行前，把 `config.example.yaml` 复制为 `config.yaml`（`start.bat` 也会自动复制）。
5. 双击 `获取Cookie.bat`，在打开的抖音官方页面扫码登录。程序检测到成功后会自动保存 `cookies.txt`。也可以按下一节手动导出。
6. 双击 `start.bat`。浏览器会打开收藏页；如果出现滑块或验证码，请在该窗口完成一次，程序会继续滚动抓取。

当前默认收藏页为 `https://www.douyin.com/user/self?from_tab_name=main&showTab=favorite_collection`。

首次使用 `large-v3` 时会下载约 3GB 模型。模型之后缓存在本地。CPU 内存不足时，把配置改成 `whisper_model: medium`；显存充足则保留 `large-v3`。

## 三、macOS 部署

```bash
chmod +x install.sh start.sh
./install.sh
ollama pull qwen3:8b
./start.sh
```

Apple Silicon 默认会使用 CPU/系统可用后端；如遇兼容问题，将 `whisper_compute_type` 改为 `int8`。

## 四、Cookie 获取与安全

### 自动获取（推荐）

先完成 `install.bat`，再双击 `获取Cookie.bat`。程序只负责打开抖音官方登录页并读取该浏览器会话；扫码和验证码必须由账号本人完成。检测到有效会话后，浏览器会自动关闭，Cookie 以 JSON 格式保存在本机项目目录。

命令行方式：

```powershell
.\.venv\Scripts\python.exe -m douyin_kb login
```

### 手动导出

推荐用浏览器扩展导出当前 `douyin.com` 域的 **Netscape cookies.txt**，保存到项目根目录。也支持：

- 浏览器开发者工具 Network 中请求头的整段 `Cookie: name=value; name2=value2`（文件中不要写 `Cookie:` 前缀）；
- Cookie 扩展导出的 JSON 数组。

Cookie 相当于登录凭证，不要发给他人、不要上传网盘或 Git。退出抖音账号或修改密码后旧 Cookie 可能失效，需要重新导出。程序默认打开可见浏览器，便于完成平台的人机验证。

## 五、配置说明

- `browser_headless: false`：首次建议保持 false；稳定后可以尝试 true。
- `max_idle_scrolls`：连续多少次没有新收藏后停止，网络慢可增至 20。
- `whisper_model`：准确率优先用 `large-v3`，资源有限用 `medium`。Windows 默认使用稳定的 CPU `int8`；只有正确安装 CUDA 12 和 cuDNN 9 后才建议手动改为 `cuda`/`float16`。
- `keep_audio`：默认识别后删除音频以节省空间。
- `ollama.enabled`：没有 Ollama 可设为 false，仍会转写和生成基础笔记，但深度提炼留空。
- `ollama.model`：必须与本机 `ollama list` 中的名称一致。
- `categories`：可直接改成自己的分类体系。

## 六、增量更新与失败重试

每次运行都会重新扫描收藏，但 `output/state.db` 中已成功的 ID 会跳过，只处理新增内容。失败项状态为 `error`，下次会自动重试。不要随意删除 `state.db`；删除后会全量重跑。

## 七、笔记标准模板

```markdown
---
title: "视频标题"
author: "作者"
source: "https://www.douyin.com/video/ID"
publish_time: "2026-01-01 12:00:00"
category: "技术"
tags: ["AI", "效率"]
aweme_id: "ID"
---

# 视频标题
## 视频基础信息
## 完整原始口播全文
## 分段整理正文
## 核心知识点
## 金句 / 高能摘录
## 适用场景 / 价值总结
```

文件名统一为 `【分类】视频标题.md`，Windows 非法字符会自动替换。

## 八、常见报错

- **未捕获到收藏数据**：Cookie 已过期、账号未登录、页面触发验证，或抖音调整接口。保持可见浏览器，完成验证后重试；同时查看 `output/diagnostics` 是否生成响应。
- **Executable doesn't exist / Chromium 缺失**：在虚拟环境运行 `python -m playwright install chromium`。
- **音频下载 403**：重新导出 Cookie；确认收藏视频在浏览器能播放。私密、删除、失效内容会记录错误后跳过。
- **Cookie file must be Netscape formatted**：直连音频失败后 yt-dlp 回退只接受 Netscape 格式；重新以 cookies.txt 格式导出。
- **CUDA/cuDNN 错误**：把 `whisper_device` 改成 `cpu`、`whisper_compute_type` 改成 `int8`；或者安装匹配版本的 NVIDIA 运行库。
- **Could not locate cudnn_ops64_9.dll**：电脑只有 NVIDIA 驱动但缺少 cuDNN 9。当前默认配置已固定为 CPU，不需要安装 CUDA；重新启动程序即可。
- **内存/显存不足**：模型改为 `medium` 或 `small`，并关闭其他占用显存的程序。
- **Ollama connection refused**：先启动 Ollama；或把 `ollama.enabled` 设为 false。
- **Ollama model not found**：执行 `ollama pull qwen3:8b`，并核对配置模型名。
- **Excel 文件无法保存**：关闭已经打开的 `知识库总表.xlsx` 后重试。
- **转写有错字**：`large-v3` 已是高精度默认值，但口音、背景音乐和低码率会影响识别；原始带时间戳逐字稿始终保留，可人工校对。
- **HF_TOKEN / symlink 警告**：它们不是错误。公开模型允许匿名下载，只是限速较低；Windows 未启用符号链接只会多占缓存空间。启动脚本已默认隐藏这两类非致命提示。
- **进度停在 0% 后直接退出**：本机已验证需要兼容组合 `CTranslate2 4.5.0 + ONNX Runtime 1.20.1 + NumPy 1.26.4`，依赖文件已锁定这些版本。重新运行 `install.bat` 即可修复。

## 九、命令行运行

```powershell
cd D:\Users\Admin\Documents\铁路\douyin-knowledge-base
.\.venv\Scripts\python.exe -m douyin_kb run
```

自定义配置文件：`.\.venv\Scripts\python.exe -m douyin_kb run --config my-config.yaml`。
