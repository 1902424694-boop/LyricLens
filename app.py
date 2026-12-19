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
from typing import Annotated, Any, Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    StringConstraints,
    ValidationInfo,
    field_validator,
    model_validator,
)

from prompts import build_user_prompt
from provider import request_analysis

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
load_dotenv(BASE_DIR / ".env")

DEFAULT_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip()
DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
DEFAULT_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()

app = FastAPI(
    title="LyricLens API",
    description="Open-source lyrics translator, emotion mapper, rhyme analyzer, and songwriting muse.",
    version="1.0.1",
)

# The Studio and API share one origin. No wildcard CORS or cross-site writes.
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.mount("/assets", StaticFiles(directory=STATIC_DIR / "assets"), name="assets")


@app.middleware("http")
async def protect_api(request: Request, call_next):
    if request.method == "POST":
        origin = request.headers.get("origin")
        if origin and origin != f"{request.url.scheme}://{request.url.netloc}":
            return JSONResponse({"detail": "请从本站提交请求。"}, status_code=403)
        if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/json":
            return JSONResponse({"detail": "请提交 JSON 请求。"}, status_code=415)
    response = await call_next(request)
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError):
    # FastAPI's default error body can contain the input, including config.api_key.
    hints = {
        "lyrics": "请输入 4 到 12000 个字符的歌词，至少包含一行正文。",
        "target_language": "请输入有效的目标语言。",
        "title": "歌名最多 120 个字符。",
        "config": "请检查 API 设置中的地址、模型和密钥格式。",
    }
    location = exc.errors()[0]["loc"]
    field = location[1] if len(location) > 1 else None
    detail = hints.get(field, "请求格式无效，请检查 JSON 字段及类型。")
    return JSONResponse({"detail": detail}, status_code=422)


# ---------------------------------------------------------------------------
# Request / Response Schemas
# ---------------------------------------------------------------------------


class InputModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, strict=True)


class ApiConfigOverride(InputModel):
    api_key: SecretStr | None = Field(default=None, max_length=4096)
    base_url: str | None = Field(default=None, max_length=2048)
    model: str | None = Field(default=None, max_length=200, pattern=r"^[^\x00-\x1f\x7f]*$")

    @field_validator("api_key")
    @classmethod
    def clean_key(cls, key: SecretStr | None) -> SecretStr | None:
        value = key.get_secret_value().strip() if key else ""
        if value and not re.fullmatch(r"[!-~]+", value):
            raise ValueError("Invalid credential")
        return SecretStr(value) if value else None


class AnalyzeRequest(InputModel):
    lyrics: str = Field(..., min_length=4, max_length=12000)
    target_language: str = Field(
        default="Chinese", min_length=1, max_length=40, pattern=r"^\p{L}[\p{L}\p{M} ()-]*$"
    )
    title: str = Field(default="", max_length=120, pattern=r"^[^\x00-\x1f\x7f]*$")
    demo: bool = Field(default=False, description="Force built-in demo mode")
    config: ApiConfigOverride | None = None

    @field_validator("lyrics")
    @classmethod
    def require_lyrics(cls, lyrics: str) -> str:
        if not _parse_sections(lyrics):
            raise ValueError("No lyric lines")
        return lyrics


NonBlank = Annotated[str, StringConstraints(pattern=r"\S")]


class AnalysisMeta(BaseModel):
    title: NonBlank
    source_language: NonBlank
    target_language: NonBlank
    mode: Literal["live", "demo"]
    model: str
    summary: NonBlank


class TranslatedLine(BaseModel):
    index: int = Field(ge=1, strict=True)
    section: NonBlank
    original: NonBlank
    translated: NonBlank
    nuance: str = ""


class TranslationModule(BaseModel):
    overall_note: str
    lines: list[TranslatedLine] = Field(min_length=1)


class ColorSwatch(BaseModel):
    hex: str = Field(pattern=r"^#[0-9A-Fa-f]{6}$")
    name: str
    role: str


class EmotionPoint(BaseModel):
    section: str
    tone: str
    intensity: int = Field(ge=0, le=100, strict=True)
    valence: int = Field(ge=-100, le=100, strict=True)
    note: str


