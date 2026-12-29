# -*- coding: utf-8 -*-
"""
IconForge 介面層

語言：English / 繁體中文
版面：自繪無邊框標題列 + 兩個頁籤（提示詞產生器 / 圖示產生器）
所有控制項統一自繪樣式，不依賴作業系統原生外觀。
"""

from __future__ import annotations

import csv
import io
import re
import json
import os
import sys
import time
import traceback
import urllib.request
from pathlib import Path

from PySide6.QtCore import (
    QEvent, QPointF, QRect, QRectF, QSettings, QStandardPaths, Qt, QTimer,
    QUrl, Signal,
)
from PySide6.QtGui import (
    QColor, QDesktopServices, QFont, QGuiApplication, QIcon, QImage,
    QPainter, QPainterPath, QPen, QPixmap,
)
from PySide6.QtWidgets import (
    QAbstractSpinBox, QApplication, QCheckBox, QComboBox, QDialog, QFileDialog,
    QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QMainWindow,
    QPlainTextEdit, QPushButton, QScrollArea, QSizePolicy, QSlider, QSpinBox,
    QSplitter, QTabWidget, QToolButton, QVBoxLayout, QWidget,
)

from PIL import Image, ImageDraw

import core

APP_NAME = "IconForge"
FONT_BASE_PX = 14
IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif", ".tif", ".tiff", ".ico"}

# ---------------------------------------------------------------- 文案
STRINGS = {
    "en": {
        "subtitle": "Monochrome glyph icon builder · Multi-resolution ICO · Auto grid slicing",
        "lang": "Language",
        "sec_source": "1 · Source",
        "sec_grid": "2 · Grid Slicing",
        "sec_process": "3 · Processing",
        "sec_output": "4 · Output",
        "pick_file": "Choose File",
        "pick_folder": "Choose Folder",
        "paste": "Paste",
        "paste_tip": "Paste an image or image URL from clipboard (Ctrl+V)",
        "url_placeholder": "Image URL, press Enter to load",
        "load": "Load",
        "hint_source": ("Recommended input: transparent PNG, or a single-color glyph on pure black / pure white.\n"
                        "For AI-generated art use: pure black background, pure white shape, no gradient, no shadow.\n"
                        "Full-color photos will be flattened into a white silhouette."),
        "rows": "Rows",
        "cols": "Cols",
        "inset": "Inset px",
        "inset_tip": "Pixels trimmed inward on each cell edge, to remove gaps or strokes between cells",
        "detect": "Auto-detect Grid",
        "detect_tip": "Analyse the image and find real cell boundaries, so uneven layouts still slice correctly",
        "tiles_count": "{n} icon(s) will be generated",
        "autobg": "Auto-remove background (sample edges)",
        "autobg_tip": "Estimate the background color from the four borders, then key it out to transparency",
        "tolerance": "Tolerance",
        "tolerance_tip": "How far a pixel may differ from the background and still be removed. Raise it if a dark halo remains",
        "ink": "Icon colour",
        "ink_tip": "Keep the original colours, or flatten every glyph into one ink colour",
        "ink_keep": "Keep original",
        "ink_white": "White",
        "ink_black": "Black",
        "ink_custom": "Custom",
        "ink_pick": "Pick a colour",
        "ink_picker_title": "Ink colour",
        "ink_hex": "Hex",
        "soften": "Soften edges (anti-alias)",
        "soften_tip": "Apply a light blur to the alpha channel to suppress jagged stair-steps on small sizes",
        "ratio": "Glyph ratio",
        "ratio_tip": "How much of the square canvas the glyph occupies. Around 70% leaves a 15% safe margin",
        "format": "Format",
        "fmt_ico": "ICO multi-resolution",
        "fmt_png": "PNG single",
        "sizes": "Sizes inside ICO",
        "outdir": "Output to",
        "browse": "Browse",
        "naming": "Filename parts (check to enable)",
        "part_dir": "Folder",
        "part_date": "Date",
        "part_src": "Source name",
        "part_prefix": "Prefix",
        "part_seq": "Index",
        "part_size": "Size",
        "part_prefix_dash": "Add - after prefix",
        "part_suffix_dash": "Add - before suffix",
        "generating": "Generating ... {pct}%",
        "done_label": "Done",
        "err_name_dup": ("{n} output file(s) would share the same name and overwrite"
                         " each other. Tick the Index part, or adjust the filename"
                         " parts, then try again."),
        "seq_start": "Start",
        "prefix_placeholder": "Prefix, e.g. app",
        "name_sample": "Example: {name}",
        "seq_continued": "Existing files detected; numbering continues from {b} (was {a})",
        "generate": "Generate Icons",
        "open_dir": "Open Folder",
        "open_dir_tip": "Reveal the output folder in File Explorer",
        "src_title": "SOURCE IMAGE",
        "out_title": "OUTPUT PREVIEW",
        "ph_preview": "Drop an image / Ctrl+V to paste / enter a URL",
        "ph_empty": "No output yet",
        "big_ph": "Select a tile below to preview it large",
        "status_ready": "Ready",
        "status_loaded": "Loaded {n} file(s)",
        "status_downloading": "Downloading…",
        "status_done": "Done · {n} icon(s) written",
        "status_fail": "Generation failed",
        "status_preview": "Preview updated",
        "err_no_image": "Load an image first.",
        "err_no_outdir": "Choose an output folder first.",
        "dlg_preview": "Icon preview",
        "grid_found": "Grid detected: {r} row(s) × {c} col(s)",
        "grid_fallback": "Grid not detected, falling back to even slicing",
        "clipboard_empty": "Clipboard has no image or image link.",
        "cannot_read": "Cannot read {name}: {err}",
        "download_fail": "Download failed: {err}",
        "gen_fail": "Generation failed: {err}",
        "loaded_one": "Loaded {n} file(s). Previewing the first one.",
        "done_msg": "{n} file(s) written to {path}",
        "clipboard_loaded": "Clipboard image loaded.",
        "url_loaded": "URL loaded: {url}",
        "out_count": "{n} preview(s)",
        "tab_prompt": "Prompt Builder",
        "tab_icon": "Icon Builder",
        "pb_style_sec": "1 · Visual style",
        "pb_type_sec": "2 · Output type",
        "pb_grid_sec": "3 · Cell count",
        "pb_desc_sec": "4 · Cell descriptions",
        "pb_style": "Style",
        "pb_weight": "Stroke",
        "pb_cap": "Line cap",
        "pb_corner": "Corners",
        "pb_color": "Color",
        "pb_color_hex": "Custom hex",
        "pb_bg": "Background",
        "pb_light": "Lighting",
        "pb_margin": "Safe margin",
        "pb_type": "Output",
        "pb_export": "Export",
        "pb_mode": "Assembly",
        "pb_rows": "Rows",
        "pb_cols": "Cols",
        "pb_paste": "Paste list",
        "pb_paste_tip": "Read the clipboard and fill one description per line, in order",
        "pb_build": "Build prompts",
        "pb_copy": "Copy",
        "pb_export_btn": "Export file",
        "pb_copy_tip": "Copy the focused pane (defaults to current language)",
        "pb_ph_desc": "Cell {n} object, e.g. search",
        "pb_result_title": "PROMPT OUTPUT",
        "pb_result_ph": "Descriptions in, prompts out",
        "pb_pane_en": "English",
        "pb_pane_local": "Current language",
        "pb_type_set": "Icon set (multi-cell, one style)",
        "pb_type_app": "Single app icon",
        "pb_type_text": "Prompt text only",
        "pb_mode_merged": "One merged prompt",
        "pb_mode_split": "One prompt per cell",
        "pb_need_desc": "Fill in at least one cell description.",
        "pb_copied": "Copied {n} prompt(s) to clipboard.",
        "pb_saved": "Exported to {path}",
        "pb_save_fail": "Export failed: {err}",
        "pb_pasted": "Filled {n} cell(s) from clipboard.",
        "win_min": "Minimise",
        "win_max": "Maximise",
        "win_restore": "Restore",
        "win_close": "Close",
        "theme_toggle": "Toggle light/dark mode",
        "dlg_ok": "OK",
        "hint_desc": "One short object name per cell; empty cells are skipped.",
    },
    "zh_Hant": {
        "subtitle": "單色極簡圖示產生器 · 多解析度 ICO · 自動網格切分",
        "lang": "語言",
        "sec_source": "1 · 來源",
        "sec_grid": "2 · 網格切分",
        "sec_process": "3 · 處理",
        "sec_output": "4 · 輸出",
        "pick_file": "選擇檔案",
        "pick_folder": "選擇資料夾",
        "paste": "貼上",
        "paste_tip": "從剪貼簿貼上圖片或圖片網址（Ctrl+V）",
        "url_placeholder": "圖片網址，按 Enter 載入",
        "load": "載入",
        "hint_source": ("建議輸入：透明背景 PNG，或純黑／純白底色的單色圖形。\n"
                        "AI 出圖建議：純黑背景 + 純白圖形，無漸層、無陰影。\n"
                        "照片類多色圖會被壓成純白剪影。"),
        "rows": "列數",
        "cols": "欄數",
        "inset": "內縮 px",
        "inset_tip": "每格四周向內裁掉的像素，用來去除格間留白或描邊",
        "detect": "自動偵測網格",
        "detect_tip": "分析圖片並找出真實分格邊界，版面不對齊也能正確切分",
        "tiles_count": "目前將產生 {n} 個圖示",
        "autobg": "自動去背（依四邊底色取樣）",
        "autobg_tip": "從圖片四邊估算底色，再據此轉為透明",
        "tolerance": "容差",
        "tolerance_tip": "像素與底色差異在此範圍內會被去除；若邊緣殘留暗邊可調高",
        "ink": "圖示顏色",
        "ink_tip": "保留原色，或把整組圖形壓成單一墨色",
        "ink_keep": "維持原色",
        "ink_white": "白色",
        "ink_black": "黑色",
        "ink_custom": "單色",
        "ink_pick": "選擇顏色",
        "ink_picker_title": "墨色",
        "ink_hex": "色值",
        "soften": "邊緣柔化（抗鋸齒）",
        "soften_tip": "對透明通道做輕微模糊，抑制小尺寸下的階梯狀鋸齒",
        "ratio": "圖形佔比",
        "ratio_tip": "圖形在方形畫布中的佔比，約 70% 可保留 15% 安全邊界",
        "format": "格式",
        "fmt_ico": "ICO 多解析度",
        "fmt_png": "PNG 單張",
        "sizes": "ICO 內含尺寸",
        "outdir": "輸出至",
        "browse": "瀏覽",
        "naming": "檔名組成（勾選啟用）",
        "part_dir": "資料夾",
        "part_date": "日期",
        "part_src": "來源檔名",
        "part_prefix": "前綴",
        "part_seq": "流水號",
        "part_size": "尺寸",
        "part_prefix_dash": "前綴後加上 -",
        "part_suffix_dash": "後綴前加上 -",
        "generating": "產生中 … {pct}%",
        "done_label": "完成",
        "err_name_dup": ("有 {n} 個輸出檔名重複，會互相覆蓋。"
                         "請勾選流水號，或調整檔名組成後再試。"),
        "seq_start": "起始",
        "prefix_placeholder": "前綴，例如 app",
        "name_sample": "範例：{name}",
        "seq_continued": "偵測到既有檔案，流水號自動從 {b} 接續（原設定 {a}）",
        "generate": "產生圖示",
        "open_dir": "開啟資料夾",
        "open_dir_tip": "在檔案總管中顯示輸出資料夾",
        "src_title": "來源圖",
        "out_title": "輸出預覽",
        "ph_preview": "拖入圖片 / Ctrl+V 貼上 / 輸入網址",
        "ph_empty": "尚無輸出",
        "big_ph": "點選下方任一格，即可在此放大檢視",
        "status_ready": "就緒",
        "status_loaded": "已載入 {n} 個檔案",
        "status_downloading": "下載中…",
        "status_done": "完成 · 已寫入 {n} 個圖示",
        "status_fail": "產生失敗",
        "status_preview": "預覽已更新",
        "err_no_image": "請先載入圖片。",
        "err_no_outdir": "請先選擇輸出資料夾。",
        "dlg_preview": "圖示預覽",
        "grid_found": "偵測到網格：{r} 列 × {c} 欄",
        "grid_fallback": "未偵測到網格，改用等分切分",
        "clipboard_empty": "剪貼簿沒有圖片或圖片連結。",
        "cannot_read": "無法讀取 {name}：{err}",
        "download_fail": "下載失敗：{err}",
        "gen_fail": "產生失敗：{err}",
        "loaded_one": "已載入 {n} 個檔案，先預覽第 1 個。",
        "done_msg": "已寫入 {n} 個檔案至 {path}",
        "clipboard_loaded": "已從剪貼簿載入圖片。",
        "url_loaded": "已載入網址：{url}",
        "out_count": "{n} 個預覽",
        "tab_prompt": "提示詞產生器",
        "tab_icon": "圖示產生器",
        "pb_style_sec": "1 · 風格設計",
        "pb_type_sec": "2 · 輸出類型",
        "pb_grid_sec": "3 · 輸出格數",
        "pb_desc_sec": "4 · 每格物件描述",
        "pb_style": "視覺風格",
        "pb_weight": "線條粗細",
        "pb_cap": "線條端點",
        "pb_corner": "圓角程度",
        "pb_color": "色彩",
        "pb_color_hex": "自訂色值",
        "pb_bg": "背景",
        "pb_light": "光影",
        "pb_margin": "安全留白",
        "pb_type": "輸出類型",
        "pb_export": "匯出格式",
        "pb_mode": "組裝方式",
        "pb_rows": "列數",
        "pb_cols": "欄數",
        "pb_paste": "批次貼上",
        "pb_paste_tip": "讀取剪貼簿，一行一個物件描述，依序填入各格",
        "pb_build": "產生提示詞",
        "pb_copy": "複製",
        "pb_export_btn": "匯出檔案",
        "pb_copy_tip": "複製目前焦點的窗格（預設為目前語言）",
        "pb_ph_desc": "第 {n} 格物件，例如：搜尋",
        "pb_result_title": "提示詞輸出",
        "pb_result_ph": "填入描述後產生提示詞",
        "pb_pane_en": "English",
        "pb_pane_local": "目前語言",
        "pb_type_set": "圖示集（多格同一風格）",
        "pb_type_app": "單一 App 圖示",
        "pb_type_text": "純提示詞文字",
        "pb_mode_merged": "合併成單一提示詞",
        "pb_mode_split": "每格獨立成條",
        "pb_need_desc": "請至少填寫一格物件描述。",
        "pb_copied": "已複製 {n} 條提示詞至剪貼簿。",
        "pb_saved": "已匯出至 {path}",
        "pb_save_fail": "匯出失敗：{err}",
        "pb_pasted": "已從剪貼簿填入 {n} 格。",
        "win_min": "最小化",
        "win_max": "最大化",
        "win_restore": "還原",
        "win_close": "關閉",
        "theme_toggle": "切換明暗模式",
        "dlg_ok": "確定",
        "hint_desc": "每格填一個簡短物件名稱，留空的格會自動略過。",
    },
}


