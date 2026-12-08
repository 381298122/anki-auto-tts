# Auto TTS for Anki

切到新卡片自动朗读题目，显示答案后再自动朗读答案；可一键开关自动朗读，也可单独朗读当前页。目前仅限在Windows10系统上使用，未进行其他设备的测试。

Auto-read the question when a new card appears, and the answer when it is revealed. Toggle auto-read on/off, or read the current side manually.

## 展示 / Screenshot

![Auto TTS 复习界面展示](showcase.png)

## 功能 / Features

- 新题出现 → 自动朗读题干（可关）
- 显示答案 → 自动朗读答案（可关）
- 复习界面顶部「自动朗读」复选框：随时开关
- 「朗读本页」按钮：手动朗读当前面
- 无需联网、无需额外安装；使用 Windows 自带 SAPI 语音（与 Anki 内置 `{{tts zh_CN:...}}` 相同引擎）
- 中文/英文/任何系统 SAPI 支持的语音均可朗读

## 平台 / Platform

**仅支持 Windows**（macOS / Linux 安装后不会报错，但朗读功能不生效）。AnkiDroid 不支持桌面插件，本插件不会同步到手机；手机端请使用卡片模板的 `{{tts zh_CN:Front}}` 标签。

Windows only. AnkiDroid does not support desktop add-ons; for Android use the `{{tts zh_CN:...}}` field in your card template.

## 安装 / Install

从 AnkiWeb 插件页安装，或下载 `.ankiaddon` 文件后双击导入 Anki。

## 使用 / Usage

开始复习后，卡片上方会出现控制条：勾选/取消「自动朗读」开关自动朗读；点「朗读本页」只朗读当前面。

## 配置 / Configuration

工具 → 插件 → Auto TTS → 配置。详见 `config.md`。

## 兼容性 / Compatibility

针对 Anki 26.9.4 编写（使用 `reviewer_did_show_question` / `reviewer_did_show_answer` / `webview_will_set_content` / `webview_did_receive_js_message` hooks）。旧版 Anki 若缺少这些 hook 可能无法工作。

## 已知限制 / Limitations

- 只识别「正面/Front/Question/问题/题目」和「背面/Back/Answer/答案/解答」这类常见字段名；其他字段取第一个/其余字段作为题干/答案。
- 朗读时若系统没有中文语音，将使用系统默认语音（可能念不出中文）。可在 Windows 设置中安装中文语音包，或在配置里指定 `voice`。
- 只有windows上面可以用，移动端不可用。
