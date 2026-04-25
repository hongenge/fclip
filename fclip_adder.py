from textual.app import App, ComposeResult
from textual.widgets import Input, Checkbox, Button, Label, TextArea
from textual.containers import Vertical, Horizontal
import pyperclip
import json

class FClipAdder(App):
    CSS = """
    Screen {
        padding: 1;
        background: #1a1b26;
    }
    .field-group {
        margin-bottom: 1;
        height: auto;
    }
    Label {
        width: 12;
        padding: 1 0;
        text-style: bold;
        color: #7aa2f7;
    }
    Input, TextArea {
        width: 1fr;
        border: tall #3b4261;
    }
    TextArea {
        height: 12; /* 稍微增加高度，方便输入多行脚本 */
    }
    .actions {
        margin-top: 1;
        height: 3;
        align: center middle;
    }
    Button {
        margin: 0 1;
    }
    """

    def compose(self) -> ComposeResult:
        with Vertical():
            # 标题头
            yield Label("FClip 数据快速录入", id="header")
            
            with Horizontal(classes="field-group"):
                yield Label("Title:")
                yield Input(placeholder="输入标题...", id="title")
            
            with Horizontal(classes="field-group"):
                yield Label("Keyword:")
                yield Input(placeholder="输入检索关键词...", id="keyword")
                
            with Horizontal(classes="field-group"):
                yield Label("Example:")
                yield Input(placeholder="输入用法示例 (可选)...", id="example")

            with Horizontal(classes="field-group"):
                yield Label("Content:")
                yield TextArea(id="content")

            with Horizontal(classes="field-group"):
                yield Label("Is Secret:")
                yield Checkbox("隐藏内容", id="is_secret")

            with Horizontal(classes="actions"):
                yield Button("生成并复制 JSON", variant="primary", id="copy_btn")
                yield Button("清空字段", variant="error", id="clear_btn")

    def get_json_data(self) -> str:
        """获取所有字段并转为单行 JSON"""
        data = {
            "title": self.query_one("#title", Input).value,
            "keyword": self.query_one("#keyword", Input).value,
            "example": self.query_one("#example", Input).value,
            "content": self.query_one("#content", TextArea).text,
            "is_secret": self.query_one("#is_secret", Checkbox).value,
        }
        return json.dumps(data, ensure_ascii=False)

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "copy_btn":
            json_str = self.get_json_data()
            pyperclip.copy(json_str)
            self.notify("✅ 已复制到剪贴板，可直接粘贴到 data.jsonl", timeout=3)

        elif event.button.id == "clear_btn":
            # 清空所有输入项
            self.query_one("#title", Input).value = ""
            self.query_one("#keyword", Input).value = ""
            self.query_one("#example", Input).value = ""
            self.query_one("#content", TextArea).text = ""
            self.query_one("#is_secret", Checkbox).value = False
            self.notify("🧹 已清空所有字段")
            self.query_one("#title", Input).focus()

if __name__ == "__main__":
    FClipAdder().run()