# ---------------------------------------------------------------- 提示詞素材
PB_STYLE_ITEMS = [
    # (中文名, English name, key, English prompt, 中文提示詞)
    ("單色線性", "Monochrome line", "mono",
     "monochrome line icon with uniform stroke weight and clean geometric outlines",
     "單色線性圖示，線條粗細一致，輪廓為乾淨的幾何線條"),
    ("實心剪影", "Solid silhouette", "solid",
     "solid silhouette glyph with a fully filled shape and crisp edges",
     "實心剪影圖形，形狀完整填滿，邊緣俐落"),
    ("雙色調", "Duotone", "duo",
     "duotone icon using two flat colors with a clear silhouette",
     "雙色調圖示，以兩種平塗色彩構成，剪影清楚"),
    ("扁平彩色", "Flat color", "flat",
     "flat color icon with bold flat shapes and a limited vibrant palette",
     "扁平彩色圖示，色塊大膽平塗，用色精簡鮮明"),
    ("等角立體", "Isometric 3D", "iso",
     "isometric 3D icon with subtle volume and soft ambient shading",
     "等角立體圖示，具細微厚度與柔和環境光影"),
    ("玻璃擬態", "Glassmorphism", "glass",
     "glassmorphism icon with frosted translucent layers and a subtle rim highlight",
     "玻璃擬態圖示，磨砂半透明層次，邊緣帶細微高光"),
    ("手繪塗鴉", "Hand-drawn doodle", "doodle",
     "hand-drawn doodle style with slightly irregular marker strokes",
     "手繪塗鴉風格，筆觸略帶不規則的麥克筆感"),
    ("像素風", "Pixel art", "pixel",
     "pixel art icon with crisp square pixels and hard edges",
     "像素風圖示，方形像素清晰，邊緣硬朗"),
    ("擬物", "Skeuomorphic", "skeuo",
     "skeuomorphic icon with realistic material shading and fine highlights",
     "擬物圖示，材質寫實，帶細膩高光"),
    ("材質設計", "Material Design", "material",
     "Material Design icon on a 24px grid with 2px stroke and rounded joins",
     "材質設計圖示，24 像素網格、2 像素線寬、圓角接合"),
    ("流暢設計", "Fluent Design", "fluent",
     "Fluent Design icon with acrylic depth, subtle gradient and 4px corner radius",
     "流暢設計圖示，壓克力層次、細微漸層、4 像素圓角"),
    ("蘋果系統符號", "Apple SF Symbols", "sf",
     "Apple SF Symbols style with optical weight balance and variable stroke width",
     "蘋果系統符號風格，視覺重量平衡、線寬隨形變化"),
    ("微軟系統圖示", "Windows Segoe MDL2", "segoe",
     "Windows Segoe MDL2 Assets style, monoline 1.5px stroke with flat terminals",
     "微軟系統圖示風格，單線 1.5 像素、平頭端點"),
    ("字型圖示集", "Font Awesome", "fa",
     "Font Awesome solid style, bold filled glyph aligned to a 512px grid",
     "字型圖示集實心風格，粗壯實心字形、512 像素網格對齊"),
    ("框架圖示集", "Bootstrap Icons", "bootstrap",
     "Bootstrap Icons style on a 16px grid with 1px stroke and squared terminals",
     "框架圖示集風格，16 像素網格、1 像素線寬、方形端點"),
    ("表格圖示集", "Tabler Icons", "tabler",
     "Tabler Icons style on a 24px grid with 2px stroke and rounded caps",
     "表格圖示集風格，24 像素網格、2 像素線寬、圓頭端點"),
    ("清晰線性圖示", "Lucide Icons", "lucide",
     "Lucide icon style on a 24px grid with 2px stroke, rounded caps and joins",
     "清晰線性圖示風格，24 像素網格、2 像素線寬、圓頭圓角"),
    ("羽毛線性圖示", "Feather Icons", "feather",
     "Feather icon style on a 24px grid with 2px stroke and rounded caps",
     "羽毛線性圖示風格，24 像素網格、2 像素線寬、圓頭端點"),
    ("磷光圖示集", "Phosphor Icons", "phosphor",
     "Phosphor icon style on a 256px grid, regular weight with rounded terminals",
     "磷光圖示集風格，256 像素網格、標準字重、圓潤端點"),
    ("混音圖示集", "Remix Icon", "remix",
     "Remix Icon style on a 24px grid with 2px stroke and consistent optical size",
     "混音圖示集風格，24 像素網格、2 像素線寬、視覺尺寸一致"),
    ("英雄圖示集", "Heroicons", "hero",
     "Heroicons outline style on a 24px grid with 1.5px stroke and rounded joins",
     "英雄圖示集輪廓風格，24 像素網格、1.5 像素線寬、圓角接合"),
    ("材質符號", "Material Symbols", "msymbols",
     "Material Symbols style on a 24px grid with variable weight and filled variant",
     "材質符號風格，24 像素網格、可變字重、實心變體"),
    ("碳纖設計系統", "Carbon Design System", "carbon",
     "Carbon Design System icon on a 16px grid with 1px stroke and squared terminals",
     "碳纖設計系統圖示，16 像素網格、1 像素線寬、方形端點"),
    ("螞蟻設計圖示", "Ant Design Icons", "antd",
     "Ant Design icon style on a 1024px grid with 2px stroke and rounded caps",
     "螞蟻設計圖示風格，1024 像素網格、2 像素線寬、圓頭端點"),
    ("根基圖示集", "Radix Icons", "radix",
     "Radix Icons style on a 15px grid with 1px stroke and crisp pixel alignment",
     "根基圖示集風格，15 像素網格、1 像素線寬、像素對齊銳利"),
    ("章魚圖示集", "Octicons (GitHub)", "octicons",
     "GitHub Octicons style on a 16px grid with 1.5px stroke and rounded caps",
     "章魚圖示集風格，16 像素網格、1.5 像素線寬、圓頭端點"),
    ("輕墨圖示集", "Iconoir", "iconoir",
     "Iconoir style on a 24px grid with 1.5px stroke and rounded terminals",
     "輕墨圖示集風格，24 像素網格、1.5 像素線寬、圓潤端點"),
    ("伊娃圖示集", "Eva Icons", "eva",
     "Eva Icons style on a 24px grid with 2px stroke and rounded caps",
     "伊娃圖示集風格，24 像素網格、2 像素線寬、圓頭端點"),
    ("線性讚圖示集", "Line Awesome", "lineawesome",
     "Line Awesome style on a 32px grid with 2px stroke and rounded joins",
     "線性讚圖示集風格，32 像素網格、2 像素線寬、圓角接合"),
]

PB_WEIGHT_ITEMS = [
    ("細", "Thin", "thin stroke 1.5px", "細線條 1.5px"),
    ("中", "Medium", "medium stroke 2.5px", "中等線條 2.5px"),
    ("粗", "Bold", "bold stroke 4px", "粗線條 4px"),
]

PB_CAP_ITEMS = [
    ("平頭", "Butt", "butt line caps", "平頭端點"),
    ("圓頭", "Round", "round line caps", "圓頭端點"),
]

PB_CORNER_ITEMS = [
    ("直角", "Sharp", "sharp 90-degree corners", "直角轉角"),
    ("微圓", "Soft", "slightly rounded corners", "微圓轉角"),
    ("膠囊", "Pill", "fully rounded pill corners", "膠囊狀全圓角"),
]

PB_COLOR_ITEMS = [
    ("單色純白", "Pure white", "single pure white #FFFFFF ink", "單色純白 #FFFFFF"),
    ("單色深灰", "Dark gray", "single dark gray #2B2B2B ink", "單色深灰 #2B2B2B"),
    ("雙色", "Two-tone", "two flat colors", "雙色平塗"),
    ("全彩", "Full color", "full color palette", "全彩配色"),
    ("自訂色", "Custom", "", ""),
]

PB_BG_ITEMS = [
    ("透明", "Transparent", "transparent background", "透明背景"),
    ("純黑", "Black", "pure black background #000000", "純黑背景 #000000"),
    ("純白", "White", "pure white background #FFFFFF", "純白背景 #FFFFFF"),
    ("情境色底", "Context tint", "soft contextual background tint", "情境色背景"),
]

PB_LIGHT_ITEMS = [
    ("無漸層無陰影", "Flat", "no gradient, no drop shadow", "無漸層、無陰影"),
    ("輕陰影", "Soft shadow", "subtle soft drop shadow", "輕柔投影"),
    ("內發光", "Inner glow", "gentle inner glow", "柔和內發光"),
]


# ---------------------------------------------------------------- 樣式表
QSS_TEMPLATE = """
* { font-family: "Microsoft JhengHei UI", "Segoe UI", "Noto Sans CJK TC", "PingFang TC"; }
QWidget { color: __TEXT__; font-size: __FONT__px; }
QWidget#Shell, QWidget#TabBody { background: transparent; }

QFrame#TitleBar { background: transparent; }
QLabel#Title { font-size: __FONT_TITLE__px; font-weight: 700; color: __TITLE__; letter-spacing: 3px; }
QLabel#Sub { color: __SUB__; font-size: __FONT_SMALL__px; }
QLabel#Hint { color: __HINT__; font-size: __FONT_SMALL__px; }
QLabel#Value { color: __TITLE__; font-weight: 600; }
QLabel#PanelHead { color: __TITLE__; font-size: __FONT_MID__px; font-weight: 700; letter-spacing: 1px; }
QLabel#FieldLabel { color: __FIELD__; font-size: __FONT_SMALL__px; }

QFrame#Card { background: __CARD_BG__; border: 1px solid __CARD_BORDER__; border-radius: 10px; }

QPushButton {
    background: __BTN_BG__; border: 1px solid __BTN_BORDER__; border-radius: 6px;
    padding: 6px 14px; color: __TEXT__;
}
QPushButton:hover { background: __BTN_HOVER_BG__; border-color: __ACCENT__; color: __TITLE__; }
QPushButton:pressed { background: __BTN_PRESSED__; }
QPushButton:disabled { background: __BTN_DIS_BG__; color: __BTN_DIS_TEXT__; border-color: __BTN_DIS_BORDER__; }

QPushButton#Primary {
    background: __ACCENT__; color: __ACCENT_TEXT__; border: none; font-weight: 700;
    padding: 9px 18px; letter-spacing: 1px;
}
QPushButton#Primary:hover { background: __ACCENT_HOVER__; }
QPushButton#Primary:disabled {
    background: __BTN_DIS_BG__; color: __BTN_DIS_TEXT__; border: 1px solid __BTN_DIS_BORDER__;
}

QPushButton#OpenBtn {
    background: __BTN_BG__; color: __HINT__; border: 1px solid __BTN_BORDER__;
    padding: 9px 14px; font-weight: 600;
}
QPushButton#OpenBtn[ready="true"] {
    background: __OPEN_READY_BG__; color: __ACCENT__; border: 1px solid __ACCENT__;
}
QPushButton#OpenBtn[ready="true"]:hover { background: __OPEN_READY_HOVER__; }

QPushButton#Chip {
    background: __CHIP_BG__; border: 1px solid __BTN_BORDER__; border-radius: 6px;
    padding: 4px 10px; color: __CHIP_TEXT__; font-size: __FONT_SMALL__px;
}
QPushButton#Chip:hover { border-color: __ACCENT__; color: __TEXT__; }
QPushButton#Chip:checked {
    background: __CHIP_CHECKED_BG__; border-color: __ACCENT__; color: __ACCENT__; font-weight: 600;
}

QPushButton#WinBtn {
    background: transparent; border: none; border-radius: 0;
    color: __WIN_TEXT__; font-size: __FONT_MID__px; padding: 0px;
}
QPushButton#WinBtn:hover { background: __CARD_BORDER__; color: __TITLE__; }
QPushButton#WinClose {
    background: transparent; border: none; border-radius: 0;
    color: __WIN_TEXT__; font-size: __FONT_MID__px; padding: 0px;
}
QPushButton#WinClose:hover { background: __WIN_CLOSE__; color: __WHITE__; }

QToolButton#SecHead {
    background: transparent; border: none; color: __ACCENT__;
    font-size: __FONT_SMALL__px; font-weight: 700; letter-spacing: 1px;
    padding: 3px 0; text-align: left;
}
QToolButton#SecHead:hover { color: __ACCENT_HOVER__; }

QLineEdit, QSpinBox, QComboBox, QPlainTextEdit {
    background: __INPUT_BG__; border: 1px solid __BTN_BORDER__; border-radius: 6px;
    padding: 4px 8px; color: __TITLE__; selection-background-color: __ACCENT__;
    selection-color: __ACCENT_TEXT__;
}
QLineEdit:hover, QSpinBox:hover, QComboBox:hover { border-color: __INPUT_HOVER_BORDER__; }
QLineEdit:focus, QSpinBox:focus, QComboBox:focus, QPlainTextEdit:focus {
    border-color: __ACCENT__;
}
QLineEdit:disabled, QSpinBox:disabled, QComboBox:disabled {
    background: __INPUT_DIS_BG__; color: __INPUT_DIS_TEXT__; border-color: __BTN_DIS_BORDER__;
}

QComboBox::drop-down { border: none; width: 20px; }
QComboBox::down-arrow { image: url(__CHEV__); width: 10px; height: 10px; }
QComboBox QAbstractItemView {
    background: __CARD_BG__; border: 1px solid __BTN_BORDER__; border-radius: 6px;
    selection-background-color: __CHIP_CHECKED_BG__; selection-color: __ACCENT__;
    color: __TEXT__; outline: none; padding: 4px;
}

QSpinBox::up-button, QSpinBox::down-button {
    subcontrol-origin: border; width: 18px; background: __BTN_BG__; border: none;
}
QSpinBox::up-button { subcontrol-position: top right; border-top-right-radius: 5px;
    border-left: 1px solid __BTN_BORDER__; border-bottom: 1px solid __BTN_BORDER__; }
QSpinBox::down-button { subcontrol-position: bottom right; border-bottom-right-radius: 5px;
    border-left: 1px solid __BTN_BORDER__; }
QSpinBox::up-button:hover, QSpinBox::down-button:hover { background: __BTN_HOVER_BG__; }
QSpinBox::up-arrow { width: 0px; height: 0px; }
QSpinBox::down-arrow { width: 0px; height: 0px; }

QCheckBox { spacing: 7px; color: __CB_TEXT__; font-size: __FONT_SMALL__px; }
QCheckBox::indicator {
    width: 14px; height: 14px; border-radius: 4px;
    border: 1px solid __CB_BORDER__; background: __INPUT_BG__;
}
QCheckBox::indicator:hover { border-color: __ACCENT__; }
QCheckBox::indicator:checked {
    background: __ACCENT__; border-color: __ACCENT__; image: url(__CHECK__);
}

QSlider::groove:horizontal { height: 3px; background: __BTN_BORDER__; border-radius: 2px; }
QSlider::sub-page:horizontal { background: __ACCENT__; border-radius: 2px; }
QSlider::handle:horizontal {
    width: 12px; height: 12px; margin: -5px 0; border-radius: 6px; background: __TITLE__;
}
QSlider::handle:horizontal:hover { background: __WHITE__; }

QScrollArea { border: none; background: transparent; }
QScrollBar:vertical { background: transparent; width: 8px; margin: 0; }
QScrollBar::handle:vertical { background: __BTN_BORDER__; border-radius: 4px; min-height: 28px; }
QScrollBar::handle:vertical:hover { background: __ACCENT__; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }
QScrollBar:horizontal { background: transparent; height: 8px; margin: 0; }
QScrollBar::handle:horizontal { background: __BTN_BORDER__; border-radius: 4px; min-width: 28px; }

QTabWidget::pane {
    background: __WINDOW_BG__; border: 1px solid __CARD_BORDER__; border-radius: 10px; top: -1px;
}
QTabBar::tab {
    background: __CARD_BG__; color: __CHIP_TEXT__; border: 1px solid __CARD_BORDER__;
    border-bottom: none; border-top-left-radius: 8px; border-top-right-radius: 8px;
    padding: 7px 20px; margin-right: 4px; font-size: __FONT_SMALL__px;
}
QTabBar::tab:hover { color: __TEXT__; }
QTabBar::tab:selected { background: __WINDOW_BG__; color: __ACCENT__; font-weight: 600; }

QToolTip {
    background: __TOOLTIP_BG__; color: __TOOLTIP_TEXT__; border: 1px solid __ACCENT__;
    padding: 6px 8px; border-radius: 5px; font-size: __FONT_SMALL__px;
}
QSplitter::handle { background: transparent; }

QScrollArea, QScrollArea > QWidget > QWidget {
    background: transparent; border: none;
}
QAbstractScrollArea > QWidget#qt_scrollarea_viewport {
    background: transparent;
}
QDialog { background: transparent; }
QFrame#IconTile {
    background: __INPUT_BG__; border: 1px solid __CARD_BORDER__; border-radius: 7px;
}
QFrame#IconTile[selected="true"] {
    background: __CHIP_CHECKED_BG__; border: 1px solid __ACCENT__;
}
"""



# ---------------------------------------------------------------- 明暗主題
THEMES = {
    "dark": {
        "window_bg": "#0A0C0F", "window_border": "#1D2229",
        "text": "#C3CBD4", "title": "#E9EFF5", "sub": "#5D6773",
        "hint": "#6A7481", "field": "#9AA5B1",
        "card_bg": "#12151A", "card_border": "#1D2229",
        "btn_bg": "#191E25", "btn_border": "#262D36", "btn_text": "#C3CBD4",
        "btn_hover_bg": "#212832", "btn_hover_border": "#35E0C0",
        "btn_hover_text": "#E9EFF5", "btn_pressed": "#2A323C",
        "btn_dis_bg": "#12161B", "btn_dis_text": "#454E59",
        "btn_dis_border": "#1B2027",
        "accent": "#35E0C0", "accent_hover": "#4FEBD1", "accent_text": "#06110E",
        "open_bg": "#191E25", "open_text": "#6A7481",
        "open_ready_bg": "#123B35", "open_ready_text": "#35E0C0",
        "open_ready_hover": "#17524A",
        "chip_bg": "#14181E", "chip_border": "#262D36", "chip_text": "#7C8794",
        "chip_checked_bg": "#0F2E2A",
        "win_text": "#8A95A1", "win_hover_bg": "#1D2229", "win_close": "#B03A2E",
        "input_bg": "#0E1116", "input_border": "#262D36",
        "input_hover_border": "#33404D", "input_dis_bg": "#0B0E12",
        "input_dis_text": "#4A5460",
        "slider_groove": "#262D36", "slider_handle": "#E9EFF5",
        "slider_handle_hover": "#FFFFFF", "scroll_handle": "#262D36",
        "tab_bg": "#12151A", "tab_text": "#7C8794", "tab_border": "#1D2229",
        "tab_hover": "#C3CBD4", "tab_sel": "#35E0C0",
        "tooltip_bg": "#1A1F26", "tooltip_text": "#D7DEE6",
        "cb_border": "#303844", "cb_text": "#A9B3BE",
        "checker_a": "#14181E", "checker_b": "#1B2027",
        "white": "#FFFFFF",
    },
    "light": {
        "window_bg": "#F4F6F9", "window_border": "#D7DFE8",
        "text": "#2A3540", "title": "#111A22", "sub": "#6E7B88",
        "hint": "#77838F", "field": "#5B6773",
        "card_bg": "#FFFFFF", "card_border": "#DCE4ED",
        "btn_bg": "#EDF2F7", "btn_border": "#D0DAE4", "btn_text": "#2A3540",
        "btn_hover_bg": "#E1EAF2", "btn_hover_border": "#0FA98C",
        "btn_hover_text": "#111A22", "btn_pressed": "#D5E0EA",
        "btn_dis_bg": "#F0F3F7", "btn_dis_text": "#A8B2BD",
        "btn_dis_border": "#E2E8EF",
        "accent": "#0FA98C", "accent_hover": "#12BF9F", "accent_text": "#FFFFFF",
        "open_bg": "#EDF2F7", "open_text": "#6E7B88",
        "open_ready_bg": "#DDF4EE", "open_ready_text": "#0A8F76",
        "open_ready_hover": "#CDEFE7",
        "chip_bg": "#F3F6FA", "chip_border": "#D0DAE4", "chip_text": "#5B6773",
        "chip_checked_bg": "#DDF4EE",
        "win_text": "#5B6773", "win_hover_bg": "#E4EBF3", "win_close": "#D64541",
        "input_bg": "#FFFFFF", "input_border": "#C8D3DE",
        "input_hover_border": "#A9B7C5", "input_dis_bg": "#F1F4F7",
        "input_dis_text": "#A8B2BD",
        "slider_groove": "#DCE4EC", "slider_handle": "#0FA98C",
        "slider_handle_hover": "#0A8F76", "scroll_handle": "#C7D2DD",
        "tab_bg": "#EDF2F7", "tab_text": "#6E7B88", "tab_border": "#DCE4ED",
        "tab_hover": "#2A3540", "tab_sel": "#0A8F76",
        "tooltip_bg": "#1A1F26", "tooltip_text": "#FFFFFF",
        "cb_border": "#C2CEDB", "cb_text": "#46525E",
        "checker_a": "#F1F4F8", "checker_b": "#E3E9F0",
        "white": "#FFFFFF",
    },
}