class EmotionModule(BaseModel):
    dominant_mood: str
    mood_arc: str
    imagery: list[str]
    themes: list[str]
    color_palette: list[ColorSwatch] = Field(min_length=4, max_length=4)
    curve: list[EmotionPoint] = Field(min_length=1)


class RhymeLegendItem(BaseModel):
    group: str
    sound: str
    examples: list[str]


class RhymeLine(BaseModel):
    text: NonBlank
    end_word: str
    rhyme_group: NonBlank
    syllables: int = Field(ge=0, strict=True)


class RhymeSection(BaseModel):
    name: NonBlank
    role: str
    rhythm_note: str
    lines: list[RhymeLine] = Field(min_length=1)


class RhymeStructureModule(BaseModel):
    form_summary: str
    rhyme_scheme_pattern: str
    cadence_notes: str
    rhyme_legend: list[RhymeLegendItem]
    sections: list[RhymeSection] = Field(min_length=1)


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

    @model_validator(mode="after")
    def check_lyric_order(self, info: ValidationInfo) -> LyricAnalysisResult:
        lines = self.translation.lines
        if any(line.index != i for i, line in enumerate(lines, start=1)):
            raise ValueError("Translation indices must start at 1 and be consecutive")
        originals = [line.original for line in lines]
        rhymes = [line.text for section in self.rhyme_structure.sections for line in section.lines]
        # List comparison preserves order and repeated lines, unlike a set.
        expected = (info.context or {}).get("expected_lines", originals)
        if originals != expected or rhymes != expected:
            raise ValueError("Missing, changed or reordered lyrics")
        return self


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _extract_json_object(raw_text: str) -> dict[str, Any]:
    """Parse JSON safely, stripping markdown fences if a provider adds them."""
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    parsed = json.loads(text)
    if not isinstance(parsed, dict) or not isinstance(parsed.get("meta"), dict):
        raise TypeError("Expected a JSON object with metadata")
    return parsed


def _detect_language(text: str) -> str:
    if re.search(r"[\uac00-\ud7af]", text):
        return "Korean / English" if re.search(r"[A-Za-z]", text) else "Korean"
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
        header = re.fullmatch(r"\[(.*)\]", line)
        if header:
            if current_lines:
                blocks.append((current_name, current_lines))
                current_lines = []
            current_name = header.group(1).strip() or current_name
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

    return blocks


def _lyric_lines(lyrics: str) -> list[str]:
    return [line for _, lines in _parse_sections(lyrics) for line in lines]


def _normalized_sample(lyrics: str) -> list[str]:
    # Keep section headers, punctuation and case. Ignore outer spaces and blank lines only.
    return [line.strip() for line in lyrics.splitlines() if line.strip()]


def _load_samples() -> list[tuple[list[str], LyricAnalysisResult]]:
    # A JSON literal with a single JS assignment also works from file:// without fetch.
    source = (STATIC_DIR / "assets" / "samples.js").read_text(encoding="utf-8")
    samples = json.loads(source.strip().removeprefix("const SAMPLES = ").removesuffix(";"))
    return [
        (
            _normalized_sample(sample["lyrics"]),
            LyricAnalysisResult.model_validate(
                sample["result"], context={"expected_lines": _lyric_lines(sample["lyrics"])}
            ),
        )
        for sample in samples.values()
    ]


SAMPLES = _load_samples()


