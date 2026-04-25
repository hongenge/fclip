# AGENTS.md

单文件 Python TUI 应用（`main.py`），基于 [Textual](https://textual.textualize.io/) + `rapidfuzz` + `pyperclip` 构建。

## 运行

```bash
# 使用默认数据文件
python main.py

# 使用自定义数据文件
python main.py --data=/path/to/data.jsonl
```

备注：如果需要运行，请切换到`conda activate env310`或者用`D:\miniconda3\envs\env310\python`



## 依赖

```bash
pip install textual rapidfuzz pyperclip
```

## 数据格式（`data.jsonl`）

每行一个 JSON 对象：

```json
{"title": "...", "keyword": "...", "example": "...", "content": "...", "is_secret": false}
```

- `keyword` — 主要搜索字段（与 `title` 一起用于模糊匹配）
- `is_secret: true` — 在预览面板中将 `content` 显示为 `******`
- `example` — 可选；为空时在列表中隐藏

## 关键行为 / 注意事项

- **无测试、无构建步骤、无包清单** — 这是一个纯脚本仓库。不要去找 `setup.py`、`pyproject.toml`、`pytest` 等。
- **无 CI / lint / formatter 配置** — 代码风格非正式；保持改动最小化，并与现有模式一致。
- **`fclip.bat` 中的 Windows 硬编码路径** — 批处理文件指向特定的 conda 环境（`D:\miniconda3\envs\env310\python.exe`）。如果更改脚本位置或 Python 环境，请相应更新 bat 文件。
- **剪贴板依赖** — `pyperclip` 需要可用的剪贴板后端。在无头 Linux 上可能会静默失败或抛出异常；不要假设剪贴板在所有环境下都可用。
- **数据文件由用户管理** — `data.jsonl` 是真正的数据库。直接编辑它是预期行为；除了 `json.loads` 之外没有迁移或模式验证。
- **UI 由键盘驱动** — 快捷键在 `on_key` 中硬编码：
  - `Enter` / `F1–F9` — 复制选中项
  - `Ctrl+K` — 清空搜索
  - `Tab` / `Shift+Tab` — 焦点切换
  - `R` — 重新加载数据（当前代码未实现；README 中有提及）
- **搜索阈值** — 当查询非空时，`rapidfuzz.WRatio` ≤ 30 的结果会被过滤掉。

## 仓库结构

```
main.py          # 入口点
fclip.bat        # Windows 启动器（硬编码 conda 路径）
data.jsonl       # 用户数据
README.md        # 使用文档（中文）
```