def theme_colors(name: str) -> dict:
    return THEMES.get(name or "dark", THEMES["dark"])


def tc(key: str, fallback: str = "#000000") -> str:
    """自繪控件取色：以應用程式當前主題為準。"""
    app = QApplication.instance()
    name = app.property("theme") if app is not None else "dark"
    return theme_colors(name).get(key, fallback)


def readable_on(bg: QColor) -> QColor:
    """依底色亮度回傳可讀的前景色：淺底配深字，深底配淺字。"""
    if not isinstance(bg, QColor):
        bg = QColor(bg)
    lum = 0.299 * bg.redF() + 0.587 * bg.greenF() + 0.114 * bg.blueF()
    return QColor("#0A0E12") if lum > 0.58 else QColor("#F5F8FA")


def _ui_assets():
    """產生自繪圖示資源（勾選符號、下拉箭頭），避免使用系統原生素材。"""
    base = Path(QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.CacheLocation)) / "ui"
    base.mkdir(parents=True, exist_ok=True)
    check = base / "check.png"
    if not check.exists():
        im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        ImageDraw.Draw(im).line([(3, 8), (6, 12), (12, 4)],
                                fill=(6, 17, 14, 255), width=2, joint="curve")
        im.save(check)
    chev = base / "chevron.png"
    if not chev.exists():
        im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        ImageDraw.Draw(im).line([(4, 6), (8, 10), (12, 6)],
                                fill=(140, 150, 162, 255), width=2, joint="curve")
        im.save(chev)
    return check.as_posix(), chev.as_posix()


def build_qss(theme: str = "dark"):
    check, chev = _ui_assets()
    qss = QSS_TEMPLATE
    for key, val in theme_colors(theme).items():
        qss = qss.replace("__%s__" % key.upper(), val)
    return (qss
            .replace("__FONT_TITLE__", str(FONT_BASE_PX + 6))
            .replace("__FONT_SMALL__", str(FONT_BASE_PX - 1))
            .replace("__FONT_MID__", str(FONT_BASE_PX + 1))
            .replace("__FONT__", str(FONT_BASE_PX))
            .replace("__CHECK__", check)
            .replace("__CHEV__", chev))


def T(lang: str, key: str, **kw) -> str:
    s = STRINGS.get(lang, STRINGS["zh_Hant"]).get(key, key)
    return s.format(**kw) if kw else s


def _icon_path():
    """找出 app.ico：先找打包解壓目錄，再找程式所在目錄。"""
    candidates = []
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        candidates.append(Path(meipass) / "app.ico")
    candidates.append(Path(__file__).parent / "app.ico")
    if getattr(sys, "frozen", False):
        candidates.append(Path(sys.executable).parent / "app.ico")
    for c in candidates:
        if c.exists():
            return c
    return None


def pil_to_pixmap(im: Image.Image) -> QPixmap:
    im = im.convert("RGBA")
    data = im.tobytes("raw", "RGBA")
    qimg = QImage(data, im.width, im.height, QImage.Format.Format_RGBA8888)
    return QPixmap.fromImage(qimg.copy())


def qimage_to_pil(qimg: QImage) -> Image.Image:
    qimg = qimg.convertToFormat(QImage.Format.Format_RGBA8888)
    buf = qimg.constBits().tobytes()
    return Image.frombytes("RGBA", (qimg.width(), qimg.height()), buf)


def _paint_checker(p: QPainter, rect: QRect, cell: int = 10):
    p.fillRect(rect, QColor(tc("checker_a", "#14181E")))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(tc("checker_b", "#1B2027")))
    y = rect.top()
    row = 0
    while y < rect.bottom():
        x = rect.left() + (cell if row % 2 else 0)
        while x < rect.right():
            w = min(cell, rect.right() - x)
            h = min(cell, rect.bottom() - y)
            p.drawRect(QRect(x, y, w, h))
            x += cell * 2
        y += cell
        row += 1


# ---------------------------------------------------------------- 可摺疊分組
class Section(QWidget):
    """可摺疊分組，標題列點擊展開／收起。"""

    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self.head = QToolButton()
        self.head.setObjectName("SecHead")
        self.head.setText(title)
        self.head.setCheckable(True)
        self.head.setChecked(True)
        self.head.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.head.setArrowType(Qt.ArrowType.DownArrow)
        self.head.setCursor(Qt.CursorShape.PointingHandCursor)
        self.head.setSizePolicy(QSizePolicy.Policy.Expanding,
                                QSizePolicy.Policy.Fixed)
        self.head.clicked.connect(self._toggle)
        outer.addWidget(self.head)

        self.body = QWidget()
        self.body_layout = QVBoxLayout(self.body)
        self.body_layout.setContentsMargins(0, 6, 0, 2)
        self.body_layout.setSpacing(8)
        outer.addWidget(self.body)

    def _toggle(self):
        on = self.head.isChecked()
        self.body.setVisible(on)
        self.head.setArrowType(
            Qt.ArrowType.DownArrow if on else Qt.ArrowType.RightArrow)

    def add(self, w):
        self.body_layout.addWidget(w)
        return w

    def add_layout(self, lay):
        self.body_layout.addLayout(lay)
        return lay

    def set_title(self, t: str):
        self.head.setText(t)


# ---------------------------------------------------------------- 滾輪保護
class NoWheelComboBox(QComboBox):
    """未取得焦點時滾輪穿透到外層捲動，取得焦點後才調整選項。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def wheelEvent(self, e):
        if self.hasFocus():
            super().wheelEvent(e)
        else:
            e.ignore()


class NoWheelSpinBox(QSpinBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.PlusMinus)

    def wheelEvent(self, e):
        if self.hasFocus():
            super().wheelEvent(e)
        else:
            e.ignore()


class NoWheelSlider(QSlider):
    def __init__(self, orientation=Qt.Orientation.Horizontal, parent=None):
        super().__init__(orientation, parent)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def wheelEvent(self, e):
        if self.hasFocus():
            super().wheelEvent(e)
        else:
            e.ignore()


# ---------------------------------------------------------------- 來源預覽
class ImagePreview(QWidget):
    """棋盤格背景 + 置中影像 + 網格線（依真實切分邊界繪製）。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._pm: QPixmap | None = None
        self._cells_y: list = []
        self._cells_x: list = []
        self._src_w = 0
        self._src_h = 0
        self._placeholder = ""
        self.setMinimumSize(320, 240)
        self.setSizePolicy(QSizePolicy.Policy.Expanding,
                           QSizePolicy.Policy.Expanding)

    def set_image(self, pm, src_w=0, src_h=0):
        self._pm = pm
        self._src_w = src_w or (pm.width() if pm else 0)
        self._src_h = src_h or (pm.height() if pm else 0)
        self.update()

    def set_grid(self, cells_x, cells_y, rows=1, cols=1):
        cells_x = list(cells_x or [])
        cells_y = list(cells_y or [])
        if not cells_x and cols > 1 and self._src_w:
            step = self._src_w / cols
            cells_x = [(int(round(i * step)), int(round((i + 1) * step)))
                       for i in range(cols)]
        if not cells_y and rows > 1 and self._src_h:
            step = self._src_h / rows
            cells_y = [(int(round(i * step)), int(round((i + 1) * step)))
                       for i in range(rows)]
        self._cells_x = cells_x
        self._cells_y = cells_y
        self.update()

    def set_placeholder(self, text: str):
        self._placeholder = text
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        outer = self.rect().adjusted(1, 1, -1, -1)
        p.setPen(QPen(QColor(tc("btn_border", "#262D36")), 1))
        p.setBrush(QColor(tc("input_bg", "#0E1116")))
        p.drawRoundedRect(outer, 8, 8)

        inner = outer.adjusted(10, 10, -10, -10)
        _paint_checker(p, inner)

        if self._pm is None:
            p.setPen(QColor(tc("input_dis_text", "#4A5460")))
            f = QFont(self.font())
            f.setPointSize(9)
            p.setFont(f)
            p.drawText(inner, Qt.AlignmentFlag.AlignCenter, self._placeholder)
            return

        pm = self._pm.scaled(
            inner.size(), Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation)
        x0 = inner.x() + (inner.width() - pm.width()) // 2
        y0 = inner.y() + (inner.height() - pm.height()) // 2
        p.drawPixmap(x0, y0, pm)

        if not self._cells_x and not self._cells_y:
            return

        sx = pm.width() / self._src_w if self._src_w else 1
        sy = pm.height() / self._src_h if self._src_h else 1

        accent = QColor(tc("accent", "#35E0C0"))
        accent.setAlpha(140)
        p.setPen(QPen(accent, 1, Qt.PenStyle.DashLine))
        p.setBrush(Qt.BrushStyle.NoBrush)
        for a, b in self._cells_x:
            p.drawLine(x0 + round(a * sx), y0, x0 + round(a * sx),
                       y0 + pm.height())
            p.drawLine(x0 + round(b * sx), y0, x0 + round(b * sx),
                       y0 + pm.height())
        for a, b in self._cells_y:
            p.drawLine(x0, y0 + round(a * sy), x0 + pm.width(),
                       y0 + round(a * sy))
            p.drawLine(x0, y0 + round(b * sy), x0 + pm.width(),
                       y0 + round(b * sy))


# ---------------------------------------------------------------- 大圖預覽
class BigPreview(QWidget):
    """單格放大檢視，細框線 + 棋盤格底。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._pm: QPixmap | None = None
        self._placeholder = ""
        self._caption = ""
        self.setMinimumHeight(150)
        self.setSizePolicy(QSizePolicy.Policy.Expanding,
                           QSizePolicy.Policy.Expanding)

    def set_image(self, pm, caption: str = ""):
        self._pm = pm
        self._caption = caption
        self.update()

    def clear(self):
        self._pm = None
        self._caption = ""
        self.update()

    def set_placeholder(self, text: str):
        self._placeholder = text
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        outer = self.rect().adjusted(1, 1, -1, -1)
        p.setPen(QPen(QColor(tc("btn_border", "#262D36")), 1))
        p.setBrush(QColor(tc("input_bg", "#0E1116")))
        p.drawRoundedRect(outer, 8, 8)

        inner = outer.adjusted(12, 12, -12, -28)
        _paint_checker(p, inner, 8)

        if self._pm is None:
            p.setPen(QColor(tc("input_dis_text", "#4A5460")))
            f = QFont(self.font())
            f.setPointSize(9)
            p.setFont(f)
            p.drawText(inner, Qt.AlignmentFlag.AlignCenter, self._placeholder)
        else:
            pm = self._pm.scaled(
                inner.size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothPixmapTransform)
            p.drawPixmap(inner.x() + (inner.width() - pm.width()) // 2,
                         inner.y() + (inner.height() - pm.height()) // 2, pm)

        if self._caption:
            p.setPen(QColor(tc("hint", "#6A7481")))
            f = QFont(self.font())
            f.setPointSize(8)
            p.setFont(f)
            p.drawText(QRect(outer.left() + 12, outer.bottom() - 22,
                             outer.width() - 24, 18),
                       Qt.AlignmentFlag.AlignLeft |
                       Qt.AlignmentFlag.AlignVCenter,
                       self._caption)


# ---------------------------------------------------------------- 圖示瓦片
class IconTile(QFrame):
    clicked = Signal(int)
    opened = Signal(int)

    def __init__(self, index: int, pixmap: QPixmap, size: int = 76, parent=None):
        super().__init__(parent)
        self._index = index
        self._size = size
        self._selected = False
        self.setFixedSize(size, size + 14)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 0)
        lay.setSpacing(0)

        self.pic = QLabel()
        self.pic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.pic.setPixmap(pixmap.scaled(
            size - 10, size - 10, Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation))
        self.pic.setStyleSheet("border:none;")
        lay.addWidget(self.pic, 1)

        self.num = QLabel(f"{index:02d}")
        self.num.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.num.setStyleSheet("color:#5D6773; font-size:9px; border:none;")
        lay.addWidget(self.num, 0)
        self._apply_style()

    def _apply_style(self):
        self.setProperty("selected", "true" if self._selected else "false")
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()

    def set_selected(self, on: bool):
        self._selected = on
        self._apply_style()

    def update_content(self, index: int, pixmap: QPixmap):
        self._index = index
        self.pic.setPixmap(pixmap.scaled(
            self._size - 10, self._size - 10,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation))
        self.num.setText(f"{index:02d}")

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self._index)

    def mouseDoubleClickEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.opened.emit(self._index)


# ---------------------------------------------------------------- 彈窗
class PreviewDialog(QDialog):
    def __init__(self, pixmap: QPixmap, title: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setWindowFlags(Qt.WindowType.Dialog |
                            Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.resize(380, 430)
        self.setStyleSheet(parent.styleSheet() if parent else "")

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        card = QFrame()
        card.setObjectName("Card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(18, 18, 18, 14)

        pic = QLabel()
        pic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pic.setPixmap(pixmap.scaled(
            330, 330, Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation))
        pic.setStyleSheet("border:none;")
        lay.addWidget(pic, 1)

        btn = QPushButton("OK")
        btn.setObjectName("Primary")
        btn.clicked.connect(self.accept)
        lay.addWidget(btn)
        outer.addWidget(card)


class InfoDialog(QDialog):
    """自繪提示窗，取代系統原生訊息框。"""

    def __init__(self, title: str, text: str, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.Dialog |
                            Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.resize(380, 140)
        app = QApplication.instance()
        if app is not None:
            self.setStyleSheet(app.styleSheet())
        elif parent is not None:
            self.setStyleSheet(parent.styleSheet())

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        card = QFrame()
        card.setObjectName("Card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(20, 18, 20, 14)

        t = QLabel(title)
        t.setObjectName("PanelHead")
        t.setStyleSheet("border:none;")
        lay.addWidget(t)

        body = QLabel(text)
        body.setWordWrap(True)
        body.setStyleSheet("color:#9AA5B1; border:none;")
        lay.addWidget(body, 1)

        btn = QPushButton(T(
            getattr(parent, "lang", None)
            or getattr(getattr(parent, "host", None), "lang", "zh_Hant"),
            "dlg_ok") if parent is not None else "OK")
        btn.setObjectName("Primary")
        btn.clicked.connect(self.accept)
        lay.addWidget(btn)
        outer.addWidget(card)


class ColorCell(QPushButton):
    """色板中的單一色格，自繪以維持與其他控制項一致的外觀。"""

    def __init__(self, color: str, parent=None):
        super().__init__(parent)
        self._color = QColor(color)
        self.setFixedSize(26, 26)
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setToolTip(color.upper())

    def color(self) -> str:
        return self._color.name().upper()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        r = QRectF(self.rect()).adjusted(1.5, 1.5, -1.5, -1.5)
        if self.isChecked():
            p.setPen(QPen(QColor(tc("accent")), 2.0))
        else:
            p.setPen(QPen(QColor(tc("btn_border")), 1.0))
        p.setBrush(self._color)
        p.drawRoundedRect(r, 5.0, 5.0)


class ColorPanel(QDialog):
    """內建色板，取代系統原生色彩對話框，維持介面風格統一。"""

    PRESETS = [
        "#FFFFFF", "#E9EFF5", "#C3CBD4", "#8A95A1",
        "#5D6773", "#2B2B2B", "#111418", "#000000",
        "#35E0C0", "#0FA98C", "#0A8F76", "#3B82F6",
        "#6366F1", "#8B5CF6", "#EC4899", "#EF4444",
        "#F59E0B", "#EAB308", "#84CC16", "#22C55E",
    ]

    def __init__(self, color: str, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.Dialog |
                            Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        app = QApplication.instance()
        if app is not None:
            self.setStyleSheet(app.styleSheet())
        elif parent is not None:
            self.setStyleSheet(parent.styleSheet())
        self._color = QColor(color)
        if not self._color.isValid():
            self._color = QColor("#FFFFFF")

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        card = QFrame()
        card.setObjectName("Card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(10)

        head = QLabel(T(self.host_lang(parent), "ink_picker_title"))
        head.setObjectName("PanelHead")
        head.setStyleSheet("border:none;")
        lay.addWidget(head)

        grid = QGridLayout()
        grid.setSpacing(5)
        self.cells = []
        for i, c in enumerate(self.PRESETS):
            cell = ColorCell(c)
            cell.clicked.connect(lambda _=False, col=c: self.pick(col))
            grid.addWidget(cell, i // 8, i % 8)
            self.cells.append(cell)
        lay.addLayout(grid)

        row = QHBoxLayout()
        row.setSpacing(8)
        lbl = QLabel(T(self.host_lang(parent), "ink_hex"))
        lbl.setObjectName("FieldLabel")
        self.hex_edit = QLineEdit(self._color.name().upper())
        self.hex_edit.setMaxLength(9)
        self.hex_edit.textChanged.connect(self.on_hex)
        self.preview = QLabel()
        self.preview.setFixedSize(26, 26)
        self.btn_ok = QPushButton(T(self.host_lang(parent), "dlg_ok"))
        self.btn_ok.setObjectName("Primary")
        self.btn_ok.clicked.connect(self.accept)
        row.addWidget(lbl, 0)
        row.addWidget(self.hex_edit, 1)
        row.addWidget(self.preview, 0)
        row.addWidget(self.btn_ok, 0)
        lay.addLayout(row)
        outer.addWidget(card)
        self.setMinimumWidth(320)

        self.sync()

    @staticmethod
    def host_lang(parent) -> str:
        host = getattr(parent, "host", None)
        if host is not None:
            return getattr(host, "lang", "zh_Hant")
        return getattr(parent, "lang", "zh_Hant")

    def pick(self, color: str):
        self._color = QColor(color)
        self.hex_edit.blockSignals(True)
        self.hex_edit.setText(self._color.name().upper())
        self.hex_edit.blockSignals(False)
        self.sync()

    def on_hex(self, text: str):
        c = QColor(text.strip())
        if c.isValid():
            self._color = c
            self.sync()

    def sync(self):
        for cell in self.cells:
            cell.setChecked(cell.color() == self._color.name().upper())
        self.preview.setStyleSheet(
            "background:%s; border:1px solid %s; border-radius:5px;"
            % (self._color.name(), tc("btn_border")))

    def color(self) -> str:
        return self._color.name().upper()


class ColorSwatchButton(QPushButton):
    """顯示目前墨色的色塊鈕，點擊開啟內建色板。"""

    colorChanged = Signal(str)

    def __init__(self, color: str = "#FFFFFF", parent=None):
        super().__init__(parent)
        self._color = QColor(color)
        self.setFixedSize(88, 26)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.clicked.connect(self.open_panel)

    def color(self) -> str:
        return self._color.name().upper()

    def set_color(self, color: str):
        c = QColor(color)
        if c.isValid() and c.name().upper() != self._color.name().upper():
            self._color = c
            self.update()

    def open_panel(self):
        dlg = ColorPanel(self._color.name(), self.window())
        if dlg.exec():
            self.set_color(dlg.color())
            self.colorChanged.emit(self.color())

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        r = QRectF(self.rect()).adjusted(0.75, 0.75, -0.75, -0.75)
        p.setPen(QPen(QColor(tc("btn_border")), 1.0))
        p.setBrush(QColor(tc("input_bg")))
        p.drawRoundedRect(r, 6.0, 6.0)
        chip = r.adjusted(4.0, 4.0, -4.0, -4.0)
        chip.setWidth(chip.height())
        p.setPen(QPen(QColor(tc("card_border")), 1.0))
        p.setBrush(self._color)
        p.drawRoundedRect(chip, 4.0, 4.0)
        p.setPen(QColor(tc("text")))
        f = QFont(self.font())
        f.setPointSizeF(max(7.0, f.pointSizeF() - 1.0))
        p.setFont(f)
        txt = QRectF(chip.right() + 6.0, r.top(), r.right() - chip.right() - 8.0,
                     r.height())
        p.drawText(txt, Qt.AlignmentFlag.AlignVCenter |
                   Qt.AlignmentFlag.AlignLeft, self._color.name().upper())


class ProgressButton(QPushButton):
    """主操作按鈕：全程自繪，隨主題即時換色；生成期間只在底部疊一條進度條，
    按鈕文字與尺寸恆定，不會因狀態變化牽動版面。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._ratio = 0.0
        self._busy = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumSize(136, 36)
        self.setFixedHeight(36)
        self.setSizePolicy(QSizePolicy.Policy.Preferred,
                           QSizePolicy.Policy.Fixed)

    def begin_busy(self):
        self._busy = True
        self._ratio = 0.0
        self.update()

    def set_progress(self, ratio: float):
        self._ratio = max(0.0, min(1.0, float(ratio)))
        self.update()

    def end_busy(self):
        self._busy = False
        self._ratio = 0.0
        self.update()

    def enterEvent(self, e):
        self.update()
        super().enterEvent(e)

    def leaveEvent(self, e):
        self.update()
        super().leaveEvent(e)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        r = QRectF(self.rect()).adjusted(0.75, 0.75, -0.75, -0.75)
        radius = 6.0
        enabled = self.isEnabled()
        hover = self.underMouse() and enabled and not self._busy
        if self._busy:
            bg = QColor(tc("btn_bg"))
            border = QColor(tc("btn_border"))
            fg = readable_on(bg)
        elif not enabled:
            bg = QColor(tc("btn_dis_bg"))
            border = QColor(tc("btn_dis_border"))
            fg = readable_on(bg)
        else:
            bg = QColor(tc("accent_hover") if hover else tc("accent"))
            border = QColor(bg)
            fg = readable_on(bg)
        p.setPen(QPen(border, 1))
        p.setBrush(bg)
        p.drawRoundedRect(r, radius, radius)
        if self._busy and self._ratio > 0:
            path = QPainterPath()
            path.addRoundedRect(r, radius, radius)
            p.save()
            p.setClipPath(path)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(tc("accent")))
            p.drawRect(QRectF(r.left(), r.bottom() - 3.0,
                              r.width() * self._ratio, 3.0))
            p.restore()
        p.setPen(fg)
        f = QFont(self.font())
        f.setBold(True)
        p.setFont(f)
        p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.text())