def build_demo_analysis(
    lyrics: str, target_language: str = "Chinese", title: str = ""
) -> LyricAnalysisResult:
    """Use an existing translation only for that exact song and target language."""
    normalized = _normalized_sample(lyrics)
    for sample, result in SAMPLES:
        if target_language == result.meta.target_language and normalized == sample:
            copy = result.model_copy(deep=True)
            copy.meta.title = title.strip() or copy.meta.title
            return copy

    sections = _parse_sections(lyrics)
    if not sections:
        raise ValueError("No lyric lines")
    source_lang = _detect_language("\n".join(line for _, lines in sections for line in lines))
    inferred_title = title.strip() or "自定义歌词预览"

    # Generic smart demo fallback for any custom user lyrics without an API key
    translated_lines: list[TranslatedLine] = []
    rhyme_sections: list[RhymeSection] = []
    curve: list[EmotionPoint] = []
    legend_map: dict[str, list[str]] = {}
    letters = "ABCDEF"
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
                    translated=f"[Demo · {target_language} · 仅展示原文] {line}",
                    nuance="配置 API Key 后可生成真实语义精译与意象注释",
                )
            )
            tokens = re.findall(r"[A-Za-z0-9']+|\w", line)
            end_word = tokens[-1] if tokens else line[-1:]
            rhyme_group = (
                group_for_sec if l_idx % 2 == 0 or len(lines) <= 2 else letters[(s_idx + 1) % len(letters)]
            )
            legend_map.setdefault(rhyme_group, []).append(end_word)
            rhyme_lines.append(
                RhymeLine(
                    text=line,
                    end_word=end_word,
                    rhyme_group=rhyme_group,
                    syllables=_estimate_syllables(line, _detect_language(line)),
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
            summary=f"当前为演示模式，仅预览结构和原文。已为你自动拆解 {len(sections)} 个段落、共 {idx - 1} 行 {source_lang} 歌词。",
        ),
        translation=TranslationModule(
            overall_note="没有匹配的示例译文。以下保留原文，关闭 Demo 并配置 API Key 后可进行实时翻译。",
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
            rhyme_scheme_pattern=" / ".join(
                "".join(line.rhyme_group for line in sec.lines) for sec in rhyme_sections
            ),
            cadence_notes="演示模式展示基础段落切分与尾词音节估算；实时模式将执行精准音标与押韵族识别。",
            rhyme_legend=rhyme_legend,
            sections=rhyme_sections,
        ),
        inspiration=InspirationModule(
            chord_progressions=[
                ChordSuggestion(
                    section="Verse",
                    progression="Am – F – C – G",
                    key_bpm="C Major · 84 BPM",
                    vibe="通用流行叙事铺陈",
                ),
                ChordSuggestion(
                    section="Chorus",
                    progression="F – G – Em – Am",
                    key_bpm="C Major · 84 BPM",
                    vibe="情绪开阔、易于记忆",
                ),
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
                SimilarTheme(
                    theme="句长节奏错落", description="在副歌处缩短单句音节，让情绪更容易落在强拍上。"
                ),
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
        "mode": "live" if DEFAULT_API_KEY else "demo",
    }


@app.post("/api/analyze", response_model=LyricAnalysisResult)
async def analyze_lyrics(payload: AnalyzeRequest) -> LyricAnalysisResult:
    cfg = payload.config or ApiConfigOverride()
    user_key = cfg.api_key.get_secret_value() if cfg.api_key else ""
    if payload.demo or (not (user_key or DEFAULT_API_KEY) and not (cfg.base_url and cfg.base_url.rstrip("/") != DEFAULT_BASE_URL.rstrip("/"))):
        return build_demo_analysis(payload.lyrics, payload.target_language, payload.title)

    # Never use a request-supplied destination with the server credential.
    custom = bool(cfg.base_url and cfg.base_url.rstrip("/") != DEFAULT_BASE_URL.rstrip("/"))
    if custom:
        if not user_key:
            raise HTTPException(400, "使用自定义 API 地址时，请同时填写自己的 API Key。")
        api_key, base_url = user_key, cfg.base_url
    else:
        api_key, base_url = user_key or DEFAULT_API_KEY, DEFAULT_BASE_URL
    model = cfg.model or DEFAULT_MODEL
    raw = await request_analysis(
        api_key=api_key,
        base_url=base_url,
        model=model,
        user_prompt=build_user_prompt(payload.lyrics, payload.target_language, payload.title),
        custom=custom,
    )
    try:
        parsed = _extract_json_object(raw)
        parsed["meta"].update(mode="live", model=model, target_language=payload.target_language)
        return LyricAnalysisResult.model_validate(
            parsed, context={"expected_lines": _lyric_lines(payload.lyrics)}
        )
    except (TypeError, ValueError, RecursionError):
        raise HTTPException(502, "模型结果格式错误，或歌词行数、原文、顺序与输入不一致。") from None
