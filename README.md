# fclip

一个基于 Python TUI 的 **模糊搜索 + 剪贴板 + 快捷执行工具**，类似 Raycast / fzf 的轻量替代方案。

---

## 🚀 特性

### 🔍 模糊搜索
- 基于 `rapidfuzz` 实现模糊匹配
- 支持 `keyword + title` 双字段搜索
- 自动按相关度排序

### ⚡ 快速操作
- `Enter`：复制当前选中项
- `F1 ~ F9`：快速复制第 1~9 条结果
- `Ctrl + K`：清空输入框
- `R`：重新加载 data.jsonl

### 🧭 键盘导航
- `↓`：进入列表 / 向下移动
- `↑`：向上移动 / 返回输入框
- `Tab`：切换焦点

### 🎯 UI 优化
- 命中字符高亮
- example 条件显示（空则隐藏）
- 编号与 F1~F9 对齐

---

## 📦 安装

```bash
pip install textual rapidfuzz pyperclip
````

---

## 📁 数据格式

使用 `data.jsonl` 存储数据：

```json
{"title": "用户接口", "keyword": "user", "example": "GET /api/user", "content": "curl ...", "is_secret": false}
{"title": "登录接口", "keyword": "login", "example": "POST /api/login", "content": "curl ...", "is_secret": false}
```

### 字段说明

| 字段       | 说明                                 |
| ---------- | ------------------------------------ |
| title      | 标题                                 |
| keyword    | 搜索关键字                           |
| example    | 示例（可空）                         |
| content    | 实际复制内容                         |
| is_secret  | true 时隐藏 content（显示 ******）   |

---

## ▶️ 运行

```bash
# 使用默认数据文件
python main.py

# 使用自定义数据文件
python main.py --data=/path/to/data.jsonl
```

---

## 🧠 使用方式

### 1️⃣ 搜索

直接输入关键词：

```
log
```

自动模糊匹配：

* login
* logout
* log_error

---

### 2️⃣ 复制

* `Enter`：复制当前选中项
* `F1`：复制第1条
* `F2`：复制第2条
* ...

---

### 3️⃣ 导航

```
↓ 进入列表
↑ 回到输入框 / 上移
```

---

## 🎯 设计理念

这个工具的目标是：

> **让 CLI 剪贴板像 Raycast 一样可搜索、可执行、可扩展**

参考交互模型：

* fzf（模糊搜索）
* Raycast（快捷执行）

---

## 🧩 架构说明

```
Input
  ↓
fuzzy score (rapidfuzz)
  ↓
sorted results
  ↓
ListView (navigation)
  ↓
preview panel
  ↓
copy / action system
```

---

## ⚡ 快捷键总结

| 快捷键      | 功能     |
| -------- | ------ |
| Enter    | 复制当前选中项  |
| F1-F9    | 快速复制对应编号项   |
| Ctrl + K | 清空输入并回到输入框   |
| ↑ / ↓    | 在列表与输入框之间导航     |
| Tab      | 切换焦点到列表   |
| R        | 重新加载数据文件 |



---

## 🧑‍💻 作者定位

这是一个实验性 CLI 工具，用于探索：

* fuzzy search UX
* terminal launcher design
* keyboard-first workflow



