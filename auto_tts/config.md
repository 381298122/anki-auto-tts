# Auto TTS 配置说明 / Configuration

- **enabled**: 是否默认开启自动朗读。也可在复习界面用「自动朗读」复选框随时切换。
- **rate**: 语速，范围 -10（最慢）到 10（最快），0 为正常。
- **voice**: 语音名或关键字（如 `Huihui`、`Yaoyao`、`Microsoft Huihui Desktop`）。留空会自动挑选系统中的中文语音；找不到中文语音时用系统默认语音。
- **read_question**: 切到新题时自动朗读题干。
- **read_answer**: 显示答案后自动朗读答案。
- **button_label**: 「朗读本页」按钮上显示的文字。

修改配置：Anki → 工具 → 插件 → 选中 Auto TTS → 配置。

---

- **enabled**: Auto-read on by default. Can also be toggled with the "自动朗读" checkbox in the reviewer.
- **rate**: Speech rate, -10 (slowest) to 10 (fastest), 0 = normal.
- **voice**: Voice name or keyword (e.g. `Huihui`, `Yaoyao`, `Microsoft Huihui Desktop`). Leave blank to auto-select a Chinese voice, or fall back to the system default.
- **read_question**: Auto-read the question when a new card is shown.
- **read_answer**: Auto-read the answer when the answer is revealed.
- **button_label**: Label of the "read this page" button.
