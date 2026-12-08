#!/usr/bin/env python3
"""
Zero-dependency GitHub profile SVG builder & live telemetry updater.
Swiss-Grid Pixel Poster aesthetic ("Neo-Forest & Editorial Paper" edition):
- Crisp 0px architectural grid rules & hard-shadow portrait framing
- Custom 7x9 monumental pixel display typography & live 4-column hero KPIs
- Handcrafted 28x28 blinking pixel mascot + 4 custom 16x16 project emblems
- 4 original geometric weave headers & paired Light / Dark static SVGs
- Strict XML & GitHub Camo safety validation, zero third-party dependencies.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

USERNAME = "wmfan2002-cloud"
DISPLAY_NAME = "WM"
WORDMARK = "WM"
TIMEZONE_OFFSET = dt.timedelta(hours=8)  # Asia/Shanghai (UTC+8)
EXCLUDED_LANGS = {
    "HTML", "CSS", "SCSS", "Less", "Batchfile",
    "PowerShell", "Shell", "Dockerfile", "Makefile",
}

FONT_SANS = '"Inter Tight", -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", "PingFang SC", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif'
FONT_MONO = '"JetBrains Mono", "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace'

# Original "Neo-Forest Swiss Poster" dual palette
THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "bg": "#0D1014",
        "surface": "#13171F",
        "panel": "#151A22",
        "border": "#28313D",
        "borderSoft": "#1D242E",
        "shadow": "#050709",
        "ink": "#F3F5F7",
        "sub": "#AEB8C4",
        "muted": "#758293",
        "wordmarkShadow": "#0B4F3C",
        "accent": "#10B981",       # Emerald
        "accentBright": "#34D399", # Mint-Emerald for solid button
        "accentFg": "#07100D",
        "cyan": "#22D3EE",
        "lime": "#84CC16",
        "amber": "#F59E0B",
        "heroWeaveBg": "#08241D",
        "heroWeaveFg": "#12493A",
        "heroWeaveHi": "#1A6652",
        "avatarBg": "#11171D",
        "badgeBg": "#080A0D",
        "badgeFg": "#F3F5F7",
    },
    "light": {
        "bg": "#F8F7F3",           # Warm architectural drafting paper
        "surface": "#FFFFFF",
        "panel": "#F0EEE8",
        "border": "#1B2026",       # Crisp Swiss print ink border
        "borderSoft": "#DDD9CE",
        "shadow": "#1B2026",
        "ink": "#111418",
        "sub": "#3E4650",
        "muted": "#646E7A",
        "wordmarkShadow": "#BCE5D5",
        "accent": "#059669",
        "accentBright": "#059669",
        "accentFg": "#FFFFFF",
        "cyan": "#0891B2",
        "lime": "#4D7C0F",
        "amber": "#D97706",
        "heroWeaveBg": "#D8EFE6",
        "heroWeaveFg": "#A7DBC7",
        "heroWeaveHi": "#7BC9AE",
        "avatarBg": "#FFFFFF",
        "badgeBg": "#111418",
        "badgeFg": "#F8F7F3",
    },
}

LANG_SHORT = {
    "TypeScript": "TS",
    "JavaScript": "JS",
}

# 7x9 Bold Geometric Pixel Display Font (original sharper stroke cut)
GLYPHS_7X9: dict[str, list[str]] = {
    "F": [
        "1111111",
        "1111111",
        "1100000",
        "1111110",
        "1111110",
        "1100000",
        "1100000",
        "1100000",
        "1100000",
    ],
    "A": [
        "0011100",
        "0111110",
        "1100011",
        "1100011",
        "1111111",
        "1111111",
        "1100011",
        "1100011",
        "1100011",
    ],
    "N": [
        "1100011",
        "1110011",
        "1111011",
        "1111111",
        "1101111",
        "1100111",
        "1100011",
        "1100011",
        "1100011",
    ],
    "C": [
        "0111110",
        "1111111",
        "1100011",
        "1100000",
        "1100000",
        "1100000",
        "1100011",
        "1111111",
        "0111110",
    ],
    "H": [
        "1100011",
        "1100011",
        "1100011",
        "1111111",
        "1111111",
        "1100011",
        "1100011",
        "1100011",
        "1100011",
    ],
    "U": [
        "1100011",
        "1100011",
        "1100011",
        "1100011",
        "1100011",
        "1100011",
        "1100011",
        "1111111",
        "0111110",
    ],
    "S": [
        "0111110",
        "1111111",
        "1100011",
        "1111000",
        "0111110",
        "0001111",
        "1100011",
        "1111111",
        "0111110",
    ],
    "O": [
        "0111110",
        "1111111",
        "1100011",
        "1100011",
        "1100011",
        "1100011",
        "1100011",
        "1111111",
        "0111110",
    ],
    "G": [
        "0111110",
        "1111111",
        "1100011",
        "1100000",
        "1101111",
        "1101111",
        "1100011",
        "1111111",
        "0111110",
    ],
    "W": [
        "110000011",
        "110000011",
        "110000011",
        "110010011",
        "110111011",
        "110111011",
        "111101111",
        "111000111",
        "110000011",
    ],
    "M": [
        "110000011",
        "111000111",
        "111101111",
        "110111011",
        "110111011",
        "110010011",
        "110000011",
        "110000011",
        "110000011",
    ],
    "0": [
        "0111110",
        "1111111",
        "1100011",
        "1100111",
        "1101011",
        "1110011",
        "1100011",
        "1111111",
        "0111110",
    ],
    "1": [
        "0011100",
        "0111100",
        "1111100",
        "0011100",
        "0011100",
        "0011100",
        "0011100",
        "1111111",
        "1111111",
    ],
    "2": [
        "0111110",
        "1111111",
        "1100011",
        "0000111",
        "0011110",
        "0111000",
        "1110000",
        "1111111",
        "1111111",
    ],
    "3": [
        "0111110",
        "1111111",
        "1100011",
        "0001110",
        "0001110",
        "0000011",
        "1100011",
        "1111111",
        "0111110",
    ],
    "4": [
        "0001110",
        "0011110",
        "0110110",
        "1100110",
        "1111111",
        "1111111",
        "0000110",
        "0000110",
        "0000110",
    ],
    "5": [
        "1111111",
        "1111111",
        "1100000",
        "1111110",
        "1111111",
        "0000011",
        "1100011",
        "1111111",
        "0111110",
    ],
    "6": [
        "0111110",
        "1111111",
        "1100000",
        "1111110",
        "1111111",
        "1100011",
        "1100011",
        "1111111",
        "0111110",
    ],
    "7": [
        "1111111",
        "1111111",
        "0000111",
        "0001110",
        "0011100",
        "0011100",
        "0011100",
        "0011100",
        "0011100",
    ],
    "8": [
        "0111110",
        "1111111",
        "1100011",
        "0111110",
        "0111110",
        "1100011",
        "1100011",
        "1111111",
        "0111110",
    ],
    "9": [
        "0111110",
        "1111111",
        "1100011",
        "1111111",
        "0111111",
        "0000011",
        "1100011",
        "1111111",
        "0111110",
    ],
    "+": [
        "0000000",
        "0011000",
        "0011000",
        "1111110",
        "1111110",
        "0011000",
        "0011000",
        "0000000",
        "0000000",
    ],
    "%": [
        "1100011",
        "1100110",
        "0001100",
        "0011000",
        "0110000",
        "1100011",
        "1000011",
        "0000000",
        "0000000",
    ],
    "-": [
        "0000000",
        "0000000",
        "0000000",
        "1111100",
        "1111100",
        "0000000",
        "0000000",
        "0000000",
        "0000000",
    ],
    " ": [
        "000",
        "000",
        "000",
        "000",
        "000",
        "000",
        "000",
        "000",
        "000",
    ],
}

# Handcrafted 28x28 original pixel cyber-dev cat mascot with glowing emerald visor glasses
# Palette keys:
# '.' = transparent
# 'k' = obsidian outline (#0B1014)
# 'c' = dark slate coat (#222B36)
# 'm' = mid slate highlight (#384657)
# 'e' = inner ear emerald (#10B981)
# 'w' = cream white muzzle/chest (#F3F5F2)
# 's' = soft silver shade (#CBD5E1)
# 'g' = visor emerald glow (#34D399)
# 'y' = bright mint lens highlight (#A7F3D0)
# 'd' = dark lens glass (#0B2E26)
# 'p' = cute pink nose (#F472B6)
# 'h' = cyber hoodie pine (#0F766E)
# 'b' = hoodie bright trim (#2DD4BF)
AVATAR_OPEN_28 = [
    "............................",
    "......kk............kk......",
    ".....kcck..........kcck.....",
    "....kcecck........kcceck....",
    "....kcecck.kkkkkk.kcceck....",
    "...kceccckkcccccckkccceck...",
    "...kcccmccccccccccccmccck...",
    "...kccmmccccccccccccmmcck...",
    "...kcccccccccccccccccccck...",
    "..kcccccccccccccccccccccck..",
    "..kccckkkkkkkcckkkkkkkccck..",
    "..kcckgggggggkkgggggggkcck..",
    "..kcckgdyyddgkkgdyyddgkcck..",
    "..kcckgdygddgkkgdygddgkcck..",
    "..kcckgdddddgkkgdddddgkcck..",
    "..kcckgggggggkkgggggggkcck..",
    "..kccckkkkkkkwwkkkkkkkccck..",
    "...kccsssswwkppkwwsssscck...",
    "...kcccwwwwwwkkwwwwwwccck...",
    "....kcccwwwwkwwkwwwwccck....",
    ".....kcccsswwwwwwssscck.....",
    "......kkkkkkkkkkkkkkkk......",
    ".....khhhhhkbwwbkhhhhhk.....",
    "....khhhhhhkbwwbkhhhhhhk....",
    "....khhbhhhhkbbkhhhhbhhk....",
    "....khhbhhhhkggkhhhhbhhk....",
    "....kkkkkkkkkkkkkkkkkkkk....",
    "............................",
]

AVATAR_CLOSED_28 = [
    "............................",
    "......kk............kk......",
    ".....kcck..........kcck.....",
    "....kcecck........kcceck....",
    "....kcecck.kkkkkk.kcceck....",
    "...kceccckkcccccckkccceck...",
    "...kcccmccccccccccccmccck...",
    "...kccmmccccccccccccmmcck...",
    "...kcccccccccccccccccccck...",
    "..kcccccccccccccccccccccck..",
    "..kccckkkkkkkcckkkkkkkccck..",
    "..kcckgggggggkkgggggggkcck..",
    "..kcckgdddddgkkgdddddgkcck..",
    "..kcckgyyyyygkkgyyyyygkcck..",
    "..kcckgdddddgkkgdddddgkcck..",
    "..kcckgggggggkkgggggggkcck..",
    "..kccckkkkkkkwwkkkkkkkccck..",
    "...kccsssswwkppkwwsssscck...",
    "...kcccwwwwwwkkwwwwwwccck...",
    "....kcccwwwwkwwkwwwwccck....",
    ".....kcccsswwwwwwssscck.....",
    "......kkkkkkkkkkkkkkkk......",
    ".....khhhhhkbwwbkhhhhhk.....",
    "....khhhhhhkbwwbkhhhhhhk....",
    "....khhbhhhhkbbkhhhhbhhk....",
    "....khhbhhhhkggkhhhhbhhk....",
    "....kkkkkkkkkkkkkkkkkkkk....",
    "............................",
]

assert len(AVATAR_OPEN_28) == 28 and all(len(r) == 28 for r in AVATAR_OPEN_28)
assert len(AVATAR_CLOSED_28) == 28 and all(len(r) == 28 for r in AVATAR_CLOSED_28)

AVATAR_PALETTE = {
    "k": "#0A0E12",
    "c": "#242E3A",
    "m": "#3B4A5C",
    "e": "#10B981",
    "w": "#F4F6F4",
    "s": "#CBD5E1",
    "g": "#34D399",
    "y": "#CCFBF1",
    "d": "#0A2A24",
    "p": "#FB7185",
    "h": "#0F766E",
    "b": "#2DD4BF",
}

# 4 Handcrafted 16x16 Pixel Emblems for the 4 Project Cards
EMBLEM_PRISMLAB = [
    "................",
    "......eeee......",
    ".....eyyyye.....",
    ".....eyyyye.....",
    "......eeee......",
    ".....w....w.....",
    "....w......w....",
    "...w...ww...w...",
    "..w...wccw...w..",
    ".cccc.wccw.aaaa.",
    ".cyyc..ww..ayya.",
    ".cyyc......ayya.",
    ".ccccwwwwwwaaaa.",
    "................",
    "................",
    "................",
]

EMBLEM_OMNIMCP = [
    "................",
    "...cc......cc...",
    "..cccc....cccc..",
    "..cyyc....cyyc..",
    "..ccccwwwwcccc..",
    "..cc..wwww..cc..",
    "......eeee......",
    ".....eyyyye.....",
    ".....eyyyye.....",
    "......eeee......",
    "..cc..wwww..cc..",
    "..ccccwwwwcccc..",
    "..cyyc....cyyc..",
    "..cccc....cccc..",
    "...cc......cc...",
    "................",
]

EMBLEM_NAIWA = [
    "................",
    "................",
    "..llll....llll..",
    ".lwwwwl..lwwwwl.",
    ".lwkwwl..lwkwwl.",
    ".lwwwwllllwwwwl.",
    ".llllllllllllll.",
    "llggggggggggggll",
    "lggggggggggggggl",
    "lgppggggggggppgl",
    "lgggkkkkkkkkgggl",
    "llggggwwwwggggll",
    ".llllllllllllll.",
    "..ll........ll..",
    "................",
    "................",
]

EMBLEM_CHECKHUB = [
    "................",
    ".wwwwwwwwwwwwww.",
    ".waaaaaaaaaaaaw.",
    ".waaaaaaaaaaaaw.",
    ".w............w.",
    ".w..aaa....ee.w.",
    ".w..aaa...eee.w.",
    ".w.......eee..w.",
    ".w..ccc.eee...w.",
    ".w..ee.eee....w.",
    ".w..eeeee.....w.",
    ".w...eee......w.",
    ".w............w.",
    ".wwwwwwwwwwwwww.",
    "................",
    "................",
]

for _emblem in (EMBLEM_PRISMLAB, EMBLEM_OMNIMCP, EMBLEM_NAIWA, EMBLEM_CHECKHUB):
    assert len(_emblem) == 16 and all(len(r) == 16 for r in _emblem)

EMBLEM_PALETTE = {
    "w": "#F4F5F7",
    "k": "#0A0D10",
    "e": "#10B981",
    "y": "#A7F3D0",
    "c": "#22D3EE",
    "a": "#F59E0B",
    "l": "#84CC16",
    "g": "#4D7C0F",
    "p": "#FB7185",
}

PROJECTS = [
    {
        "slug": "prismlab",
        "repo": "PrismLab",
        "index_label": "(01) Multi-Agent Workbench",
        "title": "PrismLab",
        "right_link": "prismlab.wmxs.tech",
        "desc_en": "Local-first workbench orchestrating Claude Code, Codex,",
        "desc_zh": "OpenCode & 20+ coding agents · 本地多智能体协作工作台",
        "stack": "Rust · Tauri v2 · React",
        "pattern": "chevron",
        "emblem": EMBLEM_PRISMLAB,
        "colors": {
            "dark": ("#065F46", "#10B981", "#10B981"),
            "light": ("#059669", "#34D399", "#059669"),
        },
        "fallback_tag": "Active",
    },
    {
        "slug": "omnimcp",
        "repo": "omni-mcp",
        "index_label": "(02) Cross-Platform MCP Hub",
        "title": "omni-mcp",
        "right_link": "wmfan2002-cloud/omni-mcp",
        "desc_en": "Single-binary MCP hub & reverse WebSocket local gateway",
        "desc_zh": "with Streamable HTTP + OAuth 2.1 · 跨平台单文件网关",
        "stack": "Go · MCP · OAuth 2.1",
        "pattern": "circuit",
        "emblem": EMBLEM_OMNIMCP,
        "colors": {
            "dark": ("#155E75", "#22D3EE", "#22D3EE"),
            "light": ("#0891B2", "#67E8F9", "#0891B2"),
        },
        "fallback_tag": "Win/Linux/Mac",
    },
    {
        "slug": "naiwa",
        "repo": "naiwa-deleter",
        "index_label": "(03) Desktop Frog Companion",
        "title": "naiwa-deleter",
        "right_link": "wmfan2002-cloud/naiwa-deleter",
        "desc_en": "Right-click summon a desktop frog that walks over and",
        "desc_zh": "eats files safely to Trash · 右键召唤桌面奶蛙删除助手",
        "stack": "Python · Win / macOS",
        "pattern": "diamond",
        "emblem": EMBLEM_NAIWA,
        "colors": {
            "dark": ("#3F6212", "#84CC16", "#84CC16"),
            "light": ("#4D7C0F", "#A3E635", "#4D7C0F"),
        },
        "fallback_tag": "Portable",
    },
    {
        "slug": "checkhub",
        "repo": "checkhub",
        "index_label": "(04) NewAPI Check-in Hub",
        "title": "checkhub",
        "right_link": "wmfan2002-cloud/checkhub",
        "desc_en": "Multi-site NewAPI / Sub2API account balance dashboard",
        "desc_zh": "& automated daily check-in hub · 多站点余额与签到面板",
        "stack": "FastAPI · React · Vite",
        "pattern": "bars",
        "emblem": EMBLEM_CHECKHUB,
        "colors": {
            "dark": ("#92400E", "#F59E0B", "#F59E0B"),
            "light": ("#B45309", "#FBBF24", "#D97706"),
        },
        "fallback_tag": "Web UI",
    },
]


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def approx_mono_width(text: str, font_size: float) -> float:
    total = 0.0
    for ch in text:
        code = ord(ch)
        if code > 0x2E80 or ch in "★↗→":
            total += font_size * 0.98
        else:
            total += font_size * 0.565
    return total


def render_bitmap_path(
    grid: list[str],
    x0: float,
    y0: float,
    sx: float,
    sy: float,
    palette: dict[str, str],
) -> str:
    """Merge horizontal runs per color into compact <path> elements."""
    by_color: dict[str, list[str]] = {}
    for r_idx, row in enumerate(grid):
        c_idx = 0
        n = len(row)
        while c_idx < n:
            ch = row[c_idx]
            if ch == "." or ch not in palette:
                c_idx += 1
                continue
            start = c_idx
            while c_idx < n and row[c_idx] == ch:
                c_idx += 1
            run = c_idx - start
            rx = x0 + start * sx
            ry = y0 + r_idx * sy
            rw = run * sx
            by_color.setdefault(palette[ch], []).append(f"M{rx:.1f} {ry:.1f}h{rw:.1f}v{sy:.1f}h-{rw:.1f}z")
    parts = [f'<path fill="{col}" d="{"".join(cmds)}"/>' for col, cmds in by_color.items()]
    return "".join(parts)


def render_pixel_text_path(
    text: str,
    x0: float,
    y0: float,
    cell_w: float,
    cell_h: float,
    gap_cols: float = 1.6,
) -> tuple[str, float]:
    """Render uppercase pixel string using GLYPHS_7X9 into a single <path> d attribute and return (d, total_w)."""
    cmds: list[str] = []
    cur_x = x0
    upper = text.upper()
    for idx, ch in enumerate(upper):
        glyph = GLYPHS_7X9.get(ch, GLYPHS_7X9[" "])
        cols = len(glyph[0])
        for r_idx, row in enumerate(glyph):
            c = 0
            while c < cols:
                if row[c] != "1":
                    c += 1
                    continue
                start = c
                while c < cols and row[c] == "1":
                    c += 1
                run = c - start
                px = cur_x + start * cell_w
                py = y0 + r_idx * cell_h
                pw = run * cell_w
                cmds.append(f"M{px:.1f} {py:.1f}h{pw:.1f}v{cell_h:.1f}h-{pw:.1f}z")
        cur_x += cols * cell_w
        if idx < len(upper) - 1:
            cur_x += gap_cols * cell_w
    return "".join(cmds), (cur_x - x0)


def build_hero_weave(x0: int, y0: int, w: int, h: int, bg: str, fg: str, hi: str) -> str:
    """Original Swiss diamond-lattice & architectural grid weave."""
    tile = 6
    cols = (w + tile - 1) // tile
    rows = (h + tile - 1) // tile
    fg_cmds: list[str] = []
    hi_cmds: list[str] = []
    for r in range(rows):
        for c in range(cols):
            px = x0 + c * tile
            py = y0 + r * tile
            pw = min(tile, x0 + w - px)
            ph = min(tile, y0 + h - py)
            mr = r % 6
            mc = c % 6
            dist = abs(mr - 2.5) + abs(mc - 2.5)
            if 1.8 <= dist <= 2.6:
                fg_cmds.append(f"M{px} {py}h{pw}v{ph}h-{pw}z")
            elif (mr == 2 and mc == 2) or (mr == 3 and mc == 3):
                hi_cmds.append(f"M{px} {py}h{pw}v{ph}h-{pw}z")
    return (
        f'<g shape-rendering="crispEdges">'
        f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{bg}"/>'
        f'<path fill="{fg}" d="{"".join(fg_cmds)}"/>'
        f'<path fill="{hi}" d="{"".join(hi_cmds)}"/>'
        f'</g>'
    )


def build_card_pattern(pattern: str, x0: int, y0: int, w: int, h: int, bg: str, fg: str) -> str:
    """4 original crisp geometric header patterns (chevron, circuit, diamond, bars)."""
    tile = 6
    cols = (w + tile - 1) // tile
    rows = (h + tile - 1) // tile
    cmds: list[str] = []
    for r in range(rows):
        for c in range(cols):
            draw = False
            if pattern == "chevron":
                # Diagonal stepped chevron stripe weave
                wave = abs((c % 8) - 4)
                draw = ((r + wave) % 4) in (0, 1)
            elif pattern == "circuit":
                # Architectural circuit trace & via node pattern
                mr, mc = r % 6, c % 8
                draw = (mr == 1 and mc in (1, 2, 3, 4)) or (mc == 4 and mr in (1, 2, 3, 4)) or (mr == 4 and mc in (4, 5, 6)) or (mr == 2 and mc == 1)
            elif pattern == "diamond":
                # Stepped pixel diamond mosaic
                mr, mc = r % 6, c % 6
                draw = (abs(mr - 2.5) + abs(mc - 2.5)) <= 2.2
            else:
                # Bauhaus staggered offset bars
                mr, mc = r % 4, c % 8
                draw = (mr in (0, 1) and mc in (0, 1, 2, 3)) or (mr in (2, 3) and mc in (4, 5, 6, 7))
            if draw:
                px = x0 + c * tile
                py = y0 + r * tile
                pw = min(tile, x0 + w - px)
                ph = min(tile, y0 + h - py)
                cmds.append(f"M{px} {py}h{pw}v{ph}h-{pw}z")
    return (
        f'<g shape-rendering="crispEdges">'
        f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{bg}"/>'
        f'<path fill="{fg}" d="{"".join(cmds)}"/>'
        f'</g>'
    )


def http_get_text(url: str, headers: dict[str, str], timeout: int = 15) -> str:
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def http_get_json(url: str, token: str | None = None) -> Any:
    headers = {
        "User-Agent": f"{USERNAME}-profile-builder",
        "Accept": "application/vnd.github+json",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return json.loads(http_get_text(url, headers=headers))


def fetch_contributions_1y(username: str, token: str | None) -> int | None:
    if token:
        try:
            query = json.dumps({
                "query": """
                query($login: String!) {
                  user(login: $login) {
                    contributionsCollection {
                      contributionCalendar { totalContributions }
                    }
                  }
                }
                """,
                "variables": {"login": username},
            }).encode("utf-8")
            req = urllib.request.Request(
                "https://api.github.com/graphql",
                data=query,
                headers={
                    "User-Agent": f"{username}-profile-builder",
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                },
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            return int(payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"])
        except Exception as exc:
            print(f"[warn] GraphQL contributions query failed: {exc}", file=sys.stderr)

    try:
        raw_html = http_get_text(
            f"https://github.com/users/{username}/contributions",
            headers={"User-Agent": f"{username}-profile-builder"},
            timeout=15,
        )
        m = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", raw_html)
        if m:
            return int(m.group(1).replace(",", ""))
    except Exception as exc:
        print(f"[warn] Contributions HTML fallback failed: {exc}", file=sys.stderr)
    return None


def fetch_github_data(username: str, token: str | None) -> dict[str, Any]:
    now_utc8 = dt.datetime.now(dt.timezone.utc) + TIMEZONE_OFFSET
    data: dict[str, Any] = {
        "updated_label": now_utc8.strftime("%b %d"),
        "public_repos": 32,
        "original_repos": 11,
        "total_stars": 20,
        "contributions_1y": 202,
        "languages": [
            ("Rust", 40.6),
            ("TypeScript", 34.1),
            ("Python", 17.3),
            ("JavaScript", 4.3),
            ("Go", 3.5),
        ],
        "repo_stats": {
            "PrismLab": {"stars": 0, "forks": 0},
            "omni-mcp": {"stars": 1, "forks": 0},
            "naiwa-deleter": {"stars": 7, "forks": 2},
            "checkhub": {"stars": 1, "forks": 0},
        },
    }

    try:
        user = http_get_json(f"https://api.github.com/users/{username}", token)
        data["public_repos"] = int(user.get("public_repos", data["public_repos"]))
    except Exception as exc:
        print(f"[warn] Failed to fetch user profile: {exc}", file=sys.stderr)

    try:
        repos = http_get_json(f"https://api.github.com/users/{username}/repos?per_page=100&sort=updated", token)
        data["total_stars"] = sum(int(r.get("stargazers_count", 0)) for r in repos)
        orig_repos = [r for r in repos if not r.get("fork") and r.get("name") != username]
        data["original_repos"] = len(orig_repos)

        for r in repos:
            data["repo_stats"][r.get("name", "")] = {
                "stars": int(r.get("stargazers_count", 0)),
                "forks": int(r.get("forks_count", 0)),
            }

        lang_bytes: dict[str, int] = {}
        for r in orig_repos:
            lurl = r.get("languages_url")
            if not lurl:
                continue
            try:
                lmap = http_get_json(lurl, token)
                for lname, bcount in lmap.items():
                    if lname in EXCLUDED_LANGS:
                        continue
                    lang_bytes[lname] = lang_bytes.get(lname, 0) + int(bcount)
            except Exception:
                continue

        total_b = sum(lang_bytes.values())
        if total_b > 0:
            sorted_l = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)
            data["languages"] = [(k, round(v * 100.0 / total_b, 1)) for k, v in sorted_l[:5]]
    except Exception as exc:
        print(f"[warn] Failed to fetch repos/languages: {exc}", file=sys.stderr)

    contrib = fetch_contributions_1y(username, token)
    if contrib is not None:
        data["contributions_1y"] = contrib

    return data


def build_hero_svg(mode: str, stats: dict[str, Any]) -> str:
    t = THEMES[mode]
    mini_d, mini_w = render_pixel_text_path(WORDMARK, x0=20.0, y0=11.0, cell_w=1.6, cell_h=1.6, gap_cols=2.0)
    # Monumental 1:1 square-pixel WM monogram paired with Swiss vertical split lockup
    word_d, _ = render_pixel_text_path(WORDMARK, x0=24.0, y0=66.0, cell_w=10.2, cell_h=10.2, gap_cols=2.0)
    word_shadow_d, _ = render_pixel_text_path(WORDMARK, x0=27.5, y0=69.5, cell_w=10.2, cell_h=10.2, gap_cols=2.0)

    weave_markup = build_hero_weave(589, 37, 256, 193, t["heroWeaveBg"], t["heroWeaveFg"], t["heroWeaveHi"])
    avatar_open = render_bitmap_path(AVATAR_OPEN_28, x0=662, y0=69, sx=4.0, sy=4.0, palette=AVATAR_PALETTE)
    avatar_closed = render_bitmap_path(AVATAR_CLOSED_28, x0=662, y0=69, sx=4.0, sy=4.0, palette=AVATAR_PALETTE)

    # Bottom 4-column live KPIs
    langs = stats["languages"]
    top_lang_full = langs[0][0] if langs else "Rust"
    top_lang_pct = f"{round(langs[0][1])}%" if langs else "41%"
    rest_langs = [f"{LANG_SHORT.get(k, k)} {round(v)}%" for k, v in langs[1:4]]
    lang_summary_1 = f"{top_lang_full} Primary"
    lang_summary_2 = " · ".join(rest_langs) if rest_langs else "Systems & AI"

    kpis = [
        ("04", t["accent"], "Flagship Builds", "PrismLab · MCP · Apps"),
        (str(stats["public_repos"]), t["cyan"], "Public Repos", f'{stats["total_stars"]} ★ · {stats["original_repos"]} Original'),
        (str(stats["contributions_1y"]), t["lime"], "Contributions", f'Past 12M · {stats["updated_label"]}'),
        (top_lang_pct, t["amber"], lang_summary_1, lang_summary_2),
    ]

    col_w = 211.5
    kpi_parts: list[str] = []
    for idx, (num_str, dot_col, title_txt, sub_txt) in enumerate(kpis):
        x_start = idx * col_w
        if idx > 0:
            kpi_parts.append(f'<line x1="{x_start:.1f}" y1="230.5" x2="{x_start:.1f}" y2="293.5" stroke="{t["border"]}" stroke-width="1"/>')
        num_x = x_start + 16.0
        # Auto-fit 2-digit vs 3-digit/percent pixel numerals cleanly inside the left side of the 211px cell
        cw = 2.05 if len(num_str) >= 3 else 2.45
        ch = 2.55
        num_d, num_w = render_pixel_text_path(num_str, x0=num_x, y0=254.0, cell_w=cw, cell_h=ch, gap_cols=1.4)
        text_x = num_x + num_w + 11.0
        kpi_parts.append(
            f'<rect x="{num_x:.0f}" y="241" width="6" height="6" fill="{dot_col}" shape-rendering="crispEdges"/>'
            f'<path fill="{t["ink"]}" shape-rendering="crispEdges" d="{num_d}"/>'
            f'<text x="{text_x:.1f}" y="263" font-family="{esc(FONT_SANS)}" font-size="11.5" font-weight="700" fill="{t["ink"]}">{esc(title_txt)}</text>'
            f'<text x="{text_x:.1f}" y="277" font-family="{esc(FONT_SANS)}" font-size="10" fill="{t["muted"]}">{esc(sub_txt)}</text>'
        )

    prompt_plain = "Context Is All You Need · agents, MCP & desktop tools"
    prompt_txt = esc(prompt_plain)
    cursor_x = 36 + approx_mono_width(f"$ {prompt_plain}", 11.5) + 8.0

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="846" height="294" viewBox="0 0 846 294" role="img" aria-label="{esc(DISPLAY_NAME)} (@{esc(USERNAME)}) — Multi-Agent Workbenches, MCP Hubs &amp; Desktop Systems">
  <title>{esc(DISPLAY_NAME)} (@{esc(USERNAME)})</title>
  <style>
    @keyframes avatarBlinkOpen {{
      0%, 91%, 97%, 100% {{ opacity: 1; }}
      92%, 96% {{ opacity: 0; }}
    }}
    @keyframes avatarBlinkClosed {{
      0%, 91%, 97%, 100% {{ opacity: 0; }}
      92%, 96% {{ opacity: 1; }}
    }}
    @keyframes calmCursor {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0.15; }}
    }}
    .avatar-open {{ animation: avatarBlinkOpen 5.0s steps(1, end) infinite; }}
    .avatar-closed {{ opacity: 0; animation: avatarBlinkClosed 5.0s steps(1, end) infinite; }}
    .cursor {{ animation: calmCursor 1.3s steps(1, end) infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .avatar-open, .avatar-closed, .cursor {{ animation: none !important; }}
    }}
  </style>

  <!-- Crisp 0px Swiss Poster Base -->
  <rect x="0.5" y="0.5" width="845" height="293" fill="{t["bg"]}"/>

  <!-- Right Geometric Diamond-Lattice Field -->
  {weave_markup}

  <!-- Structural Swiss Grid Lines -->
  <rect x="0.5" y="0.5" width="845" height="293" fill="none" stroke="{t["border"]}" stroke-width="1"/>
  <line x1="0.5" y1="36.5" x2="845.5" y2="36.5" stroke="{t["border"]}" stroke-width="1"/>
  <line x1="588.5" y1="36.5" x2="588.5" y2="230.5" stroke="{t["border"]}" stroke-width="1"/>
  <line x1="0.5" y1="230.5" x2="845.5" y2="230.5" stroke="{t["border"]}" stroke-width="1"/>

  <!-- Top Masthead Bar -->
  <path fill="{t["ink"]}" shape-rendering="crispEdges" d="{mini_d}"/>
  <text x="{20 + mini_w + 12:.1f}" y="22.5" font-family="{esc(FONT_MONO)}" font-size="11" fill="{t["muted"]}">(@{esc(USERNAME)})</text>
  <text x="572" y="22.5" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="10.5" font-weight="600" fill="{t["sub"]}">(UTC+8 · local-first · AI systems)</text>

  <rect x="694.5" y="8.5" width="136" height="20" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="702" y="15" width="7" height="7" fill="{t["accent"]}" shape-rendering="crispEdges"/>
  <text x="715" y="22" font-family="{esc(FONT_MONO)}" font-size="10.2" font-weight="600" fill="{t["ink"]}">prismlab.wmxs.tech</text>

  <!-- Left Monumental WM Monogram + Swiss Typographic Lockup -->
  <path fill="{t["wordmarkShadow"]}" shape-rendering="crispEdges" d="{word_shadow_d}"/>
  <path fill="{t["ink"]}" shape-rendering="crispEdges" d="{word_d}"/>

  <line x1="248.5" y1="66" x2="248.5" y2="160" stroke="{t["border"]}" stroke-width="1"/>

  <rect x="266" y="69" width="7" height="7" fill="{t["accent"]}" shape-rendering="crispEdges"/>
  <text x="280" y="76" font-family="{esc(FONT_MONO)}" font-size="10.2" font-weight="600" letter-spacing="0.6" fill="{t["accent"]}">AI AGENTS · MCP · DESKTOP</text>
  <text x="266" y="103" font-family="{esc(FONT_SANS)}" font-size="18" font-weight="800" letter-spacing="-0.3" fill="{t["ink"]}">Multi-Agent Workbenches</text>
  <text x="266" y="124" font-family="{esc(FONT_SANS)}" font-size="16" font-weight="700" letter-spacing="-0.2" fill="{t["sub"]}">&amp; Cross-Platform Systems</text>
  <text x="266" y="144" font-family="{esc(FONT_MONO)}" font-size="11" fill="{t["muted"]}">Rust · TypeScript · Python · Go · Tauri</text>
  <text x="266" y="160" font-family="{esc(FONT_SANS)}" font-size="11.5" fill="{t["muted"]}">多智能体协作工具 · 底层系统与桌面工程</text>

  <!-- Crisp Terminal Prompt Bar -->
  <rect x="24.5" y="186.5" width="538" height="28" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="36" y="204.5" font-family="{esc(FONT_MONO)}" font-size="11.5" fill="{t["ink"]}"><tspan fill="{t["accent"]}" font-weight="700">$</tspan> {prompt_txt}</text>
  <rect class="cursor" x="{min(548.0, cursor_x):.1f}" y="194" width="7" height="13" fill="{t["accent"]}" shape-rendering="crispEdges"/>

  <!-- Right Framed Blinking Pixel Mascot Chamber (with Hard Offset Shadow) -->
  <rect x="651" y="62" width="142" height="142" fill="{t["shadow"]}" shape-rendering="crispEdges"/>
  <rect x="646.5" y="57.5" width="142" height="142" fill="{t["avatarBg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <g class="avatar-open"><g shape-rendering="crispEdges">{avatar_open}</g></g>
  <g class="avatar-closed"><g shape-rendering="crispEdges">{avatar_closed}</g></g>
  <text x="654" y="193" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{t["muted"]}">({esc(DISPLAY_NAME)})</text>
  <rect x="775" y="186" width="6" height="6" fill="{t["accent"]}" shape-rendering="crispEdges"/>

  <!-- Bottom 4-Column Live Metric Bar -->
  {"".join(kpi_parts)}
</svg>
'''


def build_button_svg(
    mode: str,
    prefix: str,
    label: str,
    primary: bool = False,
) -> str:
    t = THEMES[mode]
    if primary:
        full_text = f"{label} ↗"
        tw = approx_mono_width(full_text, 11.5)
        w = int(round(24 + tw + 14))
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="30" viewBox="0 0 {w} 30" role="img" aria-label="{esc(label)}">\n'
            f'  <rect x="0.5" y="0.5" width="{w - 1}" height="29" fill="{t["accentBright"]}" stroke="{t["border"]}" stroke-width="1"/>\n'
            f'  <rect x="11" y="12" width="6" height="6" fill="{t["accentFg"]}" shape-rendering="crispEdges"/>\n'
            f'  <text x="24" y="19" font-family="{esc(FONT_MONO)}" font-size="11.5" font-weight="700" fill="{t["accentFg"]}">{esc(label)} &#8599;</text>\n'
            f'</svg>\n'
        )
    pref_w = approx_mono_width(prefix, 11.2)
    lbl_w = approx_mono_width(label, 11.2)
    w = int(round(12 + pref_w + 8 + lbl_w + 30))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="30" viewBox="0 0 {w} 30" role="img" aria-label="{esc(prefix)} {esc(label)}">\n'
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="29" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>\n'
        f'  <text x="12" y="19" font-family="{esc(FONT_MONO)}" font-size="11.2" fill="{t["muted"]}">{esc(prefix)}</text>\n'
        f'  <text x="{12 + pref_w + 7:.1f}" y="19" font-family="{esc(FONT_MONO)}" font-size="11.2" font-weight="700" fill="{t["ink"]}">{esc(label)}</text>\n'
        f'  <text x="{w - 12}" y="19" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="11.2" fill="{t["muted"]}">&#8599;</text>\n'
        f'</svg>\n'
    )


def build_section_svg(mode: str, tag: str, title: str, right_note: str, dot_key: str) -> str:
    t = THEMES[mode]
    dot_col = t[dot_key]
    tag_w = approx_mono_width(tag, 11.5)
    title_x = round(15 + tag_w + 12)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="846" height="34" viewBox="0 0 846 34" role="img" aria-label="{esc(title)}">\n'
        f'  <line x1="0" y1="6.5" x2="846" y2="6.5" stroke="{t["border"]}" stroke-width="1"/>\n'
        f'  <rect x="0" y="17" width="7" height="7" fill="{dot_col}" stroke="{t["border"]}" stroke-width="0.8" shape-rendering="crispEdges"/>\n'
        f'  <text x="15" y="25" font-family="{esc(FONT_MONO)}" font-size="11.5" font-weight="600" fill="{t["muted"]}">{esc(tag)}</text>\n'
        f'  <text x="{title_x}" y="25" font-family="{esc(FONT_SANS)}" font-size="14" font-weight="700" fill="{t["ink"]}">{esc(title)}</text>\n'
        f'  <text x="846" y="25" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="11" fill="{t["muted"]}">{esc(right_note)}</text>\n'
        f'</svg>\n'
    )


def build_card_svg(proj: dict[str, Any], mode: str, stats: dict[str, Any]) -> str:
    t = THEMES[mode]
    bg_pat, fg_pat, dot_col = proj["colors"][mode]
    rinfo = stats.get("repo_stats", {}).get(proj["repo"], {})
    stars = int(rinfo.get("stars", 0))
    forks = int(rinfo.get("forks", 0))

    if stars > 0 and forks > 0:
        spec_tail = f"{stars} ★ · {forks} forks"
    elif stars > 0:
        spec_tail = f"{stars} ★ · {proj['fallback_tag']}"
    else:
        spec_tail = proj["fallback_tag"]
    spec_line = f"{proj['stack']}  ·  {spec_tail}"

    pill_text = proj["index_label"]
    pill_w = int(round(approx_mono_width(pill_text, 10.5) + 18))

    pattern_markup = build_card_pattern(proj["pattern"], 1, 1, 415, 52, bg_pat, fg_pat)
    # 16x16 emblem centered inside 42x42 black frame at (362, 6): 16*2.2 = 35.2 -> offset (365.4, 9.4)
    emblem_markup = render_bitmap_path(proj["emblem"], x0=365.4, y0=9.4, sx=2.2, sy=2.2, palette=EMBLEM_PALETTE)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="417" height="190" viewBox="0 0 417 190" role="img" aria-label="{esc(proj["title"])} — {esc(proj["index_label"])}">
  <title>{esc(proj["title"])} — {esc(proj["index_label"])}</title>
  <rect x="0.5" y="0.5" width="416" height="189" fill="{t["bg"]}"/>
  {pattern_markup}
  <line x1="0.5" y1="53.5" x2="416.5" y2="53.5" stroke="{t["border"]}" stroke-width="1"/>
  <line x1="18" y1="150.5" x2="399" y2="150.5" stroke="{t["borderSoft"]}" stroke-width="1"/>
  <rect x="0.5" y="0.5" width="416" height="189" fill="none" stroke="{t["border"]}" stroke-width="1"/>

  <!-- Top Left Index Pill -->
  <rect x="16" y="15" width="{pill_w}" height="22" fill="{t["badgeBg"]}"/>
  <text x="25" y="29.5" font-family="{esc(FONT_MONO)}" font-size="10.5" font-weight="600" fill="{t["badgeFg"]}">{esc(pill_text)}</text>

  <!-- Top Right Framed 16x16 Pixel Emblem -->
  <rect x="362" y="6" width="42" height="42" fill="#090B0E"/>
  <g shape-rendering="crispEdges">{emblem_markup}</g>

  <!-- Title & Link -->
  <text x="18" y="83" font-family="{esc(FONT_SANS)}" font-size="20" font-weight="800" letter-spacing="-0.4" fill="{t["ink"]}">{esc(proj["title"])}</text>
  <text x="399" y="81" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="10.6" font-weight="600" fill="{t["sub"]}">{esc(proj["right_link"])} &#8599;</text>

  <!-- Two-line Bilingual Copy -->
  <text x="18" y="109" font-family="{esc(FONT_SANS)}" font-size="12.2" fill="{t["sub"]}">{esc(proj["desc_en"])}</text>
  <text x="18" y="128" font-family="{esc(FONT_SANS)}" font-size="12" fill="{t["muted"]}">{esc(proj["desc_zh"])}</text>

  <!-- Bottom Spec Strip -->
  <rect x="18" y="165" width="6" height="6" fill="{dot_col}" stroke="{t["border"]}" stroke-width="0.6" shape-rendering="crispEdges"/>
  <text x="31" y="172" font-family="{esc(FONT_MONO)}" font-size="10.5" fill="{t["muted"]}">{esc(spec_line)}</text>
  <text x="399" y="172" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="12" font-weight="700" fill="{t["ink"]}">&#8594;</text>
</svg>
'''


def validate_svg(name: str, content: str) -> None:
    try:
        ET.fromstring(content)
    except ET.ParseError as exc:
        raise ValueError(f"XML parse error in {name}: {exc}") from exc

    lowered = content.lower()
    for forbidden in ("<script", "<foreignobject", "@import", "onload=", "onerror="):
        if forbidden in lowered:
            raise ValueError(f"Forbidden SVG construct '{forbidden}' found in {name}")
    if "<image" in lowered and ("http://" in lowered or "https://" in lowered):
        raise ValueError(f"External <image> URL forbidden in {name}")
    if "@keyframes" in lowered and "prefers-reduced-motion" not in lowered:
        raise ValueError(f"Animation in {name} missing prefers-reduced-motion media query")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Swiss-grid dual-theme GitHub profile SVGs.")
    parser.add_argument("--out", default="assets", help="Output directory for generated SVGs")
    parser.add_argument("--username", default=USERNAME, help="GitHub username")
    parser.add_argument("--offline", action="store_true", help="Skip GitHub API calls and use fallback values")
    args = parser.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if args.offline:
        stats = {
            "updated_label": (dt.datetime.now(dt.timezone.utc) + TIMEZONE_OFFSET).strftime("%b %d"),
            "public_repos": 32,
            "original_repos": 11,
            "total_stars": 20,
            "contributions_1y": 202,
            "languages": [("Rust", 40.6), ("TypeScript", 34.1), ("Python", 17.3), ("JavaScript", 4.3), ("Go", 3.5)],
            "repo_stats": {
                "PrismLab": {"stars": 0, "forks": 0},
                "omni-mcp": {"stars": 1, "forks": 0},
                "naiwa-deleter": {"stars": 7, "forks": 2},
                "checkhub": {"stars": 1, "forks": 0},
            },
        }
    else:
        stats = fetch_github_data(args.username, token)

    outputs: dict[str, str] = {}
    for mode in ("light", "dark"):
        outputs[f"hero-{mode}.svg"] = build_hero_svg(mode, stats)
        outputs[f"btn-prismlab-{mode}.svg"] = build_button_svg(mode, "", "prismlab.wmxs.tech", primary=True)
        outputs[f"btn-repos-{mode}.svg"] = build_button_svg(mode, "(repos)", f"{stats['public_repos']} public · {stats['total_stars']}★")
        outputs[f"btn-mail-{mode}.svg"] = build_button_svg(mode, "(mail)", "wmfan2002@gmail.com")
        outputs[f"sec-work-{mode}.svg"] = build_section_svg(mode, "(projects)", "Selected Work · 精选项目", "(04 flagship repos)", "accent")
        outputs[f"sec-activity-{mode}.svg"] = build_section_svg(mode, "(activity)", "Contribution Rhythm · 提交轨迹", "(auto-synced daily)", "cyan")
        for proj in PROJECTS:
            outputs[f"card-{proj['slug']}-{mode}.svg"] = build_card_svg(proj, mode, stats)

    # Remove stale SVGs from earlier layouts
    for existing in out_dir.glob("*.svg"):
        if existing.name not in outputs:
            existing.unlink()

    for fname, svg_text in outputs.items():
        validate_svg(fname, svg_text)
        (out_dir / fname).write_text(svg_text, encoding="utf-8", newline="\n")

    print(f"Generated & validated {len(outputs)} SVGs in {out_dir.resolve()}")
    print(
        f"Stats -> contributions={stats['contributions_1y']}, stars={stats['total_stars']}, "
        f"public_repos={stats['public_repos']}, orig_repos={stats['original_repos']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