class WinButton(QPushButton):
    """標題列控制鈕：以向量線條自繪圖示，縮小／放大／關閉風格一致。"""

    def __init__(self, kind: str, parent=None):
        super().__init__(parent)
        self._kind = kind
        self._dark = True
        self.setObjectName("WinClose" if kind == "close" else "WinBtn")
        self.setFixedSize(36, 30)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover, True)

    def set_kind(self, kind: str):
        if kind != self._kind:
            self._kind = kind
            self.update()

    def set_dark(self, dark: bool):
        dark = bool(dark)
        if dark != self._dark:
            self._dark = dark
            self.update()

    def enterEvent(self, e):
        self.update()
        super().enterEvent(e)

    def leaveEvent(self, e):
        self.update()
        super().leaveEvent(e)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        hover = self.underMouse()
        closing = self._kind == "close"
        if hover:
            if closing:
                bg = QColor("#C0392B")
            else:
                bg = QColor("#2A323C") if self._dark else QColor("#E4EBF3")
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(bg)
            p.drawRoundedRect(QRectF(self.rect()).adjusted(2, 2, -2, -2),
                              5.0, 5.0)

        if closing and hover:
            color = QColor("#FFFFFF")
        elif hover:
            color = QColor(tc("title"))
        else:
            color = QColor(tc("win_text"))

        pen = QPen(color)
        pen.setWidthF(1.35)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)

        c = self.rect().center()
        cx, cy = c.x() + 0.5, c.y() + 0.5
        s = 4.6
        kind = self._kind
        if kind == "min":
            p.drawLine(QPointF(cx - s, cy), QPointF(cx + s, cy))
        elif kind == "max":
            p.drawRect(QRectF(cx - s, cy - s, s * 2, s * 2))
        elif kind == "restore":
            p.drawRect(QRectF(cx - s + 2.2, cy - s - 1.6,
                              s * 2 - 3.6, s * 2 - 3.6))
            p.drawRect(QRectF(cx - s - 1.6, cy - s + 2.2,
                              s * 2 - 3.6, s * 2 - 3.6))
        elif kind == "close":
            d = s * 0.94
            p.drawLine(QPointF(cx - d, cy - d), QPointF(cx + d, cy + d))
            p.drawLine(QPointF(cx + d, cy - d), QPointF(cx - d, cy + d))
        elif kind == "theme":
            if self._dark:
                p.drawEllipse(QPointF(cx, cy), 2.5, 2.5)
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1),
                               (0.707, 0.707), (0.707, -0.707),
                               (-0.707, 0.707), (-0.707, -0.707)):
                    p.drawLine(QPointF(cx + dx * 4.0, cy + dy * 4.0),
                               QPointF(cx + dx * 5.4, cy + dy * 5.4))
            else:
                path = QPainterPath()
                path.addEllipse(QPointF(cx + 0.8, cy), 4.2, 4.2)
                cut = QPainterPath()
                cut.addEllipse(QPointF(cx + 3.1, cy - 1.5), 3.8, 3.8)
                p.drawPath(path.subtracted(cut))


class TitleBar(QFrame):
    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.setObjectName("TitleBar")
        self.setFixedHeight(46)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(14, 6, 6, 6)
        lay.setSpacing(10)

        self.logo = QLabel()
        self.logo.setFixedSize(20, 20)
        self.logo.setStyleSheet("border:none;")
        ico = _icon_path()
        if ico is not None:
            self.logo.setPixmap(QPixmap(str(ico)).scaled(
                18, 18, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation))
        lay.addWidget(self.logo)

        self.title = QLabel("ICON FORGE")
        self.title.setObjectName("Title")
        self.title.setStyleSheet("border:none;")
        lay.addWidget(self.title)

        self.sub = QLabel()
        self.sub.setObjectName("Sub")
        self.sub.setStyleSheet("border:none;")
        lay.addWidget(self.sub)

        lay.addStretch(1)

        self.lang_lbl = QLabel()
        self.lang_lbl.setObjectName("Hint")
        self.lang_lbl.setStyleSheet("border:none;")
        lay.addWidget(self.lang_lbl)

        self.lang_combo = NoWheelComboBox()
        self.lang_combo.addItem("繁體中文", "zh_Hant")
        self.lang_combo.addItem("English", "en")
        self.lang_combo.setFixedWidth(112)
        lay.addWidget(self.lang_combo)

        lay.addSpacing(6)
        self.btn_theme = WinButton("theme")
        self.btn_theme.setToolTip("")
        lay.addWidget(self.btn_theme)

        lay.addSpacing(4)
        self.btn_min = WinButton("min")
        self.btn_max = WinButton("max")
        self.btn_close = WinButton("close")
        for b in (self.btn_min, self.btn_max, self.btn_close):
            lay.addWidget(b)

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            wh = self.win.windowHandle()
            if wh is not None:
                wh.startSystemMove()

    def mouseDoubleClickEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.win.toggle_max()


