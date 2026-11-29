# Auto TTS for Anki — 切题自动朗读 / 显示答案自动朗读 / 自动朗读开关 / 单页朗读按钮
# 使用 Windows 自带 SAPI 语音（与 Anki 内置 {{tts zh_CN:...}} 同一引擎），无需联网、无额外依赖。
# 仅支持 Windows（macOS / Linux 上会安全禁用，不影响 Anki 正常启动）。

import sys
import traceback

from anki.utils import strip_html
from aqt import gui_hooks, mw
from aqt.reviewer import Reviewer

# ---------- 配置 ----------
DEFAULT_CONFIG = {
    "enabled": True,         # 自动朗读总开关
    "rate": 0,               # 语速，SAPI 范围 -10 ~ 10
    "voice": "",             # 语音名关键字，如 "Huihui"/"Yaoyao"/"Microsoft Huihui Desktop"；留空用系统默认中文语音
    "read_question": True,   # 切到新题自动读题干
    "read_answer": True,     # 显示答案后自动读答案
    "button_label": "朗读本页",  # 单页朗读按钮文字
}

try:
    _user_config = mw.addonManager.getConfig(__name__) or {}
except Exception:
    _user_config = {}
CFG = dict(DEFAULT_CONFIG)
CFG.update(_user_config)

# 运行期状态：自动朗读是否开启、当前停在哪一面
_state = {"enabled": bool(CFG["enabled"]), "side": "question"}

# ---------- 平台判断 ----------
IS_WINDOWS = sys.platform.startswith("win")

# ---------- 朗读引擎（复用单个 SAPI 语音对象，异步朗读，不卡界面）----------
_voice = None
_voice_unavailable = False


def _pick_voice_name(voice):
    """根据配置挑选语音；优先精确匹配，再关键字匹配，再挑 zh 中文语音，最后用系统默认。"""
    wanted = (CFG.get("voice") or "").strip().lower()
    try:
        voices = voice.GetVoices()
        all_voices = [voices.Item(i) for i in range(voices.Count)]
        if wanted:
            for v in all_voices:
                if (v.GetAttribute("Name") or "").lower() == wanted:
                    return v
            for v in all_voices:
                if wanted in (v.GetAttribute("Name") or "").lower():
                    return v
        # 用户没指定（或没找到）：挑一个中文语音
        for v in all_voices:
            lang = (v.GetAttribute("Language") or "").lower()
            if lang.startswith("zh") or "chinese" in (v.GetAttribute("Name") or "").lower():
                return v
    except Exception:
        pass
    return None  # 让 SAPI 用系统默认


def _get_voice():
    global _voice, _voice_unavailable
    if _voice is None and not _voice_unavailable:
        try:
            import win32com.client
            _voice = win32com.client.Dispatch("SAPI.SpVoice")
        except Exception:
            _voice_unavailable = True  # 没有 win32com / SAPI：静默禁用，不刷屏
    return _voice


def _speak(text):
    """异步朗读；新的朗读会打断上一段。Speak 用 1|16（异步 + 非 XML）。"""
    text = (text or "").strip()
    if not text or not IS_WINDOWS:
        return
    voice = _get_voice()
    if voice is None:
        return
    try:
        voice.Rate = int(CFG["rate"])
    except Exception:
        pass
    try:
        chosen = _pick_voice_name(voice)
        if chosen is not None:
            voice.Voice = chosen
    except Exception:
        pass
    try:
        voice.Skip("Sentence", 32768)  # 停掉上一段
    except Exception:
        pass
    try:
        voice.Speak(text, 1 | 16)      # 异步，立即返回，不阻塞 Anki
    except Exception:
        traceback.print_exc()


# ---------- 取卡片文本 ----------
def _fields(card):
    try:
        note = card.note()
        nt = note.note_type()
        names = [f["name"] for f in nt["flds"]]
        return [(names[i], strip_html(val)) for i, val in enumerate(note.fields)]
    except Exception:
        return []


def _question_text(card):
    fs = _fields(card)
    if not fs:
        try:
            return strip_html(card.question())
        except Exception:
            return ""
    for key in ("正面", "Front", "Question", "问题", "题目"):
        for name, txt in fs:
            if key.lower() in name.lower() and txt.strip():
                return txt.strip()
    return fs[0][1].strip()


def _answer_text(card):
    fs = _fields(card)
    if len(fs) < 2:
        try:
            return strip_html(card.answer())
        except Exception:
            return ""
    for key in ("背面", "Back", "Answer", "答案", "解答"):
        for name, txt in fs:
            if key.lower() in name.lower() and txt.strip():
                return txt.strip()
    return "\n".join(t for _, t in fs[1:] if t.strip())


# ---------- 自动朗读 hook ----------
def on_show_question(card):
    _state["side"] = "question"
    if _state["enabled"] and CFG["read_question"]:
        _speak(_question_text(card))


def on_show_answer(card):
    _state["side"] = "answer"
    if _state["enabled"] and CFG["read_answer"]:
        _speak(_answer_text(card))


# ---------- 复习界面注入按钮 ----------
def on_webview_will_set_content(web_content, context):
    if not isinstance(context, Reviewer):
        return
    checked = "checked" if _state["enabled"] else ""
    label = CFG["button_label"].replace("<", "&lt;").replace("'", "&#39;")
    note = "" if IS_WINDOWS else "<div style='text-align:center;color:#888;font-size:11px;'>Auto TTS: Windows only</div>"
    html = """
    <div id="auto-tts-bar" style="text-align:center;margin:6px 0;font-size:13px;">
      <label style="cursor:pointer;user-select:none;">
        <input type="checkbox" id="auto-tts-toggle" %s> 自动朗读
      </label>
      &nbsp;&nbsp;
      <button id="auto-tts-read" style="padding:2px 10px;cursor:pointer;">%s</button>
      %s
    </div>
    <script>
    (function(){
      var t=document.getElementById('auto-tts-toggle');
      var r=document.getElementById('auto-tts-read');
      if(t) t.onchange=function(){ pycmd('__auto_tts_toggle:'+(t.checked?'1':'0')); };
      if(r) r.onclick=function(){ pycmd('__auto_tts_read'); };
    })();
    </script>
    """ % (checked, label, note)
    try:
        web_content.body += html
    except Exception:
        pass


def on_js_message(handled, msg, context):
    if not isinstance(msg, str) or not msg.startswith("__auto_tts_"):
        return handled
    if not isinstance(context, Reviewer):
        return (True, None)
    if msg == "__auto_tts_read":
        card = getattr(context, "card", None)
        if card is not None:
            text = _question_text(card)
            if _state["side"] == "answer":
                text = _answer_text(card)
            _speak(text)
        return (True, None)
    if msg.startswith("__auto_tts_toggle:"):
        _state["enabled"] = (msg.split(":", 1)[1] == "1")
        return (True, None)
    return handled


# ---------- 注册（模块导入时执行一次，幂等）----------
gui_hooks.reviewer_did_show_question.append(on_show_question)
gui_hooks.reviewer_did_show_answer.append(on_show_answer)
gui_hooks.webview_will_set_content.append(on_webview_will_set_content)
gui_hooks.webview_did_receive_js_message.append(on_js_message)
