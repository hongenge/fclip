from textual.app import App, ComposeResult
from textual.widgets import Input, ListView, ListItem, Static
from textual.containers import Horizontal
from textual import events
import pyperclip
import json
from pathlib import Path
from rapidfuzz import fuzz
import argparse
from rich.text import Text


# ======================
# 数据加载
# ======================
def load_data(path="data.jsonl"):
    data = []
    file_path = Path(path)

    if not file_path.exists():
        return data

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                data.append(json.loads(line))

    return data


# ======================
# 高亮（安全版）
# ======================
def highlight(text: str, query: str) -> Text:
    t = Text(text or "")

    if query:
        idx = text.lower().find(query.lower())
        if idx != -1:
            t.stylize("reverse", idx, idx + len(query))

    return t


# ======================
# List Item（修改后）
# ======================
class ResultItem(ListItem):
    def __init__(self, data, index=None, query=""):
        super().__init__()
        self.data = data
        self.index = index
        self.query = query

    def compose(self) -> ComposeResult:
        prefix = f"{self.index + 1}. " if self.index is not None else ""

        # 分别获取高亮后的 Rich Text 对象
        title_text = highlight(self.data.get("title", ""), self.query)
        keyword_text = highlight(self.data.get("keyword", ""), self.query)

        # 为 keyword 整体添加一个醒目的颜色（例如绿色或黄色）
        # 如果 query 匹配到了 keyword，highlight 函数里的 "reverse" 样式会叠加在这个颜色上
        keyword_text.stylize("dim") 

        line = Text()
        line.append(prefix, style="dim")
        line.append(title_text)
        line.append(" ")
        line.append("[", style="dim")  # 加个括号包裹 keyword 视觉效果更好
        line.append(keyword_text)
        line.append("]", style="dim")
        
        yield Static(line)

        example = self.data.get("example", "")
        if example:
            yield Static(Text(f"   {example}", style="cyan italic")) # 增加缩进和斜体区分


# ======================
# 主 App
# ======================
class FClip(App):
    CSS = """
    Screen {
        layout: vertical;
        padding: 1;
    }
    Input {
        width: 100%;
        height: 3;
        border: round #888;
    }
    #main {
        height: 1fr;
    }
    ListView {
        width: 50%;
        border: round #444;
    }
    #preview {
        width: 50%;
        border: round #666;
        padding: 1;
        overflow: auto;
    }
    ListItem {
        padding: 0 1;
    }
    """

    def __init__(self, data, **kwargs):
        super().__init__(**kwargs)
        self.data = data

    def compose(self) -> ComposeResult:
        self.input = Input(placeholder="输入 keyword 搜索（支持模糊搜索）...")
        self.list_view = ListView()
        self.preview = Static(Text("👉 选择左侧条目查看详情"), id="preview")

        yield self.input
        yield Horizontal(self.list_view, self.preview, id="main")

    def on_mount(self):
        self.update_list("")
        self.input.focus()

    # ======================
    # 搜索
    # ======================
    def update_list(self, query):
        self.list_view.clear()

        scored = []

        for item in self.data:
            score = fuzz.WRatio(
                query,
                item.get("keyword", "") + " " + item.get("title", "")
            )

            if not query or score > 30:
                scored.append((item, score))

        scored.sort(key=lambda x: x[1], reverse=True)
        scored = scored[:50]

        matched = [item for item, _ in scored]

        for i, (item, _) in enumerate(scored):
            self.list_view.append(ResultItem(item, i, query))

        self.list_view.refresh()

        if matched:
            self.list_view.index = 0
            self.update_preview(matched[0])
        else:
            self.preview.update(Text("❌ 无匹配结果"))

    def update_preview(self, data):
        text = Text()

        text.append(data.get("title", ""), style="bold")
        text.append("\n\n")

        if data.get("example"):
            text.append(data["example"], style="cyan")
            text.append("\n\n")

        if data.get("is_secret"):
            text.append("******")
        else:
            text.append(data.get("content", ""))

        self.preview.update(text)

    # ======================
    # 事件
    # ======================
    def on_input_changed(self, event: Input.Changed):
        self.update_list(event.value)

    def on_list_view_highlighted(self, event: ListView.Highlighted):
        if event.item:
            self.update_preview(event.item.data)

    def on_input_submitted(self, event: Input.Submitted):
        if self.list_view.children:
            self.copy_only(self.list_view.children[0].data)

    def copy_only(self, data):
        pyperclip.copy(data.get("content", ""))
        self.notify(f"已复制: {data.get('title', '')}")

    def on_key(self, event: events.Key):

        if event.key == "tab":
            if self.focused is self.input:
                if self.list_view.children:
                    self.list_view.focus()
                    self.call_after_refresh(self.select_first_item)
                event.prevent_default()

        elif event.key == "enter":
            if self.focused is self.list_view and self.list_view.children:
                current = self.list_view.children[self.list_view.index]
                self.copy_only(current.data)
                event.prevent_default()


        elif event.key == "ctrl+k":
            self.input.value = ""
            self.update_list("")
            self.input.focus()
            event.prevent_default()

        elif event.key == "r":
            self.data = load_data()
            self.update_list(self.input.value)
            self.notify("🔄 已重新加载 data.jsonl")

        elif event.key.startswith("f"):
            if event.key[1:].isdigit():
                index = int(event.key[1:]) - 1

                if 0 <= index < len(self.list_view.children):
                    item = self.list_view.children[index]
                    self.copy_only(item.data)
                    event.prevent_default()


        elif self.focused is self.input:
            if event.key == "down":
                if self.list_view.children:
                    self.list_view.focus()
                    self.list_view.index = 0
                event.prevent_default()

        elif self.focused is self.list_view:

            if event.key == "down":
                if self.list_view.index < len(self.list_view.children) - 1:
                    self.list_view.index += 1
                event.prevent_default()

            elif event.key == "up":
                if self.list_view.index == 0:
                    self.input.focus()
                else:
                    self.list_view.index -= 1
                event.prevent_default()


    def select_first_item(self):
            if self.list_view.children:
                self.list_view.index = None
                self.list_view.index = 0
                self.update_preview(self.list_view.children[0].data)

# ======================
# main
# ======================
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="data.jsonl")
    args = parser.parse_args()
    data = load_data(args.data)
    FClip(data).run()