# ---------------------------------------------------------------- 提示詞頁籤
class PromptTab(QWidget):
    """提示詞產生器：風格 → 輸出類型 → 格數 → 逐格物件 → 雙語組裝。"""

    def __init__(self, host, parent=None):
        super().__init__(parent)
        self.host = host
        self.desc_edits: list[QLineEdit] = []
        self._last_en: list[str] = []
        self._last_zh: list[str] = []
        self._build()

    # ---------------- 建構
    def _label(self, key):
        lb = QLabel()
        lb.setObjectName("FieldLabel")
        lb.setProperty("i18n", key)
        return lb

    def _combo(self, width=132):
        c = NoWheelComboBox()
        c.setFixedWidth(width)
        c.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        return c

    def _pair_grid(self):
        g = QGridLayout()
        g.setHorizontalSpacing(10)
        g.setVerticalSpacing(8)
        g.setColumnStretch(1, 1)
        g.setColumnStretch(3, 1)
        return g

    def _build(self):
        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 10, 0, 0)
        outer.setSpacing(12)

        left_scroll = QScrollArea()
        left_scroll.setWidgetResizable(True)
        left_scroll.setFixedWidth(408)
        left_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        panel = QWidget()
        pv = QVBoxLayout(panel)
        pv.setContentsMargins(0, 0, 6, 0)
        pv.setSpacing(10)

        # 1 風格設計
        self.sec_style = Section("1")
        g1 = self._pair_grid()
        self.lbl_style = self._label("pb_style")
        self.style_combo = self._combo()
        self.style_combo.view().setMinimumWidth(240)
        g1.addWidget(self.lbl_style, 0, 0)
        g1.addWidget(self.style_combo, 0, 1)
        self.lbl_weight = self._label("pb_weight")
        self.weight_combo = self._combo()
        g1.addWidget(self.lbl_weight, 0, 2)
        g1.addWidget(self.weight_combo, 0, 3)

        self.lbl_cap = self._label("pb_cap")
        self.cap_combo = self._combo()
        g1.addWidget(self.lbl_cap, 1, 0)
        g1.addWidget(self.cap_combo, 1, 1)
        self.lbl_corner = self._label("pb_corner")
        self.corner_combo = self._combo()
        g1.addWidget(self.lbl_corner, 1, 2)
        g1.addWidget(self.corner_combo, 1, 3)

        self.lbl_color = self._label("pb_color")
        self.color_combo = self._combo()
        g1.addWidget(self.lbl_color, 2, 0)
        g1.addWidget(self.color_combo, 2, 1)
        self.lbl_color_hex = self._label("pb_color_hex")
        self.color_edit = QLineEdit("#35E0C0")
        self.color_edit.setFixedWidth(92)
        self.color_edit.setMaxLength(9)
        g1.addWidget(self.lbl_color_hex, 2, 2)
        g1.addWidget(self.color_edit, 2, 3)

        self.lbl_bg = self._label("pb_bg")
        self.bg_combo = self._combo()
        g1.addWidget(self.lbl_bg, 3, 0)
        g1.addWidget(self.bg_combo, 3, 1)
        self.lbl_light = self._label("pb_light")
        self.light_combo = self._combo()
        g1.addWidget(self.lbl_light, 3, 2)
        g1.addWidget(self.light_combo, 3, 3)
        self.sec_style.add_layout(g1)

        mrow = QHBoxLayout()
        mrow.setSpacing(8)
        self.lbl_margin = self._label("pb_margin")
        self.margin_slider = NoWheelSlider()
        self.margin_slider.setRange(8, 30)
        self.margin_slider.setValue(15)
        self.margin_val = QLabel("15%")
        self.margin_val.setObjectName("Value")
        self.margin_val.setFixedWidth(36)
        mrow.addWidget(self.lbl_margin, 0)
        mrow.addWidget(self.margin_slider, 1)
        mrow.addWidget(self.margin_val, 0)
        self.sec_style.add_layout(mrow)
        self.margin_slider.valueChanged.connect(
            lambda v: self.margin_val.setText(f"{v}%"))
        self.color_combo.currentIndexChanged.connect(self._sync_color_edit)
        pv.addWidget(self.sec_style)

        # 2 輸出類型
        self.sec_type = Section("2")
        g2 = self._pair_grid()
        self.lbl_type = self._label("pb_type")
        self.type_combo = self._combo()
        g2.addWidget(self.lbl_type, 0, 0)
        g2.addWidget(self.type_combo, 0, 1)
        self.lbl_mode = self._label("pb_mode")
        self.mode_combo = self._combo()
        g2.addWidget(self.lbl_mode, 0, 2)
        g2.addWidget(self.mode_combo, 0, 3)
        self.lbl_export = self._label("pb_export")
        self.export_combo = self._combo()
        for label, data in [("TXT", "txt"), ("JSON", "json"), ("CSV", "csv")]:
            self.export_combo.addItem(label, data)
        g2.addWidget(self.lbl_export, 1, 0)
        g2.addWidget(self.export_combo, 1, 1)
        self.sec_type.add_layout(g2)
        pv.addWidget(self.sec_type)

        # 3 輸出格數
        self.sec_grid = Section("3")
        grow = QHBoxLayout()
        grow.setSpacing(6)
        self.preset_btns = {}
        for r, c in [(1, 1), (1, 2), (2, 2), (3, 3), (4, 4)]:
            b = QPushButton(f"{r}×{c}")
            b.setObjectName("Chip")
            b.setCheckable(True)
            b.setFixedHeight(26)
            b.clicked.connect(lambda _=False, r=r, c=c: self.apply_preset(r, c))
            self.preset_btns[(r, c)] = b
            grow.addWidget(b)
        grow.addStretch(1)
        self.sec_grid.add_layout(grow)

        g3 = self._pair_grid()
        self.lbl_rows = self._label("pb_rows")
        self.rows_spin = NoWheelSpinBox()
        self.rows_spin.setRange(1, 8)
        self.rows_spin.setValue(1)
        self.rows_spin.setFixedWidth(84)
        g3.addWidget(self.lbl_rows, 0, 0)
        g3.addWidget(self.rows_spin, 0, 1)
        self.lbl_cols = self._label("pb_cols")
        self.cols_spin = NoWheelSpinBox()
        self.cols_spin.setRange(1, 8)
        self.cols_spin.setValue(1)
        self.cols_spin.setFixedWidth(84)
        g3.addWidget(self.lbl_cols, 0, 2)
        g3.addWidget(self.cols_spin, 0, 3)
        self.sec_grid.add_layout(g3)
        self.rows_spin.valueChanged.connect(self._rebuild_desc)
        self.cols_spin.valueChanged.connect(self._rebuild_desc)
        self.rows_spin.valueChanged.connect(self.sync_presets)
        self.cols_spin.valueChanged.connect(self.sync_presets)
        pv.addWidget(self.sec_grid)
        pv.addStretch(1)
        left_scroll.setWidget(panel)
        outer.addWidget(left_scroll, 0)

        # 右：描述 + 輸出
        right = QVBoxLayout()
        right.setSpacing(10)

        desc_card = QFrame()
        desc_card.setObjectName("Card")
        dl = QVBoxLayout(desc_card)
        dl.setContentsMargins(12, 10, 12, 12)
        dl.setSpacing(8)

        dhead = QHBoxLayout()
        dhead.setSpacing(8)
        self.lbl_desc = QLabel()
        self.lbl_desc.setObjectName("PanelHead")
        self.lbl_desc.setStyleSheet("border:none;")
        dhead.addWidget(self.lbl_desc)
        self.lbl_desc_hint = QLabel()
        self.lbl_desc_hint.setObjectName("Hint")
        self.lbl_desc_hint.setStyleSheet("border:none;")
        dhead.addWidget(self.lbl_desc_hint)
        dhead.addStretch(1)
        self.btn_paste = QPushButton()
        self.btn_paste.clicked.connect(self.paste_list)
        dhead.addWidget(self.btn_paste)
        dl.addLayout(dhead)

        self.desc_scroll = QScrollArea()
        self.desc_scroll.setWidgetResizable(True)
        self.desc_scroll.setMinimumHeight(110)
        self.desc_host = QWidget()
        self.desc_layout = QVBoxLayout(self.desc_host)
        self.desc_layout.setContentsMargins(0, 0, 0, 0)
        self.desc_layout.setSpacing(6)
        self.desc_scroll.setWidget(self.desc_host)
        dl.addWidget(self.desc_scroll, 1)
        right.addWidget(desc_card, 2)

        out_card = QFrame()
        out_card.setObjectName("Card")
        ol = QVBoxLayout(out_card)
        ol.setContentsMargins(12, 10, 12, 12)
        ol.setSpacing(8)
        self.lbl_result = QLabel()
        self.lbl_result.setObjectName("PanelHead")
        self.lbl_result.setStyleSheet("border:none;")
        ol.addWidget(self.lbl_result)

        self.lbl_pane_en = QLabel()
        self.lbl_pane_en.setObjectName("Hint")
        self.lbl_pane_en.setStyleSheet("border:none;")
        ol.addWidget(self.lbl_pane_en)
        self.out_en = QPlainTextEdit()
        self.out_en.setReadOnly(True)
        ol.addWidget(self.out_en, 1)

        self.lbl_pane_local = QLabel()
        self.lbl_pane_local.setObjectName("Hint")
        self.lbl_pane_local.setStyleSheet("border:none;")
        ol.addWidget(self.lbl_pane_local)
        self.out_zh = QPlainTextEdit()
        self.out_zh.setReadOnly(True)
        ol.addWidget(self.out_zh, 1)
        right.addWidget(out_card, 3)

        bar = QHBoxLayout()
        bar.setSpacing(8)
        self.btn_build = QPushButton()
        self.btn_build.setObjectName("Primary")
        self.btn_build.clicked.connect(self.build_prompts)
        self.btn_copy = QPushButton()
        self.btn_copy.clicked.connect(self.copy_all)
        self.btn_save = QPushButton()
        self.btn_save.clicked.connect(self.save_file)
        bar.addWidget(self.btn_build, 1)
        bar.addWidget(self.btn_copy, 0)
        bar.addWidget(self.btn_save, 0)
        right.addLayout(bar)

        outer.addLayout(right, 1)
        self.retranslate()

    # ---------------- 語言
    def retranslate(self):
        L = self.host.lang
        self.sec_style.set_title(T(L, "pb_style_sec"))
        self.sec_type.set_title(T(L, "pb_type_sec"))
        self.sec_grid.set_title(T(L, "pb_grid_sec"))
        self.lbl_desc.setText(T(L, "pb_desc_sec"))
        self.lbl_desc_hint.setText(T(L, "hint_desc"))

        for lb in (self.lbl_style, self.lbl_weight, self.lbl_cap,
                   self.lbl_corner, self.lbl_color, self.lbl_color_hex,
                   self.lbl_bg, self.lbl_light, self.lbl_margin,
                   self.lbl_rows, self.lbl_cols):
            key = lb.property("i18n")
            if key:
                lb.setText(T(L, key))

        self.btn_paste.setText(T(L, "pb_paste"))
        self.btn_paste.setToolTip(T(L, "pb_paste_tip"))
        self.btn_build.setText(T(L, "pb_build"))
        self.btn_copy.setText(T(L, "pb_copy"))
        self.btn_copy.setToolTip(T(L, "pb_copy_tip"))
        self.btn_save.setText(T(L, "pb_export_btn"))
        self.lbl_result.setText(T(L, "pb_result_title"))
        self.lbl_pane_en.setText(T(L, "pb_pane_en"))
        self.lbl_pane_local.setText(T(L, "pb_pane_local"))
        self.out_en.setPlaceholderText(T(L, "pb_result_ph"))
        self.out_zh.setPlaceholderText(T(L, "pb_result_ph"))

        self._fill(self.style_combo,
                   [(zh if L == "zh_Hant" else en, key)
                    for zh, en, key, _, _ in PB_STYLE_ITEMS])
        self._fill(self.weight_combo,
                   [(zh if L == "zh_Hant" else en, zh)
                    for zh, en, _, _ in PB_WEIGHT_ITEMS])
        self._fill(self.cap_combo,
                   [(zh if L == "zh_Hant" else en, zh)
                    for zh, en, _, _ in PB_CAP_ITEMS])
        self._fill(self.corner_combo,
                   [(zh if L == "zh_Hant" else en, zh)
                    for zh, en, _, _ in PB_CORNER_ITEMS])
        self._fill(self.color_combo,
                   [(zh if L == "zh_Hant" else en, zh)
                    for zh, en, _, _ in PB_COLOR_ITEMS])
        self._fill(self.bg_combo,
                   [(zh if L == "zh_Hant" else en, zh)
                    for zh, en, _, _ in PB_BG_ITEMS])
        self._fill(self.light_combo,
                   [(zh if L == "zh_Hant" else en, zh)
                    for zh, en, _, _ in PB_LIGHT_ITEMS])
        self._fill(self.type_combo, [
            (T(L, "pb_type_set"), "set"),
            (T(L, "pb_type_app"), "app"),
            (T(L, "pb_type_text"), "text"),
        ])
        self._fill(self.mode_combo, [
            (T(L, "pb_mode_merged"), "merged"),
            (T(L, "pb_mode_split"), "split"),
        ])
        self._rebuild_desc()
        self.sync_presets()
        self._sync_color_edit()

    def _fill(self, combo, pairs):
        cur = combo.currentData()
        combo.blockSignals(True)
        combo.clear()
        for label, data in pairs:
            combo.addItem(label, data)
        if cur is not None:
            i = combo.findData(cur)
            if i >= 0:
                combo.setCurrentIndex(i)
        combo.blockSignals(False)

    def _sync_color_edit(self, _=None):
        self.color_edit.setEnabled(self.color_combo.currentData() == "自訂色")

    # ---------------- 格數
    def apply_preset(self, r, c):
        for w in (self.rows_spin, self.cols_spin):
            w.blockSignals(True)
        self.rows_spin.setValue(r)
        self.cols_spin.setValue(c)
        for w in (self.rows_spin, self.cols_spin):
            w.blockSignals(False)
        self._rebuild_desc()
        self.sync_presets()

    def sync_presets(self, _=None):
        r, c = self.rows_spin.value(), self.cols_spin.value()
        for (pr, pc), b in self.preset_btns.items():
            b.blockSignals(True)
            b.setChecked(pr == r and pc == c)
            b.blockSignals(False)

    def _rebuild_desc(self, _=None):
        if not hasattr(self, "desc_layout"):
            return
        old = [e.text() for e in self.desc_edits]
        while self.desc_layout.count():
            item = self.desc_layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
        self.desc_edits = []
        n = self.rows_spin.value() * self.cols_spin.value()
        L = self.host.lang
        for i in range(n):
            row = QWidget()
            h = QHBoxLayout(row)
            h.setContentsMargins(0, 0, 0, 0)
            h.setSpacing(8)
            num = QLabel(f"{i + 1:02d}")
            num.setObjectName("Value")
            num.setFixedWidth(22)
            ed = QLineEdit()
            ed.setPlaceholderText(T(L, "pb_ph_desc", n=f"{i + 1:02d}"))
            if i < len(old):
                ed.setText(old[i])
            h.addWidget(num)
            h.addWidget(ed, 1)
            self.desc_layout.addWidget(row)
            self.desc_edits.append(ed)
        self.desc_layout.addStretch(1)

    def paste_list(self):
        text = QGuiApplication.clipboard().text().strip()
        if not text:
            return
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        for i, ed in enumerate(self.desc_edits):
            if i < len(lines):
                ed.setText(lines[i])
        self.host.logln(T(self.host.lang, "pb_pasted",
                          n=min(len(lines), len(self.desc_edits))))

    # ---------------- 組裝
    def _frag(self, table, key, lang):
        for row in table:
            if len(row) >= 5:
                if row[2] == key:
                    return row[3] if lang == "en" else row[4]
            elif row[0] == key:
                return row[2] if lang == "en" else row[3]
        return ""

    def _color_frag(self, lang):
        if self.color_combo.currentData() == "自訂色":
            c = self.color_edit.text().strip() or "#35E0C0"
            return f"custom ink color {c}" if lang == "en" else f"自訂墨色 {c}"
        return self._frag(PB_COLOR_ITEMS, self.color_combo.currentData(), lang)

    def _shared(self, lang):
        m = self.margin_slider.value()
        bits = [
            self._frag(PB_STYLE_ITEMS, self.style_combo.currentData(), lang),
            self._frag(PB_WEIGHT_ITEMS, self.weight_combo.currentData(), lang),
            self._frag(PB_CAP_ITEMS, self.cap_combo.currentData(), lang),
            self._frag(PB_CORNER_ITEMS, self.corner_combo.currentData(), lang),
            self._color_frag(lang),
            self._frag(PB_BG_ITEMS, self.bg_combo.currentData(), lang),
            self._frag(PB_LIGHT_ITEMS, self.light_combo.currentData(), lang),
        ]
        bits = [b for b in bits if b]
        if lang == "en":
            bits += [f"centered glyph with {m}% safe margin",
                     "flat vector look, 1024x1024 canvas"]
            return (", ".join(bits) + "."
                    " Avoid: gradient, drop shadow, photo texture, text,"
                    " watermark, bevel, noise.")
        bits += [f"圖形居中，保留 {m}% 安全邊距", "扁平向量風格，1024×1024 畫布"]
        return "，".join(bits) + "。避免：漸層、投影、照片質感、文字、浮水印、斜角、雜訊。"

    def _descs(self):
        return [e.text().strip() for e in self.desc_edits]

    def build_prompts(self):
        descs = self._descs()
        idxs = [i for i, d in enumerate(descs) if d]
        if not idxs:
            InfoDialog("ICON FORGE", T(self.host.lang, "pb_need_desc"),
                       self).exec()
            self._last_en, self._last_zh = [], []
            self.out_en.setPlainText("")
            self.out_zh.setPlainText("")
            return

        kind = self.type_combo.currentData()
        merged = self.mode_combo.currentData() == "merged"
        shared_en, shared_zh = self._shared("en"), self._shared("zh")

        if kind == "app":
            d = descs[idxs[0]]
            en = [f"App icon: {d}, {shared_en} Rounded-square 1024x1024 canvas."]
            zh = [f"App 圖示：{d}，{shared_zh} 圓角方形 1024×1024 畫布。"]
        elif kind == "set" and merged:
            body_en = "; ".join(f"{i + 1:02d} {descs[i]}" for i in idxs)
            body_zh = "；".join(f"{i + 1:02d} {descs[i]}" for i in idxs)
            en = [f"A cohesive icon set of {len(idxs)} glyphs in one consistent"
                  f" style: {body_en}. {shared_en}"]
            zh = [f"一組共 {len(idxs)} 個圖示，採同一風格：{body_zh}。{shared_zh}"]
        else:
            en = [f"{i + 1:02d} {descs[i]}, {shared_en}" for i in idxs]
            zh = [f"{i + 1:02d} {descs[i]}，{shared_zh}" for i in idxs]

        self._last_en, self._last_zh = en, zh
        self.out_en.setPlainText("\n\n".join(en))
        self.out_zh.setPlainText("\n\n".join(zh))

    def copy_all(self):
        if not self._last_zh and not self._last_en:
            self.build_prompts()
        text = self.out_zh.toPlainText() or self.out_en.toPlainText()
        if not text:
            return
        QGuiApplication.clipboard().setText(text)
        n = len([x for x in text.split("\n\n") if x.strip()])
        self.host.logln(T(self.host.lang, "pb_copied", n=n))

    def save_file(self):
        if not self._last_zh and not self._last_en:
            self.build_prompts()
        if not self._last_en:
            return
        fmt = self.export_combo.currentData()
        filters = {"txt": "Text (*.txt)", "json": "JSON (*.json)",
                   "csv": "CSV (*.csv)"}
        path, _ = QFileDialog.getSaveFileName(
            self, T(self.host.lang, "pb_export_btn"),
            f"iconforge-prompts.{fmt}", filters[fmt],
            options=QFileDialog.Option.DontUseNativeDialog)
        if not path:
            return
        try:
            if fmt == "json":
                data = {
                    "style": {
                        "visual_style": self.style_combo.currentData(),
                        "stroke": self.weight_combo.currentData(),
                        "line_cap": self.cap_combo.currentData(),
                        "corners": self.corner_combo.currentData(),
                        "color": self._color_frag("en"),
                        "background": self.bg_combo.currentData(),
                        "lighting": self.light_combo.currentData(),
                        "safe_margin": self.margin_slider.value(),
                        "output_type": self.type_combo.currentData(),
                        "assembly": self.mode_combo.currentData(),
                    },
                    "prompts_en": self._last_en,
                    "prompts_local": self._last_zh,
                }
                Path(path).write_text(
                    json.dumps(data, ensure_ascii=False, indent=2),
                    encoding="utf-8")
            elif fmt == "csv":
                with open(path, "w", encoding="utf-8-sig", newline="") as f:
                    w = csv.writer(f)
                    w.writerow(["index", "prompt_en", "prompt_local"])
                    for i in range(max(len(self._last_en), len(self._last_zh))):
                        en = self._last_en[i] if i < len(self._last_en) else ""
                        zh = self._last_zh[i] if i < len(self._last_zh) else ""
                        w.writerow([i + 1, en, zh])
            else:
                body = (self.out_en.toPlainText()
                        + "\n\n"
                        + self.out_zh.toPlainText())
                Path(path).write_text(body.strip(), encoding="utf-8")
            self.host.logln(T(self.host.lang, "pb_saved", path=path))
        except Exception as ex:
            self.host.logln(T(self.host.lang, "pb_save_fail", err=ex))


