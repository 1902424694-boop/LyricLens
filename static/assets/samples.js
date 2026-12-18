const SAMPLES = {
  "neon": {
    "lyrics": "[Verse 1]\nPaper lanterns tremble in the neon rain\nCounting every heartbeat on the subway train\nCoffee cups are cooling by the window pane\nWhispering the words I never could explain\n\n[Chorus]\nHold me where the city lights collide\nLeave the quiet shadows far behind\nEvery silver echo pulls me to your side\nWe are burning brighter than the midnight tide\n\n[Bridge]\nMaybe tomorrow turns to quiet gold\nStories written softly in the winter cold",
    "result": {
      "meta": {
        "title": "Neon Rain on Line 4",
        "source_language": "English",
        "target_language": "Chinese",
        "mode": "demo",
        "model": "demo-mock-engine",
        "summary": "一首带着深夜都市氛围的 Indie Pop 歌词，从微凉克制的雨夜独白逐步推向温暖释放的副歌。"
      },
      "translation": {
        "overall_note": "演示模式内置精译示例；配置 OpenAI 兼容 API Key 后可对任意语言歌词进行实时模型精译。",
        "lines": [
          {
            "index": 1,
            "section": "Verse 1",
            "original": "Paper lanterns tremble in the neon rain",
            "translated": "纸灯笼在霓虹雨幕中轻轻颤动",
            "nuance": "tremble 把灯光拟人化，增添脆弱感"
          },
          {
            "index": 2,
            "section": "Verse 1",
            "original": "Counting every heartbeat on the subway train",
            "translated": "在地铁列车上细数每一次心跳",
            "nuance": "密闭通勤空间与私密情绪形成对照"
          },
          {
            "index": 3,
            "section": "Verse 1",
            "original": "Coffee cups are cooling by the window pane",
            "translated": "窗棂旁的咖啡渐渐凉去",
            "nuance": "冷暖变化暗示时间流逝"
          },
          {
            "index": 4,
            "section": "Verse 1",
            "original": "Whispering the words I never could explain",
            "translated": "低声念出那些始终未能说清的话",
            "nuance": "四句一韵，营造回旋倾诉感"
          },
          {
            "index": 5,
            "section": "Chorus",
            "original": "Hold me where the city lights collide",
            "translated": "在城市灯火交错的地方抱紧我",
            "nuance": "collide 增强副歌画面张力"
          },
          {
            "index": 6,
            "section": "Chorus",
            "original": "Leave the quiet shadows far behind",
            "translated": "把沉默的阴影远远甩在身后",
            "nuance": "从内敛转向主动挣脱"
          },
          {
            "index": 7,
            "section": "Chorus",
            "original": "Every silver echo pulls me to your side",
            "translated": "每一道银色回响都将我引向你身旁",
            "nuance": "silver echo 联觉画面感"
          },
          {
            "index": 8,
            "section": "Chorus",
            "original": "We are burning brighter than the midnight tide",
            "translated": "我们燃烧得比午夜潮汐更炽烈",
            "nuance": "情绪峰值，明暗强烈反差"
          },
          {
            "index": 9,
            "section": "Bridge",
            "original": "Maybe tomorrow turns to quiet gold",
            "translated": "或许明天会化作宁静的金色",
            "nuance": "色彩由冷蓝转为暖金"
          },
          {
            "index": 10,
            "section": "Bridge",
            "original": "Stories written softly in the winter cold",
            "translated": "那些在冬寒里轻声写下的故事",
            "nuance": "收束回温柔余韵"
          }
        ]
      },
      "emotion": {
        "dominant_mood": "微凉眷恋 → 释然炽热",
        "mood_arc": "Verse 1 以雨夜通勤的孤独细节铺陈克制情绪；Chorus 借灯火与潮汐意象快速拉升能量与明亮感；Bridge 沉静下来，用金色黎明完成希望感的着陆。",
        "imagery": [
          "霓虹雨夜",
          "地铁心跳",
          "银色回响",
          "午夜潮汐",
          "金色黎明"
        ],
        "themes": [
          "都市孤独",
          "情感靠近",
          "黑夜与微光",
          "未竟之言"
        ],
        "color_palette": [
          {
            "hex": "#1E293B",
            "name": "午夜石板蓝",
            "role": "Verse 1 雨夜基调"
          },
          {
            "hex": "#6366F1",
            "name": "霓虹靛紫",
            "role": "城市灯火与回忆"
          },
          {
            "hex": "#F43F5E",
            "name": "心脉玫红",
            "role": "Chorus 情绪爆发"
          },
          {
            "hex": "#F59E0B",
            "name": "晨曦琥珀",
            "role": "Bridge 温暖尾韵"
          }
        ],
        "curve": [
          {
            "section": "Verse 1",
            "tone": "克制思念",
            "intensity": 38,
            "valence": -28,
            "note": "细碎环境声与未说出口的话"
          },
          {
            "section": "Pre-Shift",
            "tone": "积蓄期待",
            "intensity": 56,
            "valence": 5,
            "note": "地铁窗口意象过渡"
          },
          {
            "section": "Chorus",
            "tone": "炽热靠近",
            "intensity": 88,
            "valence": 68,
            "note": "灯火交错与潮汐隐喻推至高潮"
          },
          {
            "section": "Bridge",
            "tone": "宁静释然",
            "intensity": 52,
            "valence": 46,
            "note": "冷冬转为金色明天的余韵"
          }
        ]
      },
      "rhyme_structure": {
        "form_summary": "Verse 1 → Chorus → Bridge",
        "rhyme_scheme_pattern": "AAAA / BBBB / CC",
        "cadence_notes": "Verse 1 采用规整的 11 音节长句配四连韵 (-ain)，听感像列车轨道的稳定律动；Chorus 收紧为 9–11 音节并切换开口长元音 (-ide)，副歌高音处更具穿透力。",
        "rhyme_legend": [
          {
            "group": "A",
            "sound": "/eɪn/ (-ain)",
            "examples": [
              "rain",
              "train",
              "pane",
              "explain"
            ]
          },
          {
            "group": "B",
            "sound": "/aɪd/ (-ide/-ind)",
            "examples": [
              "collide",
              "behind",
              "side",
              "tide"
            ]
          },
          {
            "group": "C",
            "sound": "/oʊld/ (-old)",
            "examples": [
              "gold",
              "cold"
            ]
          }
        ],
        "sections": [
          {
            "name": "Verse 1",
            "role": "场景建立与情绪铺垫",
            "rhythm_note": "稳定四连韵，适合轻声气声演唱",
            "lines": [
              {
                "text": "Paper lanterns tremble in the neon rain",
                "end_word": "rain",
                "rhyme_group": "A",
                "syllables": 11
              },
              {
                "text": "Counting every heartbeat on the subway train",
                "end_word": "train",
                "rhyme_group": "A",
                "syllables": 11
              },
              {
                "text": "Coffee cups are cooling by the window pane",
                "end_word": "pane",
                "rhyme_group": "A",
                "syllables": 11
              },
              {
                "text": "Whispering the words I never could explain",
                "end_word": "explain",
                "rhyme_group": "A",
                "syllables": 11
              }
            ]
          },
          {
            "name": "Chorus",
            "role": "情感释放与核心记忆点",
            "rhythm_note": "开口双元音拉长，建议加和声叠唱",
            "lines": [
              {
                "text": "Hold me where the city lights collide",
                "end_word": "collide",
                "rhyme_group": "B",
                "syllables": 9
              },
              {
                "text": "Leave the quiet shadows far behind",
                "end_word": "behind",
                "rhyme_group": "B",
                "syllables": 9
              },
              {
                "text": "Every silver echo pulls me to your side",
                "end_word": "side",
                "rhyme_group": "B",
                "syllables": 11
              },
              {
                "text": "We are burning brighter than the midnight tide",
                "end_word": "tide",
                "rhyme_group": "B",
                "syllables": 11
              }
            ]
          },
          {
            "name": "Bridge",
            "role": "色彩转调与余韵收束",
            "rhythm_note": "放慢半拍，留出钢琴长延音空间",
            "lines": [
              {
                "text": "Maybe tomorrow turns to quiet gold",
                "end_word": "gold",
                "rhyme_group": "C",
                "syllables": 10
              },
              {
                "text": "Stories written softly in the winter cold",
                "end_word": "cold",
                "rhyme_group": "C",
                "syllables": 11
              }
            ]
          }
        ]
      },
      "inspiration": {
        "chord_progressions": [
          {
            "section": "Verse",
            "progression": "Emaj7 – C#m7 – Aadd9 – Bsus4",
            "key_bpm": "E Major · 88 BPM",
            "vibe": "Dreamy City Pop / 微雨 Lo-Fi 感"
          },
          {
            "section": "Chorus",
            "progression": "A – B – G#m7 – C#m7",
            "key_bpm": "E Major · 88 BPM",
            "vibe": "Royal Road 走向，副歌开阔上扬"
          },
          {
            "section": "Bridge",
            "progression": "F#m7 – G#m7 – Aadd9 – B",
            "key_bpm": "E Major · 88 BPM",
            "vibe": "逐步攀升后留白收束"
          }
        ],
        "alternative_lines": [
          {
            "original": "Coffee cups are cooling by the window pane",
            "rewrite": "Steam fades out like footprints in the passing rain",
            "style": "Poetic",
            "why": "把冷却的咖啡具象为消逝的足迹，强化时间与思念意象。"
          },
          {
            "original": "Hold me where the city lights collide",
            "rewrite": "Catch me where the red lights turn to white",
            "style": "Minimalist",
            "why": "红绿灯变白光的瞬间更具都市电影感，节奏也更干脆。"
          },
          {
            "original": "Maybe tomorrow turns to quiet gold",
            "rewrite": "Hold on till the skyline spills in gold",
            "style": "Anthemic",
            "why": "增强动词画面感，适合结尾副歌升调前衔接。"
          }
        ],
        "similar_themes": [
          {
            "theme": "末班地铁告白",
            "description": "利用车窗倒影、广播报站与玻璃雾气构建近在咫尺的私密氛围。"
          },
          {
            "theme": "霓虹与晨雾的色彩对照",
            "description": "前半段保持冷色调人造光，副歌或桥段引入自然光完成心理转折。"
          },
          {
            "theme": "没有寄出的录音备忘录",
            "description": "把歌词写成一段午夜语音草稿，用碎句和停顿强化真实感。"
          }
        ],
        "creative_prompts": [
          "尝试在 Verse 2 加入一个具体的感官细节（例如雨刷声、耳机漏音或站台编号）。",
          "把副歌最后一句抽空伴奏，只保留人声与一声轻微的地铁关门音效作为 Hook。",
          "将视角从「我」切换到「窗外的城市」，重写 4 行作为隐藏 Outro。"
        ]
      }
    }
  },
  "station": {
    "lyrics": "[Verse 1]\n末班车把站台染成橘红色\n背包里的耳机还播着旧歌\n路灯拉长我们沉默的轮廓\n有些话没说完就被风吹破\n\n[Chorus]\n如果时间能停在这一刻\n不用管下一站会通往哪呢\n晚风吹过城市温柔的夜色\n你的笑容比星光还要清澈",
    "result": {
      "meta": {
        "title": "晚风车站",
        "source_language": "Chinese",
        "target_language": "English",
        "mode": "demo",
        "model": "demo-mock-engine",
        "summary": "温暖治愈的华语 City Pop 短诗，以橘红色站台与晚风意象记录一段轻轻悬停的青春告白。"
      },
      "translation": {
        "overall_note": "译文尽量保留短句呼吸感与温柔口语度，便于英文配唱或跨语种创作参考。",
        "lines": [
          {
            "index": 1,
            "section": "Verse 1",
            "original": "末班车把站台染成橘红色",
            "translated": "The last train paints the platform amber red",
            "nuance": "橘红色传达黄昏余温与离别感"
          },
          {
            "index": 2,
            "section": "Verse 1",
            "original": "背包里的耳机还播着旧歌",
            "translated": "Old songs still whisper from my backpack buds",
            "nuance": "日常物件唤起怀旧情绪"
          },
          {
            "index": 3,
            "section": "Verse 1",
            "original": "路灯拉长我们沉默的轮廓",
            "translated": "Streetlights stretch our quiet silhouettes",
            "nuance": "沉默的轮廓暗示欲言又止"
          },
          {
            "index": 4,
            "section": "Verse 1",
            "original": "有些话没说完就被风吹破",
            "translated": "Unfinished words dissolve into the breeze",
            "nuance": "风吹破译为 dissolve 更贴合英文画面"
          },
          {
            "index": 5,
            "section": "Chorus",
            "original": "如果时间能停在这一刻",
            "translated": "If only time could linger in this frame",
            "nuance": "副歌核心祈愿，情感抬头"
          },
          {
            "index": 6,
            "section": "Chorus",
            "original": "不用管下一站会通往哪呢",
            "translated": "No need to ask where the next stop will go",
            "nuance": "口语语气词“呢”保留松弛感"
          },
          {
            "index": 7,
            "section": "Chorus",
            "original": "晚风吹过城市温柔的夜色",
            "translated": "Night breeze drifts through the city's gentle glow",
            "nuance": "视觉与触觉叠加的温柔意境"
          },
          {
            "index": 8,
            "section": "Chorus",
            "original": "你的笑容比星光还要清澈",
            "translated": "Your smile shines clearer than the quiet stars",
            "nuance": "用清澈收尾，点亮情绪高点"
          }
        ]
      },
      "emotion": {
        "dominant_mood": "黄昏微惆怅 → 晚风治愈",
        "mood_arc": "主歌在橘红色站台与未说完的话里微带留恋；副歌轻轻松开焦虑，把焦点收回到眼前的晚风与笑容。",
        "imagery": [
          "橘红色站台",
          "旧歌耳机",
          "沉默轮廓",
          "晚风星光"
        ],
        "themes": [
          "短暂定格",
          "告别与留恋",
          "都市晚风"
        ],
        "color_palette": [
          {
            "hex": "#EA580C",
            "name": "橘红站台",
            "role": "Verse 1 黄昏落日"
          },
          {
            "hex": "#334155",
            "name": "柏油暮灰",
            "role": "城市路灯阴影"
          },
          {
            "hex": "#38BDF8",
            "name": "清澈夜蓝",
            "role": "Chorus 晚风星光"
          },
          {
            "hex": "#FDE68A",
            "name": "星光浅金",
            "role": "笑容记忆点"
          }
        ],
        "curve": [
          {
            "section": "Verse 1",
            "tone": "克制怀旧",
            "intensity": 40,
            "valence": -12,
            "note": "末班车与未完之言"
          },
          {
            "section": "Chorus A",
            "tone": "温柔悬停",
            "intensity": 68,
            "valence": 42,
            "note": "渴望时间暂停"
          },
          {
            "section": "Chorus B",
            "tone": "清澈释然",
            "intensity": 79,
            "valence": 74,
            "note": "笑容比星光更清澈"
          }
        ]
      },
      "rhyme_structure": {
        "form_summary": "Verse 1 → Chorus",
        "rhyme_scheme_pattern": "AAAA / BBBB (一韵到底)",
        "cadence_notes": "全曲押「e / o」韵部（色、歌、廓、破、刻、呢、色、澈），字数集中在 11–13 字，像平稳行驶的电车一样顺滑上口。",
        "rhyme_legend": [
          {
            "group": "A",
            "sound": "e/o 韵（梭波辙）",
            "examples": [
              "色",
              "歌",
              "廓",
              "破",
              "刻",
              "澈"
            ]
          }
        ],
        "sections": [
          {
            "name": "Verse 1",
            "role": "黄昏场景铺陈",
            "rhythm_note": "每句 11 字，自然停顿清晰",
            "lines": [
              {
                "text": "末班车把站台染成橘红色",
                "end_word": "色",
                "rhyme_group": "A",
                "syllables": 11
              },
              {
                "text": "背包里的耳机还播着旧歌",
                "end_word": "歌",
                "rhyme_group": "A",
                "syllables": 11
              },
              {
                "text": "路灯拉长我们沉默的轮廓",
                "end_word": "廓",
                "rhyme_group": "A",
                "syllables": 11
              },
              {
                "text": "有些话没说完就被风吹破",
                "end_word": "破",
                "rhyme_group": "A",
                "syllables": 11
              }
            ]
          },
          {
            "name": "Chorus",
            "role": "情绪舒展与记忆钩子",
            "rhythm_note": "“这一刻”与“哪呢”形成轻量切分",
            "lines": [
              {
                "text": "如果时间能停在这一刻",
                "end_word": "刻",
                "rhyme_group": "A",
                "syllables": 10
              },
              {
                "text": "不用管下一站会通往哪呢",
                "end_word": "呢",
                "rhyme_group": "A",
                "syllables": 11
              },
              {
                "text": "晚风吹过城市温柔的夜色",
                "end_word": "色",
                "rhyme_group": "A",
                "syllables": 11
              },
              {
                "text": "你的笑容比星光还要清澈",
                "end_word": "澈",
                "rhyme_group": "A",
                "syllables": 11
              }
            ]
          }
        ]
      },
      "inspiration": {
        "chord_progressions": [
          {
            "section": "Verse",
            "progression": "Gmaj7 – F#m7 – Em7 – Dmaj7",
            "key_bpm": "D Major · 92 BPM",
            "vibe": "轻盈 City Pop 日系电钢琴"
          },
          {
            "section": "Chorus",
            "progression": "Gmaj7 – A7 – F#m7 – Bm7",
            "key_bpm": "D Major · 92 BPM",
            "vibe": "明快微甜、副歌呼吸感强"
          }
        ],
        "alternative_lines": [
          {
            "original": "有些话没说完就被风吹破",
            "rewrite": "那句再见刚出口就被晚风折",
            "style": "Poetic",
            "why": "“折”字更具动作质感，也延续押韵。"
          },
          {
            "original": "你的笑容比星光还要清澈",
            "rewrite": "你的眼神藏着一整片银河",
            "style": "Anthemic",
            "why": "放大副歌空间感，适合结尾升调。"
          }
        ],
        "similar_themes": [
          {
            "theme": "便利店屋檐躲雨",
            "description": "同样适合用暖色灯光与微凉夜色形成画面对比。"
          },
          {
            "theme": "胶片相机最后一张",
            "description": "把“停在这一刻”转化为“快门没舍得按下”。"
          }
        ],
        "creative_prompts": [
          "试着在第二段加入地铁报站或汽水开罐的环境采样本。",
          "在副歌第三句前留出半拍无伴奏呼吸，突出“晚风”二字。"
        ]
      }
    }
  },
  "seoul": {
    "lyrics": "[Verse 1]\n한강 위로 번져가는 불빛들\n조용해진 밤공기 속의 숨결\nWalking slow beneath the silver sky\nWaiting for a softer morning light\n\n[Chorus]\nStay with me until the dawn arrives\nEvery melody is coming back alive",
    "result": {
      "meta": {
        "title": "Midnight Seoul",
        "source_language": "Korean / English",
        "target_language": "Chinese",
        "mode": "demo",
        "model": "demo-mock-engine",
        "summary": "韩英双语交织的深夜 R&B 抒情碎片，以汉江灯火与凌晨微光营造静谧治愈的氛围。"
      },
      "translation": {
        "overall_note": "自动识别韩英混写段落，保持原曲松弛的夜晚呼吸感。",
        "lines": [
          {
            "index": 1,
            "section": "Verse 1",
            "original": "한강 위로 번져가는 불빛들",
            "translated": "汉江水面上缓缓晕开的灯火",
            "nuance": "번져가다 强调灯光在水面扩散的柔和感"
          },
          {
            "index": 2,
            "section": "Verse 1",
            "original": "조용해진 밤공기 속의 숨결",
            "translated": "安静夜色空气中的轻轻呼吸",
            "nuance": "空间由远景汉江拉近至呼吸近景"
          },
          {
            "index": 3,
            "section": "Verse 1",
            "original": "Walking slow beneath the silver sky",
            "translated": "在银色夜空下缓缓前行",
            "nuance": "切换英文自然拉长元音"
          },
          {
            "index": 4,
            "section": "Verse 1",
            "original": "Waiting for a softer morning light",
            "translated": "等待一束更柔和的晨光",
            "nuance": "sky / light 形成柔和半韵"
          },
          {
            "index": 5,
            "section": "Chorus",
            "original": "Stay with me until the dawn arrives",
            "translated": "留在我身边直到黎明降临",
            "nuance": "核心情绪诉求"
          },
          {
            "index": 6,
            "section": "Chorus",
            "original": "Every melody is coming back alive",
            "translated": "每一段旋律都重新苏醒",
            "nuance": "arrives / alive 尾音呼应"
          }
        ]
      },
      "emotion": {
        "dominant_mood": "静谧治愈 → 温柔期待",
        "mood_arc": "从汉江夜风的低能量漫步开始，过渡到英文副歌时情绪轻微上扬，带着迎接黎明的安心感。",
        "imagery": [
          "汉江水波",
          "夜空呼吸",
          "银色天幕",
          "黎明旋律"
        ],
        "themes": [
          "午夜漫步",
          "双语情绪切换",
          "等待黎明"
        ],
        "color_palette": [
          {
            "hex": "#0F172A",
            "name": "汉江夜蓝",
            "role": "江面背景色"
          },
          {
            "hex": "#64748B",
            "name": "银雾天灰",
            "role": "夜空过渡色"
          },
          {
            "hex": "#818CF8",
            "name": "柔和紫光",
            "role": "远处都市灯火"
          },
          {
            "hex": "#FBBF24",
            "name": "初晓暖金",
            "role": "Dawn 意象点缀"
          }
        ],
        "curve": [
          {
            "section": "Verse 1 (KO)",
            "tone": "安静沉浸",
            "intensity": 34,
            "valence": 5,
            "note": "韩语近景呼吸感"
          },
          {
            "section": "Verse 1 (EN)",
            "tone": "微光漫步",
            "intensity": 50,
            "valence": 25,
            "note": "切换英文铺陈期待"
          },
          {
            "section": "Chorus",
            "tone": "温暖苏醒",
            "intensity": 76,
            "valence": 62,
            "note": "arrives / alive 双元音推高"
          }
        ]
      },
      "rhyme_structure": {
        "form_summary": "Verse 1 (KO+EN) → Chorus (EN)",
        "rhyme_scheme_pattern": "AA / BB / CC",
        "cadence_notes": "韩语收尾辅音 ㄹ（들/결）形成自然押韵，英文段转向长双元音 /aɪ/，让双语衔接听感非常丝滑。",
        "rhyme_legend": [
          {
            "group": "A",
            "sound": "韩语收音 -ㄹ",
            "examples": [
              "들",
              "결"
            ]
          },
          {
            "group": "B",
            "sound": "/aɪ/ (sky/light)",
            "examples": [
              "sky",
              "light"
            ]
          },
          {
            "group": "C",
            "sound": "/aɪv/ (arrives/alive)",
            "examples": [
              "arrives",
              "alive"
            ]
          }
        ],
        "sections": [
          {
            "name": "Verse 1",
            "role": "双语氛围铺垫",
            "rhythm_note": "前两句柔和收音，后两句长元音舒展",
            "lines": [
              {
                "text": "한강 위로 번져가는 불빛들",
                "end_word": "들",
                "rhyme_group": "A",
                "syllables": 10
              },
              {
                "text": "조용해진 밤공기 속의 숨결",
                "end_word": "결",
                "rhyme_group": "A",
                "syllables": 10
              },
              {
                "text": "Walking slow beneath the silver sky",
                "end_word": "sky",
                "rhyme_group": "B",
                "syllables": 8
              },
              {
                "text": "Waiting for a softer morning light",
                "end_word": "light",
                "rhyme_group": "B",
                "syllables": 9
              }
            ]
          },
          {
            "name": "Chorus",
            "role": "情绪释放",
            "rhythm_note": "开口双元音适合真假声转换",
            "lines": [
              {
                "text": "Stay with me until the dawn arrives",
                "end_word": "arrives",
                "rhyme_group": "C",
                "syllables": 9
              },
              {
                "text": "Every melody is coming back alive",
                "end_word": "alive",
                "rhyme_group": "C",
                "syllables": 11
              }
            ]
          }
        ]
      },
      "inspiration": {
        "chord_progressions": [
          {
            "section": "Verse",
            "progression": "Fmaj7 – Em7 – Dm7 – Cmaj7",
            "key_bpm": "C Major · 78 BPM",
            "vibe": "慵懒韩系 R&B / Neo-Soul"
          },
          {
            "section": "Chorus",
            "progression": "Dm9 – G13 – Cmaj9 – A7alt",
            "key_bpm": "C Major · 78 BPM",
            "vibe": "丝滑爵士色彩解决"
          }
        ],
        "alternative_lines": [
          {
            "original": "Walking slow beneath the silver sky",
            "rewrite": "Drifting slow where river meets the sky",
            "style": "Poetic",
            "why": "把江面与天空连成一体，呼应开头的汉江。"
          }
        ],
        "similar_themes": [
          {
            "theme": "双语情绪分层",
            "description": "用母语描绘最私密的感官细节，用外语唱出最直白的副歌宣言。"
          }
        ],
        "creative_prompts": [
          "尝试在 Verse 2 里保持同样“2 句韩语 + 2 句英语”的对称结构。",
          "在 dawn arrives 之后加入一拍电钢琴颤音留白。"
        ]
      }
    }
  }
};
