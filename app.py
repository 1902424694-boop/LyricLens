"""LyricLens — FastAPI backend for OpenAI-compatible lyrics analysis.

Serves:
- GET  /             -> static/index.html single-page studio UI
- GET  /api/health   -> server & API configuration status (never exposes secrets)
- POST /api/analyze  -> structured 4-module lyrics analysis (live LLM or demo mode)
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from openai import AsyncOpenAI
from pydantic import BaseModel, Field, ValidationError

from prompts import SYSTEM_PROMPT, build_user_prompt

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

DEFAULT_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip()
DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
DEFAULT_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()

app = FastAPI(
    title="LyricLens API",
    description="Open-source lyrics translator, emotion mapper, rhyme analyzer, and songwriting muse.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


# ---------------------------------------------------------------------------
# Request / Response Schemas
# ---------------------------------------------------------------------------

class ApiConfigOverride(BaseModel):
    api_key: str | None = Field(default=None, description="Optional key passed from UI drawer (memory only)")
    base_url: str | None = Field(default=None, description="Optional OpenAI-compatible base URL")
    model: str | None = Field(default=None, description="Optional model identifier")


class AnalyzeRequest(BaseModel):
    lyrics: str = Field(..., min_length=4, max_length=12000)
    target_language: str = Field(default="Chinese", max_length=40)
    title: str = Field(default="", max_length=120)
    demo: bool = Field(default=False, description="Force built-in demo mode")
    config: ApiConfigOverride | None = None


class AnalysisMeta(BaseModel):
    title: str
    source_language: str
    target_language: str
    mode: Literal["live", "demo"]
    model: str
    summary: str


class TranslatedLine(BaseModel):
    index: int
    section: str
    original: str
    translated: str
    nuance: str = ""


class TranslationModule(BaseModel):
    overall_note: str
    lines: list[TranslatedLine]


class ColorSwatch(BaseModel):
    hex: str
    name: str
    role: str


class EmotionPoint(BaseModel):
    section: str
    tone: str
    intensity: int = Field(ge=0, le=100)
    valence: int = Field(ge=-100, le=100)
    note: str


class EmotionModule(BaseModel):
    dominant_mood: str
    mood_arc: str
    imagery: list[str]
    themes: list[str]
    color_palette: list[ColorSwatch]
    curve: list[EmotionPoint]


class RhymeLegendItem(BaseModel):
    group: str
    sound: str
    examples: list[str]


class RhymeLine(BaseModel):
    text: str
    end_word: str
    rhyme_group: str
    syllables: int


class RhymeSection(BaseModel):
    name: str
    role: str
    rhythm_note: str
    lines: list[RhymeLine]


class RhymeStructureModule(BaseModel):
    form_summary: str
    rhyme_scheme_pattern: str
    cadence_notes: str
    rhyme_legend: list[RhymeLegendItem]
    sections: list[RhymeSection]


class ChordSuggestion(BaseModel):
    section: str
    progression: str
    key_bpm: str
    vibe: str


class AlternativeLine(BaseModel):
    original: str
    rewrite: str
    style: str
    why: str


class SimilarTheme(BaseModel):
    theme: str
    description: str


class InspirationModule(BaseModel):
    chord_progressions: list[ChordSuggestion]
    alternative_lines: list[AlternativeLine]
    similar_themes: list[SimilarTheme]
    creative_prompts: list[str]


class LyricAnalysisResult(BaseModel):
    meta: AnalysisMeta
    translation: TranslationModule
    emotion: EmotionModule
    rhyme_structure: RhymeStructureModule
    inspiration: InspirationModule


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _extract_json_object(raw_text: str) -> dict[str, Any]:
    """Parse JSON safely, stripping markdown fences if a provider adds them."""
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            raise ValueError("Model output did not contain a valid JSON object.")
        return json.loads(match.group(0))


def _detect_language(text: str) -> str:
    if re.search(r"[\uac00-\ud7af]", text):
        return "Korean"
    if re.search(r"[\u3040-\u30ff]", text):
        return "Japanese"
    if re.search(r"[\u4e00-\u9fff]", text):
        return "Chinese"
    return "English"


def _estimate_syllables(line: str, lang: str) -> int:
    clean = re.sub(r"[^\w\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]", "", line)
    if not clean:
        return 0
    if lang in ("Chinese", "Japanese", "Korean"):
        return len(clean)
    words = re.findall(r"[A-Za-z']+", line)
    total = 0
    for w in words:
        groups = re.findall(r"[aeiouyAEIOUY]+", w)
        total += max(1, len(groups))
    return total


def _parse_sections(lyrics: str) -> list[tuple[str, list[str]]]:
    """Split lyrics into titled sections using [Section] headers or blank lines."""
    blocks: list[tuple[str, list[str]]] = []
    current_name = "Verse 1"
    current_lines: list[str] = []
    auto_idx = 1

    for raw in lyrics.splitlines():
        line = raw.strip()
        header = re.match(r"^\[(.+?)\]$", line)
        if header:
            if current_lines:
                blocks.append((current_name, current_lines))
                current_lines = []
            current_name = header.group(1).strip()
            continue
        if not line:
            if current_lines:
                blocks.append((current_name, current_lines))
                current_lines = []
                auto_idx += 1
                current_name = f"Section {auto_idx}"
            continue
        current_lines.append(line)

    if current_lines:
        blocks.append((current_name, current_lines))

    return blocks or [("Verse 1", [lyrics.strip()])]


def build_demo_analysis(lyrics: str, target_language: str = "Chinese", title: str = "") -> LyricAnalysisResult:
    """Deterministic demo analyzer used when no API key is configured."""
    source_lang = _detect_language(lyrics)
    sections = _parse_sections(lyrics)
    inferred_title = title.strip() or ("Midnight Neon Demo" if "neon" in lyrics.lower() else "Untitled Demo Track")

    # Curated flagship demo output if the sample English track is submitted
    if "paper lanterns" in lyrics.lower() and "subway train" in lyrics.lower():
        return LyricAnalysisResult.model_validate(
            {
                "meta": {
                    "title": title.strip() or "Neon Rain on Line 4",
                    "source_language": "English",
                    "target_language": target_language,
                    "mode": "demo",
                    "model": "demo-mock-engine",
                    "summary": "一首带着深夜都市氛围的 Indie Pop 歌词，从微凉克制的雨夜独白逐步推向温暖释放的副歌。",
                },
                "translation": {
                    "overall_note": "演示模式内置精译示例；配置 OpenAI 兼容 API Key 后可对任意语言歌词进行实时模型精译。",
                    "lines": [
                        {"index": 1, "section": "Verse 1", "original": "Paper lanterns tremble in the neon rain", "translated": "纸灯笼在霓虹雨幕中轻轻颤动", "nuance": "tremble 把灯光拟人化，增添脆弱感"},
                        {"index": 2, "section": "Verse 1", "original": "Counting every heartbeat on the subway train", "translated": "在地铁列车上细数每一次心跳", "nuance": "密闭通勤空间与私密情绪形成对照"},
                        {"index": 3, "section": "Verse 1", "original": "Coffee cups are cooling by the window pane", "translated": "窗棂旁的咖啡渐渐凉去", "nuance": "冷暖变化暗示时间流逝"},
                        {"index": 4, "section": "Verse 1", "original": "Whispering the words I never could explain", "translated": "低声念出那些始终未能说清的话", "nuance": "四句一韵，营造回旋倾诉感"},
                        {"index": 5, "section": "Chorus", "original": "Hold me where the city lights collide", "translated": "在城市灯火交错的地方抱紧我", "nuance": "collide 增强副歌画面张力"},
                        {"index": 6, "section": "Chorus", "original": "Leave the quiet shadows far behind", "translated": "把沉默的阴影远远甩在身后", "nuance": "从内敛转向主动挣脱"},
                        {"index": 7, "section": "Chorus", "original": "Every silver echo pulls me to your side", "translated": "每一道银色回响都将我引向你身旁", "nuance": "silver echo 联觉画面感"},
                        {"index": 8, "section": "Chorus", "original": "We are burning brighter than the midnight tide", "translated": "我们燃烧得比午夜潮汐更炽烈", "nuance": "情绪峰值，明暗强烈反差"},
                        {"index": 9, "section": "Bridge", "original": "Maybe tomorrow turns to quiet gold", "translated": "或许明天会化作宁静的金色", "nuance": "色彩由冷蓝转为暖金"},
                        {"index": 10, "section": "Bridge", "original": "Stories written softly in the winter cold", "translated": "那些在冬寒里轻声写下的故事", "nuance": "收束回温柔余韵"},
                    ],
                },
                "emotion": {
                    "dominant_mood": "微凉眷恋 → 释然炽热",
                    "mood_arc": "Verse 1 以雨夜通勤的孤独细节铺陈克制情绪；Chorus 借灯火与潮汐意象快速拉升能量与明亮感；Bridge 沉静下来，用金色黎明完成希望感的着陆。",
                    "imagery": ["霓虹雨夜", "地铁心跳", "银色回响", "午夜潮汐", "金色黎明"],
                    "themes": ["都市孤独", "情感靠近", "黑夜与微光", "未竟之言"],
                    "color_palette": [
                        {"hex": "#1E293B", "name": "午夜石板蓝", "role": "Verse 1 雨夜基调"},
                        {"hex": "#6366F1", "name": "霓虹靛紫", "role": "城市灯火与回忆"},
                        {"hex": "#F43F5E", "name": "心脉玫红", "role": "Chorus 情绪爆发"},
                        {"hex": "#F59E0B", "name": "晨曦琥珀", "role": "Bridge 温暖尾韵"},
                    ],
                    "curve": [
                        {"section": "Verse 1", "tone": "克制思念", "intensity": 38, "valence": -28, "note": "细碎环境声与未说出口的话"},
                        {"section": "Pre-Shift", "tone": "积蓄期待", "intensity": 56, "valence": 5, "note": "地铁窗口意象过渡"},
                        {"section": "Chorus", "tone": "炽热靠近", "intensity": 88, "valence": 68, "note": "灯火交错与潮汐隐喻推至高潮"},
                        {"section": "Bridge", "tone": "宁静释然", "intensity": 52, "valence": 46, "note": "冷冬转为金色明天的余韵"},
                    ],
                },
                "rhyme_structure": {
                    "form_summary": "Verse 1 → Chorus → Bridge",
                    "rhyme_scheme_pattern": "AAAA / BBBB / CC",
                    "cadence_notes": "Verse 1 采用规整的 11 音节长句配四连韵 (-ain)，听感像列车轨道的稳定律动；Chorus 收紧为 9–11 音节并切换开口长元音 (-ide)，副歌高音处更具穿透力。",
                    "rhyme_legend": [
                        {"group": "A", "sound": "/eɪn/ (-ain)", "examples": ["rain", "train", "pane", "explain"]},
                        {"group": "B", "sound": "/aɪd/ (-ide/-ind)", "examples": ["collide", "behind", "side", "tide"]},
                        {"group": "C", "sound": "/oʊld/ (-old)", "examples": ["gold", "cold"]},
                    ],
                    "sections": [
                        {
                            "name": "Verse 1",
                            "role": "场景建立与情绪铺垫",
                            "rhythm_note": "稳定四连韵，适合轻声气声演唱",
                            "lines": [
                                {"text": "Paper lanterns tremble in the neon rain", "end_word": "rain", "rhyme_group": "A", "syllables": 11},
                                {"text": "Counting every heartbeat on the subway train", "end_word": "train", "rhyme_group": "A", "syllables": 11},
                                {"text": "Coffee cups are cooling by the window pane", "end_word": "pane", "rhyme_group": "A", "syllables": 11},
                                {"text": "Whispering the words I never could explain", "end_word": "explain", "rhyme_group": "A", "syllables": 11},
                            ],
                        },
                        {
                            "name": "Chorus",
                            "role": "情感释放与核心记忆点",
                            "rhythm_note": "开口双元音拉长，建议加和声叠唱",
                            "lines": [
                                {"text": "Hold me where the city lights collide", "end_word": "collide", "rhyme_group": "B", "syllables": 9},
                                {"text": "Leave the quiet shadows far behind", "end_word": "behind", "rhyme_group": "B", "syllables": 9},
                                {"text": "Every silver echo pulls me to your side", "end_word": "side", "rhyme_group": "B", "syllables": 11},
                                {"text": "We are burning brighter than the midnight tide", "end_word": "tide", "rhyme_group": "B", "syllables": 11},
                            ],
                        },
                        {
                            "name": "Bridge",
                            "role": "色彩转调与余韵收束",
                            "rhythm_note": "放慢半拍，留出钢琴长延音空间",
                            "lines": [
                                {"text": "Maybe tomorrow turns to quiet gold", "end_word": "gold", "rhyme_group": "C", "syllables": 10},
                                {"text": "Stories written softly in the winter cold", "end_word": "cold", "rhyme_group": "C", "syllables": 11},
                            ],
                        },
                    ],
                },
                "inspiration": {
                    "chord_progressions": [
                        {"section": "Verse", "progression": "Emaj7 – C#m7 – Aadd9 – Bsus4", "key_bpm": "E Major · 88 BPM", "vibe": "Dreamy City Pop / 微雨Lo-Fi感"},
                        {"section": "Chorus", "progression": "A – B – G#m7 – C#m7", "key_bpm": "E Major · 88 BPM", "vibe": "Royal Road 走向，副歌开阔上扬"},
                        {"section": "Bridge", "progression": "F#m7 – G#m7 – Aadd9 – B", "key_bpm": "E Major · 88 BPM", "vibe": "逐步攀升后留白收束"},
                    ],
                    "alternative_lines": [
                        {"original": "Coffee cups are cooling by the window pane", "rewrite": "Steam fades out like footprints in the passing rain", "style": "Poetic", "why": "把冷却的咖啡具象为消逝的足迹，强化时间与思念意象。"},
                        {"original": "Hold me where the city lights collide", "rewrite": "Catch me where the red lights turn to white", "style": "Minimalist", "why": "红绿灯变白光的瞬间更具都市电影感，节奏也更干脆。"},
                        {"original": "Maybe tomorrow turns to quiet gold", "rewrite": "Hold on till the skyline spills in gold", "style": "Anthemic", "why": "增强动词画面感，适合结尾副歌升调前衔接。"},
                    ],
                    "similar_themes": [
                        {"theme": "末班地铁告白", "description": "利用车窗倒影、广播报站与玻璃雾气构建近在咫尺的私密氛围。"},
                        {"theme": "霓虹与晨雾的色彩对照", "description": "前半段保持冷色调人造光，副歌或桥段引入自然光完成心理转折。"},
                        {"theme": "没有寄出的录音备忘录", "description": "把歌词写成一段午夜语音草稿，用碎句和停顿强化真实感。"},
                    ],
                    "creative_prompts": [
                        "尝试在 Verse 2 加入一个具体的感官细节（例如雨刷声、耳机漏音或站台编号）。",
                        "把副歌最后一句抽空伴奏，只保留人声与一声轻微的地铁关门音效作为 Hook。",
                        "将视角从「我」切换到「窗外的城市」，重写 4 行作为隐藏 Outro。",
                    ],
                },
            }
        )

    # Generic smart demo fallback for any custom user lyrics without an API key
    translated_lines: list[TranslatedLine] = []
    rhyme_sections: list[RhymeSection] = []
    curve: list[EmotionPoint] = []
    legend_map: dict[str, list[str]] = {}
    letters = "ABCDEFGH"
    idx = 1

    for s_idx, (sec_name, lines) in enumerate(sections):
        rhyme_lines: list[RhymeLine] = []
        group_for_sec = letters[s_idx % len(letters)]
        for l_idx, line in enumerate(lines):
            translated_lines.append(
                TranslatedLine(
                    index=idx,
                    section=sec_name,
                    original=line,
                    translated=f"[Demo 预览 · {target_language}] {line}",
                    nuance="配置 API Key 后可生成真实语义精译与意象注释",
                )
            )
            tokens = re.findall(r"[A-Za-z0-9']+|\S", line)
            end_word = tokens[-1] if tokens else line[-1:]
            rhyme_group = group_for_sec if l_idx % 2 == 0 or len(lines) <= 2 else letters[(s_idx + 1) % len(letters)]
            legend_map.setdefault(rhyme_group, []).append(end_word)
            rhyme_lines.append(
                RhymeLine(
                    text=line,
                    end_word=end_word,
                    rhyme_group=rhyme_group,
                    syllables=_estimate_syllables(line, source_lang),
                )
            )
            idx += 1

        is_chorus = "chorus" in sec_name.lower() or "副歌" in sec_name
        intensity = 82 if is_chorus else min(72, 42 + s_idx * 10)
        valence = 38 if is_chorus else (-10 if s_idx == 0 else 15)
        curve.append(
            EmotionPoint(
                section=sec_name,
                tone="情绪释放" if is_chorus else "叙事铺陈",
                intensity=intensity,
                valence=valence,
                note=f"包含 {len(lines)} 行歌词，演示模式已自动完成结构切分。",
            )
        )
        rhyme_sections.append(
            RhymeSection(
                name=sec_name,
                role="核心高潮" if is_chorus else "叙事推进",
                rhythm_note="演示模式基于字符/元音估算音节数",
                lines=rhyme_lines,
            )
        )

    rhyme_legend = [
        RhymeLegendItem(group=g, sound=f"分组 {g}", examples=list(dict.fromkeys(words))[:5])
        for g, words in legend_map.items()
    ]

    return LyricAnalysisResult(
        meta=AnalysisMeta(
            title=inferred_title,
            source_language=source_lang,
            target_language=target_language,
            mode="demo",
            model="demo-mock-engine",
            summary=f"当前为演示模式（未配置 API Key）。已为你自动拆解 {len(sections)} 个段落、共 {idx - 1} 行 {source_lang} 歌词。",
        ),
        translation=TranslationModule(
            overall_note="在右上角 API 设置抽屉填入 OpenAI 兼容密钥，或在 .env 中配置 OPENAI_API_KEY，即可启用实时 AI 逐句翻译。",
            lines=translated_lines,
        ),
        emotion=EmotionModule(
            dominant_mood="演示模式 · 情绪待解锁",
            mood_arc="已根据段落结构生成基础情绪曲线预览；接入大模型后可深度解析隐喻、情感转折与画面色彩。",
            imagery=["旋律切片", "段落推进", "留白呼吸"],
            themes=["自定义歌词解析", "结构韵律预览"],
            color_palette=[
                ColorSwatch(hex="#0F172A", name="深空灰蓝", role="主基调"),
                ColorSwatch(hex="#6366F1", name="工作室靛", role="核心情绪"),
                ColorSwatch(hex="#06B6D4", name="冷光青", role="过渡层次"),
                ColorSwatch(hex="#F59E0B", name="暖调琥珀", role="副歌提亮"),
            ],
            curve=curve,
        ),
        rhyme_structure=RhymeStructureModule(
            form_summary=" → ".join(name for name, _ in sections),
            rhyme_scheme_pattern=" / ".join(sorted(legend_map.keys())),
            cadence_notes="演示模式展示基础段落切分与尾词音节估算；实时模式将执行精准音标与押韵族识别。",
            rhyme_legend=rhyme_legend,
            sections=rhyme_sections,
        ),
        inspiration=InspirationModule(
            chord_progressions=[
                ChordSuggestion(section="Verse", progression="Am – F – C – G", key_bpm="C Major · 84 BPM", vibe="通用流行叙事铺陈"),
                ChordSuggestion(section="Chorus", progression="F – G – Em – Am", key_bpm="C Major · 84 BPM", vibe="情绪开阔、易于记忆"),
            ],
            alternative_lines=[
                AlternativeLine(
                    original=translated_lines[0].original,
                    rewrite="（接入 API Key 后将在此生成多风格改写句）",
                    style="Live Mode",
                    why="支持 Poetic / Minimalist / Anthemic 等多种重写方向。",
                )
            ],
            similar_themes=[
                SimilarTheme(theme="意象对比法", description="尝试为每一段指定一个核心物件和一种光线颜色。"),
                SimilarTheme(theme="句长节奏错落", description="在副歌处缩短单句音节，让情绪更容易落在强拍上。"),
            ],
            creative_prompts=[
                "试着把第一段里抽象的情绪词替换成一个具体的动作或场景细节。",
                "将副歌第一句的尾字换成开口元音，感受演唱时的释放感。",
            ],
        ),
    )


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/", include_in_schema=False)
async def serve_index() -> FileResponse:
    index_path = STATIC_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="static/index.html not found")
    return FileResponse(str(index_path))


@app.get("/api/health")
async def health_check() -> dict[str, Any]:
    return {
        "status": "ok",
        "backend_key_configured": bool(DEFAULT_API_KEY),
        "default_base_url": DEFAULT_BASE_URL,
        "default_model": DEFAULT_MODEL,
        "mode": "live" if DEFAULT_API_KEY else "demo",
    }


@app.post("/api/analyze", response_model=LyricAnalysisResult)
async def analyze_lyrics(payload: AnalyzeRequest) -> LyricAnalysisResult:
    cfg = payload.config
    api_key = (cfg.api_key.strip() if cfg and cfg.api_key else "") or DEFAULT_API_KEY
    base_url = (cfg.base_url.strip() if cfg and cfg.base_url else "") or DEFAULT_BASE_URL
    model = (cfg.model.strip() if cfg and cfg.model else "") or DEFAULT_MODEL

    # Automatic demo fallback when requested or when no key is configured
    if payload.demo or not api_key:
        return build_demo_analysis(
            lyrics=payload.lyrics,
            target_language=payload.target_language,
            title=payload.title,
        )

    client = AsyncOpenAI(api_key=api_key, base_url=base_url)
    user_prompt = build_user_prompt(
        lyrics=payload.lyrics,
        target_language=payload.target_language,
        title=payload.title,
    )

    try:
        # First attempt with JSON object response format (supported by most OpenAI-compat APIs)
        try:
            completion = await client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.4,
                response_format={"type": "json_object"},
            )
        except Exception:
            # Fallback for providers/local models that reject response_format
            completion = await client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.4,
            )

        raw_content = completion.choices[0].message.content or ""
        parsed = _extract_json_object(raw_content)

        # Normalize meta fields from server truth
        parsed.setdefault("meta", {})
        parsed["meta"]["mode"] = "live"
        parsed["meta"]["model"] = model
        parsed["meta"]["target_language"] = payload.target_language

        return LyricAnalysisResult.model_validate(parsed)

    except ValidationError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Model returned JSON that failed schema validation: {exc.errors()[:3]}",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Upstream LLM request failed: {exc}",
        ) from exc