# ---------------------------------------------------------------- 主視窗
class MainWindow(QMainWindow):
    EDGE = 6

    def __init__(self):
        super().__init__()
        self.setWindowTitle("ICON FORGE")
        self.setWindowFlags(Qt.WindowType.Window |
                            Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setMinimumSize(1040, 660)
        self.resize(1180, 840)
        self.setAcceptDrops(True)

        ico = _icon_path()
        if ico is not None:
            self.setWindowIcon(QIcon(str(ico)))

        self._settings = QSettings(
            str(self._ini_path()), QSettings.Format.IniFormat)
        self.lang = str(self._settings.value("lang", "zh_Hant"))
        if self.lang not in STRINGS:
            self.lang = "zh_Hant"
        self.theme = str(self._settings.value("theme", "dark"))
        if self.theme not in THEMES:
            self.theme = "dark"

        self.sources: list[Path] = []
        self.current: Image.Image | None = None
        self.row_cells: list = []
        self.col_cells: list = []
        self.tiles: list[Image.Image] = []
        self.tile_widgets: list[IconTile] = []
        self._slice_key = None
        self._raw_tiles: list[Image.Image] = []
        self.out_dir_last = ""
        self._last_sig = None
        self.sel_index = 0

        self._debounce = QTimer(self)
        self._debounce.setSingleShot(True)
        self._debounce.setInterval(160)
        self._debounce.timeout.connect(self.refresh_preview)

        self._build_ui()
        self._load_prefs()
        self._restore_geometry()
        self._retranslate()
        self.refresh_preview()
        self._apply_theme()

    # ---------------- 設定檔
    def _ini_path(self) -> Path:
        """設定檔一律放在使用者設定目錄，與程式所在位置無關。"""
        if sys.platform.startswith("win"):
            root = os.environ.get("APPDATA")
            base = (Path(root) if root
                    else Path.home() / "AppData" / "Roaming") / "IconForge"
        else:
            base = Path.home() / ".config" / "IconForge"
        return base / "IconForge.ini"

    # ---------------- 視窗位置
    def _restore_geometry(self):
        """還原上次關閉時的視窗位置與尺寸；若已不在任何螢幕範圍則忽略。"""
        raw = self._settings.value("window_geometry")
        if not raw:
            return
        try:
            x, y, w, h = [int(v) for v in str(raw).split(",")]
        except (TypeError, ValueError):
            return
        rect = QRect(x, y, w, h)
        if w < self.minimumWidth() or h < self.minimumHeight():
            return
        for screen in QGuiApplication.screens():
            if screen.availableGeometry().intersects(rect):
                self.setGeometry(rect)
                return

    def _store_geometry(self):
        """記住正常狀態下的位置與尺寸；最大化時記錄還原後的框。"""
        g = self.normalGeometry() if self.isMaximized() else self.geometry()
        self._settings.setValue(
            "window_geometry", f"{g.x()},{g.y()},{g.width()},{g.height()}")

    # ---------------- 視窗繪製
    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        r = self.rect().adjusted(1, 1, -1, -1)
        radius = 0 if self.isMaximized() else 12
        p.setPen(QPen(QColor(tc("window_border", "#1D2229")), 1))
        p.setBrush(QColor(tc("window_bg", "#0A0C0F")))
        if radius:
            p.drawRoundedRect(r, radius, radius)
        else:
            p.drawRect(r)

    def edges_at(self, pos):
        edges = Qt.Edge(0)
        if pos.x() <= self.EDGE:
            edges |= Qt.Edge.LeftEdge
        if pos.x() >= self.width() - self.EDGE:
            edges |= Qt.Edge.RightEdge
        if pos.y() <= self.EDGE:
            edges |= Qt.Edge.TopEdge
        if pos.y() >= self.height() - self.EDGE:
            edges |= Qt.Edge.BottomEdge
        return edges

    @staticmethod
    def cursor_for(edges):
        left = bool(edges & Qt.Edge.LeftEdge)
        right = bool(edges & Qt.Edge.RightEdge)
        top = bool(edges & Qt.Edge.TopEdge)
        bottom = bool(edges & Qt.Edge.BottomEdge)
        if (left and top) or (right and bottom):
            return Qt.CursorShape.SizeFDiagCursor
        if (right and top) or (left and bottom):
            return Qt.CursorShape.SizeBDiagCursor
        if left or right:
            return Qt.CursorShape.SizeHorCursor
        if top or bottom:
            return Qt.CursorShape.SizeVerCursor
        return Qt.CursorShape.ArrowCursor

    def toggle_max(self):
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()
        if hasattr(self, "titlebar"):
            self.titlebar.btn_max.set_kind(
                "restore" if self.isMaximized() else "max")
        self.update()

    def toggle_theme(self):
        self.theme = "light" if self.theme == "dark" else "dark"
        self._apply_theme()
        self._settings.setValue("theme", self.theme)
        self._settings.sync()

    def _apply_theme(self):
        app = QApplication.instance()
        if app is not None:
            app.setProperty("theme", self.theme)
            app.setStyleSheet(build_qss(self.theme))
        if hasattr(self, "titlebar"):
            self.titlebar.btn_theme.set_dark(self.theme == "dark")
            self.titlebar.btn_theme.setToolTip(T(self.lang, "theme_toggle"))
            self.titlebar.btn_max.set_kind(
                "restore" if self.isMaximized() else "max")
        if hasattr(self, "btn_go"):
            self.btn_go.update()
        for tile in getattr(self, "tile_widgets", []):
            tile._apply_style()

    def changeEvent(self, e):
        if e.type() == QEvent.Type.WindowStateChange:
            self.update()
        super().changeEvent(e)

    # ---------------- UI
    def _build_ui(self):
        shell = QWidget()
        shell.setObjectName("Shell")
        self.setCentralWidget(shell)
        v = QVBoxLayout(shell)
        v.setContentsMargins(10, 8, 10, 10)
        v.setSpacing(8)

        self.titlebar = TitleBar(self)
        v.addWidget(self.titlebar)
        self.titlebar.lang_combo.currentIndexChanged.connect(
            self.on_lang_changed)
        self.titlebar.btn_min.clicked.connect(self.showMinimized)
        self.titlebar.btn_max.clicked.connect(self.toggle_max)
        self.titlebar.btn_close.clicked.connect(self.close)
        self.titlebar.btn_theme.clicked.connect(self.toggle_theme)

        self.tabs = QTabWidget()
        v.addWidget(self.tabs, 1)

        # 頁籤一：提示詞產生器
        self.prompt_tab = PromptTab(self)
        self.tabs.addTab(self.prompt_tab, "")

        # 頁籤二：圖示產生器
        icon_page = QWidget()
        icon_page.setObjectName("TabBody")
        icon_lay = QVBoxLayout(icon_page)
        icon_lay.setContentsMargins(0, 10, 0, 0)
        icon_lay.setSpacing(10)

        body = QHBoxLayout()
        body.setSpacing(12)

        # 左：來源 + 輸出
        split = QSplitter(Qt.Orientation.Vertical)
        split.setChildrenCollapsible(False)
        split.setHandleWidth(8)

        src_card = QFrame()
        src_card.setObjectName("Card")
        sl = QVBoxLayout(src_card)
        sl.setContentsMargins(12, 10, 12, 12)
        sl.setSpacing(8)
        srow = QHBoxLayout()
        srow.setSpacing(8)
        self.lbl_src_title = QLabel()
        self.lbl_src_title.setObjectName("PanelHead")
        self.lbl_src_title.setStyleSheet("border:none;")
        self.lbl_src_info = QLabel("")
        self.lbl_src_info.setObjectName("Hint")
        self.lbl_src_info.setStyleSheet("border:none;")
        self.lbl_src_info.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        srow.addWidget(self.lbl_src_title)
        srow.addStretch(1)
        srow.addWidget(self.lbl_src_info)
        sl.addLayout(srow)
        self.preview = ImagePreview()
        sl.addWidget(self.preview, 1)
        split.addWidget(src_card)

        out_card = QFrame()
        out_card.setObjectName("Card")
        ol = QVBoxLayout(out_card)
        ol.setContentsMargins(12, 10, 12, 12)
        ol.setSpacing(8)
        orow = QHBoxLayout()
        orow.setSpacing(8)
        self.lbl_out_title = QLabel()
        self.lbl_out_title.setObjectName("PanelHead")
        self.lbl_out_title.setStyleSheet("border:none;")
        self.lbl_out_info = QLabel("")
        self.lbl_out_info.setObjectName("Hint")
        self.lbl_out_info.setStyleSheet("border:none;")
        self.lbl_out_info.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        orow.addWidget(self.lbl_out_title)
        orow.addStretch(1)
        orow.addWidget(self.lbl_out_info)
        ol.addLayout(orow)

        self.big_preview = BigPreview()
        ol.addWidget(self.big_preview, 3)

        self.tile_area = QScrollArea()
        self.tile_area.setWidgetResizable(True)
        self.tile_area.setMinimumHeight(96)
        self.tile_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.tile_host = QWidget()
        self.tile_grid = QGridLayout(self.tile_host)
        self.tile_grid.setContentsMargins(0, 0, 0, 0)
        self.tile_grid.setSpacing(8)
        self.tile_grid.setAlignment(Qt.AlignmentFlag.AlignLeft |
                                    Qt.AlignmentFlag.AlignTop)
        self.tile_area.setWidget(self.tile_host)
        ol.addWidget(self.tile_area, 2)
        split.addWidget(out_card)

        split.setStretchFactor(0, 3)
        split.setStretchFactor(1, 4)
        body.addWidget(split, 1)

        # 右：參數
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFixedWidth(372)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        panel = QWidget()
        pv = QVBoxLayout(panel)
        pv.setContentsMargins(0, 0, 6, 0)
        pv.setSpacing(10)

        self.sec_src = Section("1")
        self.sec_grid = Section("2")
        self.sec_proc = Section("3")
        self.sec_out = Section("4")
        for s in (self.sec_src, self.sec_grid, self.sec_proc, self.sec_out):
            pv.addWidget(s)
        pv.addStretch(1)
        scroll.setWidget(panel)
        body.addWidget(scroll, 0)

        icon_lay.addLayout(body, 1)

        bottom = QHBoxLayout()
        bottom.setSpacing(8)
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setFixedHeight(70)
        bottom.addWidget(self.log, 1)

        right = QVBoxLayout()
        right.setSpacing(6)
        self.btn_go = ProgressButton()
        self.btn_go.setObjectName("Primary")
        self.btn_go.clicked.connect(self.generate)
        self.btn_open = QPushButton()
        self.btn_open.setObjectName("OpenBtn")
        self.btn_open.setFixedHeight(36)
        self.btn_open.setSizePolicy(QSizePolicy.Policy.Preferred,
                                    QSizePolicy.Policy.Fixed)
        self.btn_open.setEnabled(False)
        self.btn_open.clicked.connect(self.open_out_dir)
        right.addWidget(self.btn_go)
        right.addWidget(self.btn_open)
        bottom.addLayout(right, 0)
        icon_lay.addLayout(bottom)

        self._build_source_section()
        self._build_grid_section()
        self._build_proc_section()
        self._build_out_section()

        self.tabs.addTab(icon_page, "")
        self.tabs.currentChanged.connect(self._on_tab_changed)

    def _field_label(self, key):
        lb = QLabel()
        lb.setObjectName("FieldLabel")
        lb.setProperty("i18n", key)
        return lb

    def _build_source_section(self):
        row = QHBoxLayout()
        row.setSpacing(6)
        self.btn_file = QPushButton()
        self.btn_file.clicked.connect(self.pick_files)
        self.btn_dir = QPushButton()
        self.btn_dir.clicked.connect(self.pick_folder)
        self.btn_paste = QPushButton()
        self.btn_paste.clicked.connect(self.paste_clipboard)
        row.addWidget(self.btn_file)
        row.addWidget(self.btn_dir)
        row.addWidget(self.btn_paste)
        self.sec_src.add_layout(row)

        row2 = QHBoxLayout()
        row2.setSpacing(6)
        self.url_edit = QLineEdit()
        self.url_edit.returnPressed.connect(self.load_url_from_input)
        self.btn_load = QPushButton()
        self.btn_load.clicked.connect(self.load_url_from_input)
        row2.addWidget(self.url_edit, 1)
        row2.addWidget(self.btn_load)
        self.sec_src.add_layout(row2)

        self.lbl_hint_src = QLabel()
        self.lbl_hint_src.setObjectName("Hint")
        self.lbl_hint_src.setWordWrap(True)
        self.sec_src.add(self.lbl_hint_src)

    def _build_grid_section(self):
        row = QHBoxLayout()
        row.setSpacing(6)
        self.chips = {}
        for r, c in [(1, 1), (2, 2), (3, 3), (4, 4), (5, 5)]:
            b = QPushButton(f"{r}×{c}")
            b.setObjectName("Chip")
            b.setCheckable(True)
            b.setFixedHeight(26)
            b.clicked.connect(lambda _=False, r=r, c=c: self.apply_preset(r, c))
            self.chips[(r, c)] = b
            row.addWidget(b)
        row.addStretch(1)
        self.sec_grid.add_layout(row)

        g = QGridLayout()
        g.setHorizontalSpacing(8)
        g.setVerticalSpacing(8)
        g.setColumnStretch(1, 1)
        g.setColumnStretch(3, 1)
        self.lbl_rows = QLabel()
        self.lbl_rows.setObjectName("FieldLabel")
        self.rows_spin = NoWheelSpinBox()
        self.rows_spin.setRange(1, 24)
        self.rows_spin.setValue(1)
        self.rows_spin.valueChanged.connect(self.on_grid_manual_changed)
        self.lbl_cols = QLabel()
        self.lbl_cols.setObjectName("FieldLabel")
        self.cols_spin = NoWheelSpinBox()
        self.cols_spin.setRange(1, 24)
        self.cols_spin.setValue(1)
        self.cols_spin.valueChanged.connect(self.on_grid_manual_changed)
        g.addWidget(self.lbl_rows, 0, 0)
        g.addWidget(self.rows_spin, 0, 1)
        g.addWidget(self.lbl_cols, 0, 2)
        g.addWidget(self.cols_spin, 0, 3)
        self.sec_grid.add_layout(g)

        row3 = QHBoxLayout()
        row3.setSpacing(8)
        self.lbl_inset = QLabel()
        self.lbl_inset.setObjectName("FieldLabel")
        self.inset_spin = NoWheelSpinBox()
        self.inset_spin.setRange(0, 300)
        self.inset_spin.setValue(0)
        self.inset_spin.valueChanged.connect(self.on_inset_changed)
        row3.addWidget(self.lbl_inset, 0)
        row3.addWidget(self.inset_spin, 1)
        self.sec_grid.add_layout(row3)

        self.chk_auto = QCheckBox()
        self.chk_auto.setChecked(True)
        self.chk_auto.toggled.connect(self.on_auto_toggled)
        self.sec_grid.add(self.chk_auto)

        self.lbl_tiles = QLabel()
        self.lbl_tiles.setObjectName("Hint")
        self.sec_grid.add(self.lbl_tiles)

    def _build_proc_section(self):
        self.chk_bg = QCheckBox()
        self.chk_bg.setChecked(True)
        self.chk_bg.toggled.connect(self.schedule_preview)
        self.sec_proc.add(self.chk_bg)

        row = QHBoxLayout()
        row.setSpacing(8)
        self.lbl_tol = QLabel()
        self.lbl_tol.setObjectName("FieldLabel")
        self.tol_slider = NoWheelSlider()
        self.tol_slider.setRange(4, 120)
        self.tol_slider.setValue(40)
        self.tol_slider.valueChanged.connect(self.schedule_preview)
        self.tol_val = QLabel("40")
        self.tol_val.setObjectName("Value")
        self.tol_val.setFixedWidth(34)
        row.addWidget(self.lbl_tol, 0)
        row.addWidget(self.tol_slider, 1)
        row.addWidget(self.tol_val, 0)
        self.sec_proc.add_layout(row)

        row_ink = QHBoxLayout()
        row_ink.setSpacing(8)
        self.lbl_ink = QLabel()
        self.lbl_ink.setObjectName("FieldLabel")
        self.ink_combo = NoWheelComboBox()
        self.ink_combo.setFixedWidth(150)
        self.ink_combo.setSizePolicy(QSizePolicy.Policy.Fixed,
                                     QSizePolicy.Policy.Fixed)
        for label, data in [("維持原色", "keep"), ("白色", "white"),
                            ("黑色", "black"), ("單色", "custom")]:
            self.ink_combo.addItem(label, data)
        self.ink_combo.setCurrentIndex(1)
        self.ink_combo.currentIndexChanged.connect(self.on_ink_changed)
        self.ink_swatch = ColorSwatchButton("#FFFFFF")
        self.ink_swatch.setToolTip("選擇墨色")
        self.ink_swatch.colorChanged.connect(self.schedule_preview)
        row_ink.addWidget(self.lbl_ink, 0)
        row_ink.addWidget(self.ink_combo, 0)
        row_ink.addWidget(self.ink_swatch, 0)
        row_ink.addStretch(1)
        self.sec_proc.add_layout(row_ink)

        self.chk_soft = QCheckBox()
        self.chk_soft.setChecked(True)
        self.chk_soft.toggled.connect(self.schedule_preview)
        self.sec_proc.add(self.chk_soft)

        row2 = QHBoxLayout()
        row2.setSpacing(8)
        self.lbl_ratio = QLabel()
        self.lbl_ratio.setObjectName("FieldLabel")
        self.ratio_slider = NoWheelSlider()
        self.ratio_slider.setRange(50, 92)
        self.ratio_slider.setValue(70)
        self.ratio_slider.valueChanged.connect(self.schedule_preview)
        self.ratio_val = QLabel("70%")
        self.ratio_val.setObjectName("Value")
        self.ratio_val.setFixedWidth(40)
        row2.addWidget(self.lbl_ratio, 0)
        row2.addWidget(self.ratio_slider, 1)
        row2.addWidget(self.ratio_val, 0)
        self.sec_proc.add_layout(row2)

    def _build_out_section(self):
        row = QHBoxLayout()
        row.setSpacing(8)
        self.lbl_fmt = QLabel()
        self.lbl_fmt.setObjectName("FieldLabel")
        self.fmt_combo = QComboBox()
        self.fmt_combo.setFixedWidth(150)
        self.fmt_combo.addItem("", "ico")
        self.fmt_combo.addItem("", "png")
        self.fmt_combo.currentIndexChanged.connect(self.on_fmt_changed)
        row.addWidget(self.lbl_fmt, 0)
        row.addWidget(self.fmt_combo, 0)
        row.addStretch(1)
        self.sec_out.add_layout(row)

        self.lbl_sizes = QLabel()
        self.lbl_sizes.setObjectName("FieldLabel")
        self.sec_out.add(self.lbl_sizes)

        grid = QGridLayout()
        grid.setHorizontalSpacing(6)
        grid.setVerticalSpacing(5)
        self.size_boxes = {}
        for i, s in enumerate(core.ALL_SIZES):
            cb = QCheckBox(str(s))
            cb.setChecked(s in core.DEFAULT_SIZES)
            cb.toggled.connect(self.schedule_preview)
            self.size_boxes[s] = cb
            grid.addWidget(cb, i // 5, i % 5)
        self.sec_out.add_layout(grid)

        row3 = QHBoxLayout()
        row3.setSpacing(8)
        self.lbl_out = QLabel()
        self.lbl_out.setObjectName("FieldLabel")
        self.out_edit = QLineEdit()
        self.out_edit.textChanged.connect(self.update_go_state)
        self.btn_browse = QPushButton()
        self.btn_browse.clicked.connect(self.pick_out_dir)
        row3.addWidget(self.lbl_out, 0)
        row3.addWidget(self.out_edit, 1)
        row3.addWidget(self.btn_browse, 0)
        self.sec_out.add_layout(row3)

        self.lbl_name = QLabel()
        self.lbl_name.setObjectName("FieldLabel")
        self.sec_out.add(self.lbl_name)

        grid2 = QGridLayout()
        grid2.setHorizontalSpacing(10)
        grid2.setVerticalSpacing(5)
        self.chk_part_dir = QCheckBox()
        self.chk_part_date = QCheckBox()
        self.chk_part_src = QCheckBox()
        self.chk_part_prefix = QCheckBox()
        self.chk_part_seq = QCheckBox()
        self.chk_part_size = QCheckBox()
        self.chk_prefix_dash = QCheckBox()
        self.chk_suffix_dash = QCheckBox()
        self.chk_part_src.setChecked(True)
        self.chk_part_seq.setChecked(True)
        grid2.addWidget(self.chk_part_dir, 0, 0)
        grid2.addWidget(self.chk_part_date, 0, 1)
        grid2.addWidget(self.chk_part_src, 1, 0)
        grid2.addWidget(self.chk_part_prefix, 1, 1)
        grid2.addWidget(self.chk_part_seq, 2, 0)
        grid2.addWidget(self.chk_part_size, 2, 1)
        grid2.addWidget(self.chk_prefix_dash, 3, 0)
        grid2.addWidget(self.chk_suffix_dash, 3, 1)
        self.sec_out.add_layout(grid2)

        row4 = QHBoxLayout()
        row4.setSpacing(8)
        self.prefix_edit = QLineEdit()
        self.lbl_seq_start = QLabel()
        self.lbl_seq_start.setObjectName("FieldLabel")
        self.seq_start = NoWheelSpinBox()
        self.seq_start.setRange(0, 99999)
        self.seq_start.setValue(1)
        self.seq_start.setFixedWidth(84)
        row4.addWidget(self.prefix_edit, 1)
        row4.addWidget(self.lbl_seq_start, 0)
        row4.addWidget(self.seq_start, 0)
        self.sec_out.add_layout(row4)

        self.lbl_sample = QLabel()
        self.lbl_sample.setObjectName("Hint")
        self.lbl_sample.setWordWrap(True)
        self.sec_out.add(self.lbl_sample)

        for w in (self.chk_part_dir, self.chk_part_date, self.chk_part_src,
                  self.chk_part_prefix, self.chk_part_seq, self.chk_part_size,
                  self.chk_prefix_dash, self.chk_suffix_dash):
            w.toggled.connect(self.on_naming_changed)
        self.prefix_edit.textChanged.connect(self.on_naming_changed)
        self.seq_start.valueChanged.connect(self.on_naming_changed)

        self.on_naming_changed()
        self.on_fmt_changed()

    # ---------------- 視窗邊緣縮放
    def eventFilter(self, obj, ev):
        if obj is self.centralWidget():
            t = ev.type()
            if t in (QEvent.Type.MouseMove, QEvent.Type.MouseButtonPress):
                pos = obj.mapTo(self, ev.position().toPoint())
                edges = self.edges_at(pos)
                if t == QEvent.Type.MouseButtonPress:
                    if ev.button() == Qt.MouseButton.LeftButton and edges:
                        wh = self.windowHandle()
                        if wh is not None:
                            wh.startSystemResize(edges)
                            return True
                else:
                    obj.setCursor(self.cursor_for(edges))
        return super().eventFilter(obj, ev)

    # ---------------- 格式與命名
    def on_fmt_changed(self, _=None):
        """格式切換：PNG 只輸出單張，尺寸勾選無意義，故停用。"""
        is_ico = self.fmt_combo.currentData() == "ico"
        for cb in self.size_boxes.values():
            cb.setEnabled(is_ico)
        self.lbl_sizes.setEnabled(is_ico)
        self.update_filename_preview()
        self.update_go_state()

    # ---------------- 墨色
    def ink_mode(self) -> str:
        """目前墨色模式：keep／white／black／custom。"""
        if not hasattr(self, "ink_combo"):
            return "white"
        return str(self.ink_combo.currentData() or "white")

    def ink_rgb(self):
        """回傳要套用的墨色 (r, g, b)；維持原色時回傳 None。"""
        mode = self.ink_mode()
        if mode == "keep":
            return None
        if mode == "black":
            return (0, 0, 0)
        if mode == "custom":
            c = QColor(self.ink_swatch.color())
            if not c.isValid():
                return (255, 255, 255)
            return (c.red(), c.green(), c.blue())
        return (255, 255, 255)

    def on_ink_changed(self, _=None):
        """只有自訂單色才需要顯示色塊。"""
        if hasattr(self, "ink_swatch"):
            self.ink_swatch.setVisible(self.ink_mode() == "custom")
        self.schedule_preview()

    def on_naming_changed(self, _=None):
        """命名部件變更：同步控制項可用性與檔名範例。"""
        self.prefix_edit.setEnabled(self.chk_part_prefix.isChecked())
        self.seq_start.setEnabled(self.chk_part_seq.isChecked())
        self.lbl_seq_start.setEnabled(self.chk_part_seq.isChecked())
        self.chk_prefix_dash.setEnabled(self.chk_part_prefix.isChecked())
        self.chk_suffix_dash.setEnabled(
            self.chk_part_seq.isChecked() or self.chk_part_size.isChecked())
        self.update_filename_preview()
        self.update_go_state()

    def build_filename(self, path, index: int, size: int, seq=None) -> str:
        """依勾選的部件拼接檔名；前後綴的連接符由勾選決定，不自動插入。"""
        core_parts = []
        if self.chk_part_dir.isChecked():
            d = path.parent.name if path is not None else "clipboard"
            if d:
                core_parts.append(d)
        if self.chk_part_date.isChecked():
            if path is not None:
                try:
                    ts = path.stat().st_ctime
                except OSError:
                    ts = time.time()
            else:
                ts = time.time()
            core_parts.append(time.strftime("%Y%m%d", time.localtime(ts)))
        if self.chk_part_src.isChecked():
            core_parts.append(path.stem if path is not None else "clipboard")
        core = "_".join(core_parts)

        prefix = ""
        if self.chk_part_prefix.isChecked():
            prefix = self.prefix_edit.text().strip()
        tail_parts = []
        if self.chk_part_seq.isChecked():
            if seq is None:
                value = self.seq_start.value() + index
            else:
                value = int(seq)
            tail_parts.append(f"{value:03d}")
        if self.chk_part_size.isChecked():
            tail_parts.append(str(size))

        name = core
        if prefix:
            if self.chk_prefix_dash.isChecked():
                sep = "" if prefix.endswith("-") else "-"
            else:
                sep = "" if prefix.endswith(("-", "_")) else "_"
            name = f"{prefix}{sep}{name}" if name else prefix
        if tail_parts:
            tail = "_".join(tail_parts)
            if self.chk_suffix_dash.isChecked():
                sep = "" if name.endswith("-") else "-"
            else:
                sep = "" if (not name or name.endswith(("-", "_"))) else "_"
            name = f"{name}{sep}{tail}" if name else tail
        return name or "icon"

    def next_seq_for(self, out_dir: str, path, size: int, ext: str):
        """針對單一來源，回傳其命名規則下應使用的下一個流水號；無需延續時回傳 None。"""
        if not self.chk_part_seq.isChecked():
            return None
        d = Path(out_dir)
        if not d.is_dir():
            return None
        try:
            stems = {f.stem for f in d.iterdir()
                     if f.is_file() and f.suffix.lower() == ext}
        except OSError:
            return None
        if not stems:
            return None

        seq_start = self.seq_start.value()
        probe = 100000  # 用不會真實出現的索引產生樣本，藉此定位序號段
        sample = self.build_filename(path, 0, size, seq=seq_start + probe)
        token = f"{seq_start + probe:03d}"
        if sample.count(token) != 1:
            return None
        pos = sample.find(token)
        head, tail = sample[:pos], sample[pos + len(token):]
        pat = re.compile("^" + re.escape(head) + r"(\d{3,})" +
                         re.escape(tail) + "$")
        max_seen = None
        for stem in stems:
            m = pat.match(stem)
            if not m:
                continue
            try:
                n = int(m.group(1))
            except ValueError:
                continue
            if max_seen is None or n > max_seen:
                max_seen = n
        if max_seen is None or max_seen < seq_start:
            return None
        return max_seen + 1

    def update_filename_preview(self):
        if not hasattr(self, "lbl_sample"):
            return
        path = self.sources[0] if self.sources else None
        sizes = [s for s, cb in self.size_boxes.items() if cb.isChecked()]
        size = max(sizes) if sizes else 256
        name = self.build_filename(path, 0, size)
        self.lbl_sample.setText(T(self.lang, "name_sample", name=name))

    def param_signature(self):
        """影響輸出結果的參數指紋，用於判斷是否需要重新產生。"""
        return (
            tuple(str(p) for p in self.sources),
            id(self.current) if self.current is not None else None,
            self.rows_spin.value(), self.cols_spin.value(),
            self.inset_spin.value(), self.chk_auto.isChecked(),
            self.tol_slider.value(), self.ratio_slider.value(),
            self.chk_bg.isChecked(), self.ink_mode(),
            self.ink_swatch.color(), self.chk_soft.isChecked(),
            self.fmt_combo.currentData(),
            tuple(sorted(s for s, cb in self.size_boxes.items() if cb.isChecked())),
            self.out_edit.text().strip(),
            self.chk_part_dir.isChecked(), self.chk_part_date.isChecked(),
            self.chk_part_src.isChecked(), self.chk_part_prefix.isChecked(),
            self.prefix_edit.text().strip(),
            self.chk_part_seq.isChecked(), self.seq_start.value(),
            self.chk_part_size.isChecked(),
            self.chk_prefix_dash.isChecked(), self.chk_suffix_dash.isChecked(),
        )

    def update_go_state(self):
        if not hasattr(self, "btn_go"):
            return
        has_src = bool(self.sources) or self.current is not None
        changed = self.param_signature() != self._last_sig
        self.btn_go.setEnabled(has_src and changed)

    # ---------------- 語言
    def _retranslate(self):
        L = self.lang
        self.titlebar.sub.setText(T(L, "subtitle"))
        self.titlebar.lang_lbl.setText(T(L, "lang"))
        self.titlebar.btn_min.setToolTip(T(L, "win_min"))
        self.titlebar.btn_max.setToolTip(T(L, "win_max"))
        self.titlebar.btn_close.setToolTip(T(L, "win_close"))
        self.titlebar.btn_theme.setToolTip(T(L, "theme_toggle"))

        self.tabs.setTabText(0, T(L, "tab_prompt"))
        self.tabs.setTabText(1, T(L, "tab_icon"))

        self.sec_src.set_title(T(L, "sec_source"))
        self.sec_grid.set_title(T(L, "sec_grid"))
        self.sec_proc.set_title(T(L, "sec_process"))
        self.sec_out.set_title(T(L, "sec_output"))

        self.btn_file.setText(T(L, "pick_file"))
        self.btn_dir.setText(T(L, "pick_folder"))
        self.btn_paste.setText(T(L, "paste"))
        self.btn_paste.setToolTip(T(L, "paste_tip"))
        self.url_edit.setPlaceholderText(T(L, "url_placeholder"))
        self.btn_load.setText(T(L, "load"))
        self.lbl_hint_src.setText(T(L, "hint_source"))

        self.lbl_rows.setText(T(L, "rows"))
        self.lbl_cols.setText(T(L, "cols"))
        self.lbl_inset.setText(T(L, "inset"))
        self.inset_spin.setToolTip(T(L, "inset_tip"))
        self.chk_auto.setText(T(L, "detect"))
        self.chk_auto.setToolTip(T(L, "detect_tip"))

        self.chk_bg.setText(T(L, "autobg"))
        self.chk_bg.setToolTip(T(L, "autobg_tip"))
        self.lbl_tol.setText(T(L, "tolerance"))
        self.tol_slider.setToolTip(T(L, "tolerance_tip"))
        self.lbl_ink.setText(T(L, "ink"))
        self.ink_combo.setToolTip(T(L, "ink_tip"))
        for i, (zh, en) in enumerate([("維持原色", "Keep original"),
                                      ("白色", "White"),
                                      ("黑色", "Black"),
                                      ("單色", "Custom")]):
            self.ink_combo.setItemText(i, zh if L == "zh_Hant" else en)
        self.chk_soft.setText(T(L, "soften"))
        self.chk_soft.setToolTip(T(L, "soften_tip"))
        self.lbl_ratio.setText(T(L, "ratio"))
        self.ratio_slider.setToolTip(T(L, "ratio_tip"))

        self.lbl_fmt.setText(T(L, "format"))
        self.fmt_combo.setItemText(0, T(L, "fmt_ico"))
        self.fmt_combo.setItemText(1, T(L, "fmt_png"))
        self.lbl_sizes.setText(T(L, "sizes"))
        self.lbl_out.setText(T(L, "outdir"))
        self.btn_browse.setText(T(L, "browse"))
        self.btn_go.setText(T(L, "generate"))
        self.btn_open.setText(T(L, "open_dir"))
        self.btn_open.setToolTip(T(L, "open_dir_tip"))
        self.lbl_name.setText(T(L, "naming"))
        self.chk_part_dir.setText(T(L, "part_dir"))
        self.chk_part_date.setText(T(L, "part_date"))
        self.chk_part_src.setText(T(L, "part_src"))
        self.chk_part_prefix.setText(T(L, "part_prefix"))
        self.chk_part_seq.setText(T(L, "part_seq"))
        self.chk_part_size.setText(T(L, "part_size"))
        self.chk_prefix_dash.setText(T(L, "part_prefix_dash"))
        self.chk_suffix_dash.setText(T(L, "part_suffix_dash"))
        self.lbl_seq_start.setText(T(L, "seq_start"))
        self.prefix_edit.setPlaceholderText(T(L, "prefix_placeholder"))
        self.update_filename_preview()

        self.lbl_src_title.setText(T(L, "src_title"))
        self.lbl_out_title.setText(T(L, "out_title"))
        self.preview.set_placeholder(T(L, "ph_preview"))
        self.big_preview.set_placeholder(T(L, "big_ph"))
        self.log.setPlaceholderText(T(L, "status_ready"))
        self.update_tiles_label()

        self.prompt_tab.retranslate()

    def _on_tab_changed(self, idx: int):
        """切到圖示產生器時刷新檔名範例與產生鈕狀態。"""
        if idx == 1:
            self.update_filename_preview()
            self.update_go_state()

    def on_lang_changed(self, _):
        self.lang = self.titlebar.lang_combo.currentData()
        self._settings.setValue("lang", self.lang)
        self._settings.sync()
        self._retranslate()

    # ---------------- 偏好
    def _load_prefs(self):
        idx = self.titlebar.lang_combo.findData(self.lang)
        if idx >= 0:
            self.titlebar.lang_combo.blockSignals(True)
            self.titlebar.lang_combo.setCurrentIndex(idx)
            self.titlebar.lang_combo.blockSignals(False)

        out = self._settings.value("out_dir", "")
        if out:
            self.out_edit.setText(str(out))
        tol = int(self._settings.value("tol", 40))
        ratio = int(self._settings.value("ratio", 70))
        self.tol_slider.setValue(tol)
        self.tol_val.setText(str(tol))
        self.ratio_slider.setValue(ratio)
        self.ratio_val.setText(f"{ratio}%")
        self.chk_auto.setChecked(str(self._settings.value("auto", "true")) == "true")
        self.chk_bg.setChecked(str(self._settings.value("bg", "true")) == "true")
        idx = self.ink_combo.findData(str(self._settings.value("ink_mode", "white")))
        self.ink_combo.setCurrentIndex(max(0, idx))
        self.ink_swatch.set_color(str(self._settings.value("ink_color", "#FFFFFF")))
        self.on_ink_changed()
        self.chk_soft.setChecked(str(self._settings.value("soft", "true")) == "true")
        self.inset_spin.setValue(int(self._settings.value("inset", 0)))
        self.chk_part_dir.setChecked(str(self._settings.value("part_dir", "false")) == "true")
        self.chk_part_date.setChecked(str(self._settings.value("part_date", "false")) == "true")
        self.chk_part_src.setChecked(str(self._settings.value("part_src", "true")) == "true")
        self.chk_part_prefix.setChecked(str(self._settings.value("part_prefix", "false")) == "true")
        self.chk_part_seq.setChecked(str(self._settings.value("part_seq", "true")) == "true")
        self.chk_part_size.setChecked(str(self._settings.value("part_size", "false")) == "true")
        self.chk_prefix_dash.setChecked(
            str(self._settings.value("part_prefix_dash", "false")) == "true")
        self.chk_suffix_dash.setChecked(
            str(self._settings.value("part_suffix_dash", "false")) == "true")
        self.prefix_edit.setText(str(self._settings.value("prefix", "")))
        self.seq_start.setValue(int(self._settings.value("seq_start", 1)))
        self.on_naming_changed()

    def _save_prefs(self):
        self._settings.setValue("lang", self.lang)
        self._settings.setValue("out_dir", self.out_edit.text().strip())
        self._settings.setValue("tol", self.tol_slider.value())
        self._settings.setValue("ratio", self.ratio_slider.value())
        self._settings.setValue("auto", "true" if self.chk_auto.isChecked() else "false")
        self._settings.setValue("bg", "true" if self.chk_bg.isChecked() else "false")
        self._settings.setValue("ink_mode", self.ink_mode())
        self._settings.setValue("ink_color", self.ink_swatch.color())
        self._settings.setValue("soft", "true" if self.chk_soft.isChecked() else "false")
        self._settings.setValue("inset", self.inset_spin.value())
        self._settings.setValue("part_dir", "true" if self.chk_part_dir.isChecked() else "false")
        self._settings.setValue("part_date", "true" if self.chk_part_date.isChecked() else "false")
        self._settings.setValue("part_src", "true" if self.chk_part_src.isChecked() else "false")
        self._settings.setValue("part_prefix", "true" if self.chk_part_prefix.isChecked() else "false")
        self._settings.setValue("part_seq", "true" if self.chk_part_seq.isChecked() else "false")
        self._settings.setValue("part_size", "true" if self.chk_part_size.isChecked() else "false")
        self._settings.setValue("part_prefix_dash", "true" if self.chk_prefix_dash.isChecked() else "false")
        self._settings.setValue("part_suffix_dash", "true" if self.chk_suffix_dash.isChecked() else "false")
        self._settings.setValue("prefix", self.prefix_edit.text().strip())
        self._settings.setValue("seq_start", self.seq_start.value())
        self._settings.sync()

    def closeEvent(self, e):
        self._store_geometry()
        self._save_prefs()
        super().closeEvent(e)

    def logln(self, msg: str):
        self.log.appendPlainText(msg)

    def set_status(self, msg: str):
        self.lbl_out_info.setText(msg)

    # ---------------- 載入
    def pick_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, T(self.lang, "pick_file"), "",
            "Images (*.png *.jpg *.jpeg *.webp *.bmp *.gif *.tif *.tiff)",
            options=QFileDialog.Option.DontUseNativeDialog)
        if files:
            self.load_paths([Path(f) for f in files])

    def pick_folder(self):
        d = QFileDialog.getExistingDirectory(
            self, T(self.lang, "pick_folder"), "",
            QFileDialog.Option.DontUseNativeDialog)
        if not d:
            return
        files = sorted(p for p in Path(d).iterdir()
                       if p.is_file() and p.suffix.lower() in IMG_EXTS)
        if not files:
            self.logln(T(self.lang, "clipboard_empty"))
            return
        self.load_paths(files)

    def pick_out_dir(self):
        d = QFileDialog.getExistingDirectory(
            self, T(self.lang, "outdir"), self.out_edit.text().strip(),
            QFileDialog.Option.DontUseNativeDialog)
        if d:
            self.out_edit.setText(d)
            self._save_prefs()

    def load_paths(self, paths: list[Path]):
        valid = [p for p in paths if p.suffix.lower() in IMG_EXTS]
        if not valid:
            return
        self.sources = valid
        if not self.out_edit.text().strip():
            self.out_edit.setText(str(valid[0].parent / "icons"))
        self.logln(T(self.lang, "loaded_one", n=len(valid)))
        self._load_current()

    def _load_current(self):
        if not self.sources:
            return
        p = self.sources[0]
        try:
            with Image.open(p) as im:
                self.current = im.convert("RGBA")
        except Exception as ex:
            self.logln(T(self.lang, "cannot_read", name=p.name, err=ex))
            return
        w, h = self.current.size
        extra = f"  (+{len(self.sources) - 1})" if len(self.sources) > 1 else ""
        self.lbl_src_info.setText(f"{p.name} · {w}×{h}{extra}")
        self.preview.set_image(pil_to_pixmap(self.current), w, h)
        self.on_auto_toggled(self.chk_auto.isChecked())

    def paste_clipboard(self):
        cb = QGuiApplication.clipboard()
        md = cb.mimeData()
        if md.hasImage():
            img = cb.image()
            if not img.isNull():
                self.current = qimage_to_pil(img)
                self.sources = []
                self.lbl_src_info.setText(
                    f"Clipboard · {img.width()}×{img.height()}")
                self.preview.set_image(QPixmap.fromImage(img),
                                       img.width(), img.height())
                self.logln(T(self.lang, "clipboard_loaded"))
                self.on_auto_toggled(self.chk_auto.isChecked())
                return
        if md.hasUrls():
            paths = [Path(u.toLocalFile()) for u in md.urls() if u.isLocalFile()]
            if paths:
                self.load_paths(paths)
                return
        if md.hasText():
            t = md.text().strip()
            if t.startswith(("http://", "https://")):
                self.load_url(t)
                return
        self.logln(T(self.lang, "clipboard_empty"))

    def load_url_from_input(self):
        u = self.url_edit.text().strip()
        if u:
            self.load_url(u)

    def load_url(self, url: str):
        self.set_status(T(self.lang, "status_downloading"))
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "Mozilla/5.0 IconForge"})
            with urllib.request.urlopen(req, timeout=20) as r:
                data = r.read(20 * 1024 * 1024)
            im = Image.open(io.BytesIO(data)).convert("RGBA")
        except Exception as ex:
            self.logln(T(self.lang, "download_fail", err=ex))
            self.set_status("")
            return
        self.current = im
        self.sources = []
        self.lbl_src_info.setText(f"URL · {im.width}×{im.height}")
        self.preview.set_image(pil_to_pixmap(im), im.width, im.height)
        self.logln(T(self.lang, "url_loaded", url=url))
        self.on_auto_toggled(self.chk_auto.isChecked())

    # ---------------- 網格
    def apply_preset(self, r: int, c: int):
        self.chk_auto.blockSignals(True)
        self.chk_auto.setChecked(False)
        self.chk_auto.blockSignals(False)
        for w in (self.rows_spin, self.cols_spin):
            w.blockSignals(True)
        self.rows_spin.setValue(r)
        self.cols_spin.setValue(c)
        for w in (self.rows_spin, self.cols_spin):
            w.blockSignals(False)
        self.row_cells, self.col_cells = [], []
        self.sync_chips()
        self.refresh_preview()

    def on_auto_toggled(self, on: bool):
        if on and self.current is not None:
            tol = self.tol_slider.value()
            self.row_cells, self.col_cells = core.detect_grid(self.current, tol)
            if self.row_cells and self.col_cells:
                for w in (self.rows_spin, self.cols_spin):
                    w.blockSignals(True)
                self.rows_spin.setValue(len(self.row_cells))
                self.cols_spin.setValue(len(self.col_cells))
                for w in (self.rows_spin, self.cols_spin):
                    w.blockSignals(False)
                self.logln(T(self.lang, "grid_found",
                             r=len(self.row_cells), c=len(self.col_cells)))
            else:
                self.logln(T(self.lang, "grid_fallback"))
                self.row_cells, self.col_cells = [], []
        else:
            self.row_cells, self.col_cells = [], []
        self.sync_chips()
        self.refresh_preview()

    def on_grid_manual_changed(self, _=None):
        if self.chk_auto.isChecked():
            self.chk_auto.blockSignals(True)
            self.chk_auto.setChecked(False)
            self.chk_auto.blockSignals(False)
        self.row_cells, self.col_cells = [], []
        self.sync_chips()
        self.refresh_preview()

    def on_inset_changed(self, _=None):
        self.refresh_preview()

    def sync_chips(self):
        r, c = self.rows_spin.value(), self.cols_spin.value()
        for (pr, pc), b in self.chips.items():
            b.blockSignals(True)
            b.setChecked(pr == r and pc == c)
            b.blockSignals(False)
        self.update_tiles_label()

    def update_tiles_label(self):
        n = self.rows_spin.value() * self.cols_spin.value()
        self.lbl_tiles.setText(T(self.lang, "tiles_count", n=n))

    # ---------------- 預覽
    def schedule_preview(self, _=None):
        self.tol_val.setText(str(self.tol_slider.value()))
        self.ratio_val.setText(f"{self.ratio_slider.value()}%")
        self.update_filename_preview()
        self.update_go_state()
        self._debounce.start()

    def refresh_preview(self):
        if self.current is None:
            self.preview.set_grid([], [])
            self.clear_tiles()
            return

        self.preview.set_grid(self.col_cells, self.row_cells,
                              self.rows_spin.value(), self.cols_spin.value())
        self.tiles = self.compute_tiles()
        self.render_tiles()
        self.update_go_state()

    def get_raw_tiles(self) -> list[Image.Image]:
        """依目前網格參數切分，帶快取：拖動容差／佔比滑桿時不重複切分。"""
        if self.current is None:
            return []
        key = (id(self.current), self.rows_spin.value(), self.cols_spin.value(),
               self.inset_spin.value(), self.chk_auto.isChecked(),
               tuple(self.row_cells), tuple(self.col_cells))
        if key == self._slice_key:
            return self._raw_tiles
        if self.chk_auto.isChecked() and self.row_cells and self.col_cells:
            raw = core.slice_by_cells(self.current, self.row_cells,
                                      self.col_cells, self.inset_spin.value())
        else:
            raw = core.slice_grid(self.current, self.rows_spin.value(),
                                  self.cols_spin.value(), self.inset_spin.value())
        self._slice_key = key
        self._raw_tiles = raw
        return raw

    def compute_tiles(self) -> list[Image.Image]:
        if self.current is None:
            return []
        tol = self.tol_slider.value()
        ratio = self.ratio_slider.value() / 100.0
        do_bg = self.chk_bg.isChecked()
        ink = self.ink_rgb()
        out = []
        for t in self.get_raw_tiles():
            out.append(core.render_tile(t, tol, do_bg, ink,
                                        canvas=256, ratio=ratio))
        return out

    def clear_tiles(self):
        while self.tile_grid.count():
            item = self.tile_grid.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        self.tile_widgets.clear()
        self.sel_index = 0
        self.big_preview.clear()
        self.lbl_out_info.setText("")

    def render_tiles(self):
        if not self.tiles:
            self.clear_tiles()
            return
        n = len(self.tiles)
        cols = 5 if n > 5 else max(1, n)
        if len(self.tile_widgets) != n:
            self.clear_tiles()
            for i, im in enumerate(self.tiles):
                tile = IconTile(i + 1, pil_to_pixmap(im))
                tile.clicked.connect(self.show_tile)
                tile.opened.connect(self.open_tile_dialog)
                self.tile_grid.addWidget(tile, i // cols, i % cols)
                self.tile_widgets.append(tile)
        else:
            for i, im in enumerate(self.tiles):
                self.tile_widgets[i].update_content(i + 1, pil_to_pixmap(im))
        if self.sel_index < 1 or self.sel_index > n:
            self.sel_index = 1
        self.update_selection()
        self.lbl_out_info.setText(T(self.lang, "out_count", n=n))

    def update_selection(self):
        for i, w in enumerate(self.tile_widgets):
            w.set_selected(i + 1 == self.sel_index)
        if self.sel_index and self.sel_index <= len(self.tiles):
            pm = pil_to_pixmap(self.tiles[self.sel_index - 1])
            self.big_preview.set_image(
                pm, f"{self.sel_index:02d} / {len(self.tiles):02d}")

    def show_tile(self, idx: int):
        self.sel_index = idx
        self.update_selection()

    def open_tile_dialog(self, idx: int):
        if 0 < idx <= len(self.tiles):
            dlg = PreviewDialog(pil_to_pixmap(self.tiles[idx - 1]),
                                T(self.lang, "dlg_preview"), self)
            dlg.exec()

    # ---------------- 產生
    def generate(self):
        if not self.sources and self.current is None:
            self.logln(T(self.lang, "err_no_image"))
            return
        out_dir = self.out_edit.text().strip()
        if not out_dir:
            self.logln(T(self.lang, "err_no_outdir"))
            return

        sizes = [s for s, cb in self.size_boxes.items() if cb.isChecked()]
        if not sizes:
            sizes = core.DEFAULT_SIZES
        fmt = self.fmt_combo.currentData()
        soften = self.chk_soft.isChecked()

        tol = self.tol_slider.value()
        rows, cols = self.rows_spin.value(), self.cols_spin.value()
        gutter = self.inset_spin.value()
        ratio = self.ratio_slider.value() / 100.0
        do_bg = self.chk_bg.isChecked()
        ink = self.ink_rgb()

        self._save_prefs()

        # 先切圖並規劃檔名，避免同名互相覆蓋
        jobs = [(p, p.stem) for p in self.sources] or [(None, "clipboard")]
        tasks = []
        try:
            for path, _base in jobs:
                if path is not None:
                    with Image.open(path) as im:
                        src = im.convert("RGBA")
                    if self.chk_auto.isChecked():
                        rc, cc = core.detect_grid(src, tol)
                    else:
                        rc, cc = [], []
                else:
                    src = self.current
                    rc, cc = self.row_cells, self.col_cells

                if rc and cc:
                    raw = core.slice_by_cells(src, rc, cc, gutter)
                else:
                    raw = core.slice_grid(src, rows, cols, gutter)
                for t in raw:
                    tasks.append((path, t))
        except Exception as ex:
            self.logln(T(self.lang, "gen_fail", err=ex))
            self.set_status(T(self.lang, "status_fail"))
            return

        max_size = max(sizes)
        ext = ".ico" if fmt == "ico" else ".png"
        # 每個來源依各自的命名規則獨立延續序號，避免不同前綴互相撞名
        seq_next = {}
        for p, _t in tasks:
            key = str(p)
            if key not in seq_next:
                nxt = self.next_seq_for(out_dir, p, max_size, ext)
                start_v = self.seq_start.value()
                if nxt is not None and nxt > start_v:
                    self.logln(T(self.lang, "seq_continued",
                                 a=f"{start_v:03d}", b=f"{nxt:03d}"))
                    seq_next[key] = nxt
                else:
                    seq_next[key] = start_v
        names = []
        for p, _t in tasks:
            key = str(p)
            names.append(self.build_filename(p, 0, max_size,
                                             seq=seq_next[key]))
            seq_next[key] += 1
        dup = len(names) - len(set(names))
        if dup > 0:
            msg = T(self.lang, "err_name_dup", n=dup)
            self.logln(msg)
            InfoDialog("ICON FORGE", msg, self).exec()
            self.set_status(T(self.lang, "status_fail"))
            return

        total = 0
        n = len(tasks)
        self.btn_go.setEnabled(False)
        self.btn_go.begin_busy()
        try:
            out = Path(out_dir)
            out.mkdir(parents=True, exist_ok=True)
            for i, (path, t) in enumerate(tasks):
                master = core.render_tile(t, tol, do_bg, ink,
                                          canvas=core.MASTER, ratio=ratio)
                name = names[i]
                if fmt == "ico":
                    core.write_ico(out / f"{name}.ico", master, sizes, soften)
                else:
                    core.write_png(out / f"{name}.png", master, max_size, soften)
                total += 1
                pct = int((i + 1) * 100 / max(1, n))
                self.btn_go.set_progress((i + 1) / max(1, n))
                self.set_status(T(self.lang, "generating", pct=pct))
                QApplication.processEvents()

            self.out_dir_last = out_dir
            self.logln(T(self.lang, "done_msg", n=total, path=out_dir))
            self.set_status(T(self.lang, "status_done", n=total))
            self.btn_open.setEnabled(True)
        except Exception as ex:
            self.logln(T(self.lang, "gen_fail", err=ex))
            self.set_status(T(self.lang, "status_fail"))
        finally:
            self.btn_go.end_busy()
            self.btn_go.setEnabled(True)
            self.update_go_state()

    def open_out_dir(self):
        d = self.out_dir_last or self.out_edit.text().strip()
        if not d:
            self.logln(T(self.lang, "err_no_outdir"))
            return
        p = Path(d)
        if not p.exists():
            p.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(p.resolve())))

    # ---------------- 拖拽
    def dragEnterEvent(self, e):
        md = e.mimeData()
        if md.hasUrls() or md.hasText() or md.hasImage():
            e.acceptProposedAction()

    def dropEvent(self, e):
        md = e.mimeData()
        if md.hasUrls():
            files = []
            for u in md.urls():
                if not u.isLocalFile():
                    continue
                p = Path(u.toLocalFile())
                if p.is_dir():
                    files.extend(sorted(x for x in p.iterdir()
                                        if x.is_file() and x.suffix.lower() in IMG_EXTS))
                elif p.suffix.lower() in IMG_EXTS:
                    files.append(p)
            if files:
                self.load_paths(files)
                return
        if md.hasImage():
            img = QGuiApplication.clipboard().image()
            if not img.isNull():
                self.current = qimage_to_pil(img)
                self.sources = []
                self.preview.set_image(QPixmap.fromImage(img),
                                       img.width(), img.height())
                self.on_auto_toggled(self.chk_auto.isChecked())
                return
        if md.hasText():
            t = md.text().strip()
            if t.startswith(("http://", "https://")):
                self.load_url(t)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    ico = _icon_path()
    if ico is not None:
        app.setWindowIcon(QIcon(str(ico)))
    w = MainWindow()
    w.centralWidget().installEventFilter(w)
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            base = (Path(sys.executable).parent if getattr(sys, "frozen", False)
                    else Path(__file__).parent)
            (base / "IconForge_error.log").write_text(
                traceback.format_exc(), encoding="utf-8")
        except Exception:
            pass
        raise
