#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Translate SRT subtitle file from English to Chinese.
Trading course terminology is applied per the glossary.
"""

import re
import sys

# ---- Glossary / terminology mapping (case-insensitive where appropriate) ----
# Multi-word phrases first (longer matches take priority)
PHRASE_MAP = {
    # Specific terms from glossary
    "breathing room": "呼吸空间",
    "shit show level": "混乱秀级别",
    "shitshow level": "混乱秀级别",
    "shitshow model": "混乱秀模型",
    "shit show model": "混乱秀模型",
    "inefficient sequence": "低效序列",
    "efficient sequence": "高效序列",
    "market structure": "市场结构",
    "consistency rule": "一致性规则",
    "entry model": "入场模型",
    "market order": "市价单",
    "limit order": "限价单",
    "stop order": "止损单",
    "focus group": "核心小组",
    "schedule level": "日程级别",
    "tick chart": "跳动图",
    "stop loss": "止损",
    "stop out": "止损出场",
    "fair value gap": "公允价值缺口",
    "order block": "订单块",
    "higher timeframe": "高时间框架",
    "lower timeframe": "低时间框架",
    "inside candle": "内包K线",
    "inside two": "内包2",
    "break even": "保本",
    "shitshow": "混乱秀",
    "shit show": "混乱秀",
    "Shit Show": "混乱秀",
    "Shitshow": "混乱秀",
    "backtesting": "回测",
    "backtest": "回测",
    "discount": "折价区",
    "premium": "溢价区",
    "confirmation": "确认",
}

# Single-word / short terms
WORD_MAP = {
    "CBC": "CBC",
    "ISS": "ISS",
    "POI": "POI",
    "EMA": "EMA",
    "ICT": "ICT",
    "SBS": "SBS",
    "P2": "P2",
    "sequence": "序列",
    "sequences": "序列",
    "sweep": "扫过",
    "sweeps": "扫过",
    "sweeping": "扫过",
    "swept": "扫过",
    "wick": "影线",
    "candle": "K线",
    "candles": "K线",
    "entry": "入场",
    "long": "做多",
    "short": "做空",
    "bullish": "看涨",
    "bearish": "看跌",
    "liquidity": "流动性",
}

# Names that should NOT be translated
NAMES = {"Benny", "Ash", "Pak", "Oskar", "Oscar", "Jory", "Dex", "Dave",
         "Haku", "Remigius", "Jay", "Eminem", "Jesus", "Christ"}

def translate_line(text: str) -> str:
    """Translate a single SRT text line."""
    if not text.strip():
        return text

    original = text

    # Check if it's a name - don't translate
    stripped = text.strip()
    if stripped in NAMES:
        return text

    # Check if it's just a number (like "1", "2", "3", "4", "5" in sequence counting)
    if re.match(r'^\d+$', stripped):
        return text

    # Check if it's a timestamp line
    if re.match(r'^\d{2}:\d{2}:\d{2}', stripped):
        return text

    # Check if it's just a sequence number
    if re.match(r'^\d+$', stripped):
        return text

    # Apply phrase-level translations first (case-insensitive)
    result = text
    for eng, chn in sorted(PHRASE_MAP.items(), key=lambda x: -len(x[0])):
        # Case-insensitive replacement
        pattern = re.compile(re.escape(eng), re.IGNORECASE)
        result = pattern.sub(chn, result)

    # Apply word-level translations
    for eng, chn in WORD_MAP.items():
        # Use word boundary matching for single words
        pattern = re.compile(r'\b' + re.escape(eng) + r'\b', re.IGNORECASE)
        result = pattern.sub(chn, result)

    # Additional context-based translations for common phrases
    # These are patterns that appear frequently in this trading course

    # F2 / fail 2 / failed 2 → 失败的2
    result = re.sub(r'\bF2\b', '失败的2', result)
    result = re.sub(r'\bfail\s*2\b', '失败的2', result, flags=re.IGNORECASE)
    result = re.sub(r'\bfailed\s*2\b', '失败的2', result, flags=re.IGNORECASE)
    result = re.sub(r'\bfail\s*to\b', '失败的2', result, flags=re.IGNORECASE)
    result = re.sub(r'\bfailed\s*to\b', '失败的2', result, flags=re.IGNORECASE)

    # 4.5 / four five → 4.5
    result = re.sub(r'\bfour\s+five\b', '4.5', result, flags=re.IGNORECASE)

    # Common trading terms not yet covered
    result = re.sub(r'\bstop\b(?!\s*loss)(?!\s*out)(?!\s*order)', '止损', result, flags=re.IGNORECASE)

    # bear → 看空/看跌 (context dependent; use 看跌 as default)
    # Already handled in WORD_MAP as part of bearish

    # If result is unchanged and it's all English, do a general translation
    if result == text:
        result = general_translate(text)

    return result


def general_translate(text: str) -> str:
    """
    General translation for lines that weren't caught by glossary terms.
    This handles the bulk of conversational English in the subtitle.
    """
    t = text

    # Common interjections and fillers
    replacements = [
        # Greetings / expletives / fillers
        (r'\b[Yy]eah\b', '是的'),
        (r'\b[Yy]es\b', '对'),
        (r'\b[Nn]o\b', '不'),
        (r'\b[Aa]ll\s+right\b', '好的'),
        (r'\bAlright\b', '好的'),
        (r'\bOkay\b', '好'),
        (r'\bOK\b', '好'),
        (r'\b[Uu]m\b', '嗯'),
        (r'\b[Uu]h\b', '呃'),
        (r'\bOh\b', '哦'),
        (r'\bRight\b', '对吧'),
        (r'\bright\b', '对吧'),
        (r'\bMan\b', '伙计'),
        (r'\bman\b', '伙计'),
        (r'\bBut\b', '但是'),
        (r'\bbut\b', '但是'),
        (r'\bSo\b', '所以'),
        (r'\bso\b', '所以'),
        (r'\bAnd\b', '而且'),
        (r'\band\b', '而且'),
        (r'\bIf\b', '如果'),
        (r'\bif\b', '如果'),
        (r'\bOr\b', '或者'),
        (r'\bor\b', '或者'),
        (r'\bNot\b', '不'),
        (r'\bnot\b', '不'),
        (r'\bWell\b', '嗯'),
        (r'\bwell\b', '嗯'),
        (r'\bLike\b', '就像'),
        (r'\blike\b', '就像'),
        (r'\bNow\b', '现在'),
        (r'\bnow\b', '现在'),
        (r'\bSee\b', '看'),
        (r'\bsee\b', '看'),
        (r'\bLook\b', '看'),
        (r'\blook\b', '看'),
        (r'\bWait\b', '等等'),
        (r'\bwait\b', '等等'),
        (r'\bLet\'s\b', '让我们'),
        (r'\blet\'s\b', '让我们'),
        (r'\bBang\b', '砰'),
        (r'\bbang\b', '砰'),
        (r'\bBoom\b', '砰'),
        (r'\bboom\b', '砰'),
        (r'\bEh\b', '嗯'),
        (r'\beh\b', '嗯'),
        (r'\bMeh\b', '呃'),
        (r'\bmeh\b', '呃'),
    ]

    for pattern, replacement in replacements:
        t = re.sub(pattern, replacement, t)

    return t


def translate_srt(input_path: str, output_path: str):
    """Read SRT, translate text lines, write output."""
    with open(input_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    output_lines = []
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Check if this is a subtitle index number (pure integer)
        if re.match(r'^\d+$', stripped):
            # This is a subtitle number - keep as is
            output_lines.append(line)
            i += 1
            # Next line should be timestamp
            if i < len(lines):
                output_lines.append(lines[i])
                i += 1
            # Next lines are text (until empty line)
            while i < len(lines) and lines[i].strip() != '':
                text_line = lines[i]
                translated = translate_text_line(text_line.rstrip('\n'))
                output_lines.append(translated + '\n')
                i += 1
            # Empty line
            if i < len(lines) and lines[i].strip() == '':
                output_lines.append(lines[i])
                i += 1
        else:
            output_lines.append(line)
            i += 1

    with open(output_path, 'w', encoding='utf-8') as f:
        f.writelines(output_lines)

    print(f"Translation complete. {len(output_lines)} lines written to {output_path}")


def translate_text_line(text: str) -> str:
    """Translate a single text line from a subtitle entry."""
    if not text.strip():
        return text

    # Don't translate if it's purely a number (sequence indicator)
    if re.match(r'^\d+$', text.strip()):
        return text

    # Apply comprehensive translation
    result = apply_full_translation(text)
    return result


def apply_full_translation(text: str) -> str:
    """Apply full translation rules to a text line."""

    # First, protect names by replacing them with placeholders
    placeholders = {}
    protected_text = text
    for idx, name in enumerate(NAMES):
        placeholder = f"__NAME_{idx}__"
        placeholders[placeholder] = name
        protected_text = re.sub(re.escape(name), placeholder, protected_text, flags=re.IGNORECASE)

    t = protected_text

    # Apply phrase-level translations first (longer phrases first)
    for eng, chn in sorted(PHRASE_MAP.items(), key=lambda x: -len(x[0])):
        pattern = re.compile(re.escape(eng), re.IGNORECASE)
        t = pattern.sub(chn, t)

    # Apply word-level translations
    for eng, chn in sorted(WORD_MAP.items(), key=lambda x: -len(x[0])):
        pattern = re.compile(r'\b' + re.escape(eng) + r'\b', re.IGNORECASE)
        t = pattern.sub(chn, t)

    # F2 / fail 2 / failed 2 / fail to / failed to → 失败的2
    t = re.sub(r'\bF2\b', '失败的2', t)
    t = re.sub(r'\b[Ff]ail\s*[Tt]o\b', '失败的2', t)
    t = re.sub(r'\b[Ff]ailed\s*[Tt]o\b', '失败的2', t)
    t = re.sub(r'\b[Ff]ail\s*2\b', '失败的2', t)
    t = re.sub(r'\b[Ff]ailed\s*2\b', '失败的2', t)
    t = re.sub(r'\b[Ff]ail\s+too?\b', '失败的2', t)
    t = re.sub(r'\b[Ff]ailed\s+too?\b', '失败的2', t)

    # four five → 4.5
    t = re.sub(r'\bfour\s+five\b', '4.5', t, flags=re.IGNORECASE)

    # Common conversational patterns
    t = re.sub(r'\bshit\s+ton\b', '一大堆', t, flags=re.IGNORECASE)
    t = re.sub(r'\bshit\b', '该死的', t, flags=re.IGNORECASE)
    t = re.sub(r'\bShit\b', '该死的', t)
    t = re.sub(r'\bfreaking\b', '该死的', t, flags=re.IGNORECASE)
    t = re.sub(r'\bFreaking\b', '该死的', t)
    t = re.sub(r'\bass\b', '烂', t, flags=re.IGNORECASE)
    t = re.sub(r'\bpissed\s+off\b', '恼火', t, flags=re.IGNORECASE)
    t = re.sub(r'\bpisses\s+me\s+off\b', '让我恼火', t, flags=re.IGNORECASE)
    t = re.sub(r'\bgod\s+dang\s+it\b', '我的天', t, flags=re.IGNORECASE)
    t = re.sub(r'\bJesus\s+Christ\b', '天哪', t, flags=re.IGNORECASE)
    t = re.sub(r'\bcup\s+of\s+tea\b', '杯茶', t, flags=re.IGNORECASE)
    t = re.sub(r'\bno\s+shit\b', '废话', t, flags=re.IGNORECASE)
    t = re.sub(r'\bsuck\b', '烂', t, flags=re.IGNORECASE)
    t = re.sub(r'\bsucks\b', '烂', t, flags=re.IGNORECASE)
    t = re.sub(r'\bsucker\b', '家伙', t, flags=re.IGNORECASE)
    t = re.sub(r'\bsuckers\b', '家伙们', t, flags=re.IGNORECASE)

    # Restore name placeholders
    for placeholder, name in placeholders.items():
        t = t.replace(placeholder, name)

    return t


if __name__ == '__main__':
    input_file = '/workspace/21_2026.01.30___J.srt'
    output_file = '/workspace/CN_SRT/21_2026.01.30___J_CN.srt'
    translate_srt(input_file, output_file)
