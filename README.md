# IconForge

本文件同時提供繁體中文與 English 兩種說明，可直接跳至 [English](#english-version)。

## 繁體中文

單色極簡圖示製造器。兩個頁籤：提示詞產生器與圖示產生器，介面支援繁體中文與 English。

工具解決的是同一件事的兩端：先用提示詞產生器把想要的圖示描述成可直接餵給生圖模型的文字，再把模型吐出的拼圖切開、去背、統一墨色，輸出成合規的多解析度 ICO 或 PNG。

### 功能總覽

| 模組 | 負責的事 |
| --- | --- |
| 提示詞產生器 | 以 29 種視覺風格加上粗細、端點、圓角、色彩、背景、光影、留白，組裝成中英雙語提示詞，可複製或匯出 |
| 圖示產生器 | 載入拼圖後自動偵測真實分格並切開，逐格去背、改色、柔化，輸出多解析度 ICO 或單張 PNG |
| 介面層 | 自繪無邊框標題列、明暗主題、雙語切換、視窗位置記憶，全程不使用系統原生控件外觀 |

### 頁籤一 · 提示詞產生器

四個區塊由上而下：風格設計、輸出類型、輸出格數、每格物件描述。

#### 風格設計

七個維度共同構成提示詞的共用片段，任一項變更都會反映在輸出結果。

| 維度 | 可選項 |
| --- | --- |
| 視覺風格 | 29 種，見下方清單 |
| 線條粗細 | 細 1.5px／中 2.5px／粗 4px |
| 線條端點 | 平頭／圓頭 |
| 圓角程度 | 直角／微圓／膠囊 |
| 色彩 | 單色純白 `#FFFFFF`／單色深灰 `#2B2B2B`／雙色／全彩／自訂色（可填任意 hex） |
| 背景 | 透明／純黑 `#000000`／純白 `#FFFFFF`／情境色底 |
| 光影 | 無漸層無陰影／輕陰影／內發光 |
| 安全留白 | 滑桿 8%～30%，預設 15% |

視覺風格清單如下，中文介面顯示對應中文名，不混入英文體系名。

| 類別 | 風格 |
| --- | --- |
| 通用表現 | 單色線性、實心剪影、雙色調、扁平彩色、等角立體、玻璃擬態、手繪塗鴉、像素風、擬物 |
| 設計體系 | 材質設計、流暢設計、蘋果系統符號、微軟系統圖示、碳纖設計系統、螞蟻設計圖示、材質符號 |
| 字型與圖示集 | 字型圖示集、框架圖示集、表格圖示集、清晰線性圖示、羽毛線性圖示、磷光圖示集、混音圖示集、英雄圖示集、根基圖示集、章魚圖示集、輕墨圖示集、伊娃圖示集、線性讚圖示集 |

每個風格都帶有自己的網格與線寬基準（例如材質設計為 24px 網格配 2px 線寬、碳纖設計系統為 16px 網格配 1px 線寬），會一併寫進提示詞，避免只靠風格名稱導致模型自由發揮。

#### 輸出類型

三種模式的差異在於如何組合描述：

| 類型 | 行為 |
| --- | --- |
| 圖示集（多格同一風格） | 多個物件共用一套風格片段，適合一次產出一整套同調圖示 |
| 單一 App 圖示 | 只取第一格描述，輸出單一 App 圖示提示詞，指定 1024×1024 圓角方形畫布 |
| 純提示詞文字 | 逐格輸出獨立提示詞，便於逐條取用 |

#### 輸出格數

預設提供 1×1、1×2、2×2、3×3、4×4 五個快捷鍵，也可自訂列數與欄數，範圍各為 1～8。調整格數後，下方的描述輸入框會即時增減，已填內容按位置保留。

#### 描述與組裝

- 每格填一個簡短物件名稱（例如「搜尋」「設定」），留空的格會被略過，不會產生多餘提示詞
- 批次貼上會讀取剪貼簿，一行一個描述，依序填入各格
- 組裝方式可選合併成單一提示詞，或每格獨立成條

輸出區分成左右兩個窗格，左為 English、右為當前語言，兩份同時產出，方便分別投餵不同模型。共用片段結尾會自動附上負面約束（避免漸層、投影、照片質感、文字、浮水印、斜角、雜訊），減少模型加上不必要的裝飾。

#### 複製與匯出

複製按鈕取當前語言窗格的內容，該窗格為空時退回英文窗格。

匯出支援三種格式：

| 格式 | 內容 |
| --- | --- |
| TXT | 英文提示詞與當前語言提示詞依序串接 |
| JSON | 完整風格參數（風格、粗細、端點、圓角、色彩、背景、光影、留白、輸出類型、組裝方式）加雙語提示詞陣列 |
| CSV | 三欄表格：編號、英文提示詞、當前語言提示詞，採 UTF-8 BOM，Excel 直接開啟不亂碼 |

### 頁籤二 · 圖示產生器

版面分為來源圖與輸出預覽（上下）以及右側參數欄，參數分四段：來源、網格切分、處理、輸出。

#### 來源

四種載入方式：選擇檔案（可多選）、選擇資料夾、貼上剪貼簿圖片或圖片網址（Ctrl+V）、直接把圖片或資料夾拖進視窗。也可在網址輸入框貼上圖片連結後按 Enter 下載載入。多檔載入時預覽第一個，其餘依序參與批次產生。

輸入素材的建議寫在面板上，因為後續處理是建立在「單色圖形＋純色底」的前提上：

- 首選透明背景 PNG，或純黑／純白底色的單色圖形
- AI 出圖建議純黑背景配純白圖形，不要漸層、不要陰影
- 多色照片類圖片會被壓成單一墨色的剪影，細節會消失

#### 網格切分

兩種切法可搭配使用：

- 快捷格數 1×1、2×2、3×3、4×4、5×5，或手動指定列數與欄數（各 1～24）
- 自動偵測網格：以底色差異產生遮罩，再做行、列投影找出圖形的真實包圍帶，據此決定分格邊界。非等分的拼圖（例如 3×3 但每格間距不一致）也能正確切開；偵測失敗時自動回退為等分切分，並在日誌說明
- 內縮：每格四周向內裁掉的像素，範圍 0～300，用來去除格間殘留的留白或描邊

面板會即時顯示目前將產生幾個圖示，方便確認格數是否合理。

#### 處理參數

| 參數 | 作用 |
| --- | --- |
| 自動去背 | 從圖片四邊取樣估算底色（量化後取眾數），再把接近底色的像素轉為透明 |
| 容差 | 4～120，預設 40。像素與底色差異在此範圍內即被去除；邊緣殘留暗邊時調高，吃到底色時調低 |
| 邊緣柔化 | 對透明通道做極輕的高斯模糊，抑制小尺寸下的階梯狀鋸齒 |
| 圖形佔比 | 50%～92%，預設 70%。圖形最大邊佔正方形畫布的比例，約 70% 可留下 15% 安全邊界 |

#### 圖示顏色

四檔可選，對應不同的使用場景：

| 選項 | 說明 |
| --- | --- |
| 維持原色 | 不去改色，只保留去背後的原輪廓與配色 |
| 白色 | 全部圖形壓成純白，適合深色底或疊在圖片上 |
| 黑色 | 全部圖形壓成純黑，適合淺色介面 |
| 單色 | 自行指定任意色值，點色塊開啟內建色板 |

色板為程式內建，提供 20 個常用色格、hex 色值輸入與即時預覽，不呼叫系統原生色彩對話框，因此不會出現與整體介面風格脫節的視窗外觀。改色只替換可見像素的顏色，透明度輪廓完全保留，所以線條粗細與抗鋸齒邊緣不受影響。

#### 輸出格式與尺寸

- ICO 多解析度：單一檔案內嵌多個尺寸幀，可勾選 256、128、96、64、48、40、32、24、20、16，預設勾選 256、128、64、48、32、24、16
- PNG 單張：輸出所勾選尺寸中最大的一個

寫檔策略上，256 幀採用 PNG 壓縮，其餘尺寸採 32bpp BMP 幀，兼顧檔案大小與 Windows 各版本的相容性。

#### 檔名組成

六個部件可獨立勾選啟用，順序固定：

| 部件 | 取值 |
| --- | --- |
| 資料夾 | 來源圖所在資料夾的名稱 |
| 日期 | 來源檔案的建立日期，格式 `YYYYMMDD` |
| 來源檔名 | 來源檔名的主檔名 |
| 前綴 | 自訂文字，例如 `app` |
| 流水號 | 三位數字，起始值可調 |
| 尺寸 | 該檔輸出的像素尺寸 |

主體部件之間以底線連接。前綴與後綴的連接符不自動插入，需要時分別勾選「前綴後加上 -」與「後綴前加上 -」。面板下方會即時顯示範例檔名，改參數就能立刻看到結果。

#### 流水號延續

輸出資料夾若已有符合目前命名規則的檔案，程式會在產生前掃描該資料夾，找出同一規則下的最大流水號，從下一號接續。例如規則設定為 `AIcraft-` 加流水號、起點 001，而資料夾已有 `AIcraft-001` 至 `AIcraft-010`，這次就從 `AIcraft-011` 開始，舊檔不會被覆蓋。

判定方式是先把序號換成一個不可能出現的探測值，用目前規則組出樣本檔名，再以此定位序號段並轉成正則，只匹配結構完全相同的檔名，資料夾裡其他命名的檔案不會干擾判斷。多個來源混合產生時，每個來源依各自的命名規則獨立接續，不同前綴不會互相撞號。當設定的起始值本來就高於既有最大號時不觸發延續。

#### 同名保護

產生前會先檢查這一批的所有輸出檔名，若有重複（例如未勾選流水號又載入多張同名圖），會以內建提示框告知重複數量並中止，不會靜默覆蓋既有檔案。

#### 預覽與產生

來源圖與輸出結果都有預覽，透明區域以棋盤格呈現，便於判斷去背是否乾淨。輸出區以格狀排列，點選任一格可在上方放大檢視，雙擊可另開預覽視窗。下方日誌區會記錄網格偵測結果、流水號延續、寫入數量與錯誤訊息。

產生鈕的行為隨狀態變化：

- 沒有來源圖，或參數與上次產生完全相同時反灰不可按，避免重複寫出同一批檔案
- 產生期間底部會隨進度填充並顯示百分比
- 按鈕文字顏色依當下底色亮度自動在深淺之間切換，反灰或跑進度時仍然清楚可讀

完成後可按「開啟資料夾」直接在檔案總管中定位輸出目錄。

### 介面與偏好

- 標題列為自繪，包含語言切換（繁體中文／English）、明暗主題切換、最小化、最大化／還原、關閉
- 所有下拉、滑桿、勾選框、按鈕、色板、提示框皆為自繪，外觀一致，不依賴作業系統原生控件
- 視窗會記住上次的位置與尺寸，下次啟動自動還原；若該座標已不在任何螢幕範圍內（例如拔掉外接螢幕），會忽略並回到預設位置
- 預設視窗尺寸 1180×840，最小可縮至 1040×660
- 滑桿與格數、起始值等數值框不會被滾輪誤改，需先聚焦才回應滾輪

### 影像處理說明

以下幾點決定了小尺寸圖示的乾淨程度，屬於內部實作，供排查問題時參考。

- 超取樣構圖：切出的每一格先去背、改色，再等比放到 1024×1024 的透明母版上居中構圖，之後所有尺寸都由這個母版降下來
- 階梯降採樣：由 1024 往目標尺寸縮放時逐級折半，每一步都只做小比例縮放，避免一次性大比例縮小造成的鋸齒與振鈴
- 邊緣柔化：只在最後一級對透明通道做亞像素級的極輕模糊（大尺寸約 0.4px、小尺寸約 0.25px），僅用於削平硬跳變，不會讓圖形發虛
- 底色估算：從四邊等距取樣、以 8 為單位量化後取眾數，因此底色略有不均勻或有細微雜訊時仍能穩定判斷

### 系統需求

- Windows 10／11（macOS、Linux 亦可執行，需自行安裝對應的 Python 與 Qt 相依套件）
- Python 3.9 以上
- 相依套件：PySide6 6.5 以上、Pillow 10.0 以上

### 安裝與執行

本程式不綁定安裝位置，解壓到任何資料夾都能執行，例如桌面、D 槽或隨身碟。

#### 方式一：使用打包好的 exe

1. 解壓縮整包到任意資料夾。
2. 直接雙擊 `IconForge.exe`。
3. 不需安裝 Python，不需系統管理員權限。

#### 方式二：從原始碼執行

1. 安裝 Python 3.9 以上，安裝時勾選 `Add python.exe to PATH`。
2. 解壓縮整包到任意資料夾。
3. 雙擊 `run.bat`。首次執行會自動建立 `.venv` 虛擬環境並安裝相依套件，需要連網，約一到三分鐘，之後啟動只要數秒。
4. 若所在環境無法寫入程式資料夾（例如唯讀磁碟），請改在可寫入的資料夾解壓後再執行。

也可以在命令列手動執行：

```
pip install -r requirements.txt
python main.py
```

若啟動時閃退看不到原因，改用 `run_debug.bat`，它以主控台模式執行並保留錯誤輸出，關閉後若存在 `IconForge_error.log` 也會提示查看。

### 設定檔位置

設定不會寫在程式資料夾，而是存放在使用者設定目錄：

- Windows：`%APPDATA%\IconForge\IconForge.ini`
- macOS／Linux：`~/.config/IconForge/IconForge.ini`

首次啟動不會產生任何檔案，只有當你實際調整過參數或語言、程式關閉時才會寫入。會保存的項目包括語言、主題、輸出資料夾、容差、圖形佔比、去背開關、圖示顏色、邊緣柔化、內縮值、檔名各部件與前綴、流水號起始值，以及視窗位置與尺寸。

### 更新方式

把新版本解壓覆蓋到原本的資料夾即可。程式檔案會被替換，設定檔不在程式資料夾內，因此語言、輸出資料夾、容差等偏好都會保留。

若想完全重置，刪除上述 `IconForge.ini` 再啟動即可。

### 打包 exe

確定要發布時，雙擊 `build_exe.bat`，會自動完成以下流程：

1. 檢查 Python 環境，找不到時提示安裝方式
2. 建立或沿用 `.venv`
3. 安裝相依套件與 PyInstaller
4. 清理舊的 `build`、`dist` 與 spec 檔
5. 打包成單檔 `dist\IconForge.exe`，並把 `app.ico` 一併帶入作為視窗圖示

打包完成後，`dist` 資料夾即為可發布內容。若套件安裝階段因網路中斷失敗，腳本會提示改用鏡像的完整指令，複製貼上即可重試。

`build.bat` 是同流程的精簡版，用於只在本機驗證打包結果的情境。

### 環境診斷

遇到啟動失敗或功能異常時，雙擊 `diagnose.bat`，它會依序檢查並輸出結果：

1. `.venv` 是否存在
2. Python 版本
3. PySide6 是否可正常匯入
4. `main.py` 是否可匯入（語法或相依問題會顯示 traceback）
5. `core.py` 的影像管線是否可用（實際跑一次渲染）
6. `dist\IconForge.exe` 是否已產出

把畫面內容整段回報即可定位問題。

### 目錄結構

```
main.py            介面層：視窗、兩個頁籤、自繪控件、提示詞組裝
core.py            影像處理核心（純 Pillow，不依賴 UI）
requirements.txt   相依套件
run.bat            從原始碼啟動（首次自動建立環境）
run_debug.bat      主控台模式啟動，用於查看錯誤
build.bat          精簡版打包腳本
build_exe.bat      正式打包單檔 exe
diagnose.bat       環境自我診斷
pack_source.bat    打包原始碼壓縮檔
app.ico            應用程式圖示
LICENSE            授權條款
```

### 授權

MIT License，詳見 `LICENSE`。

## English Version

A monochrome minimalist icon builder. Two tabs: a prompt builder and an icon builder. The interface supports English and Traditional Chinese.

The tool covers both ends of the same job: the prompt builder turns a description into text you can feed straight to an image generation model, and the icon builder takes the resulting sprite sheet, slices it, keys out the background, unifies the ink colour, and exports a compliant multi-resolution ICO or PNG.

### What it covers

| Module | Responsibility |
| --- | --- |
| Prompt builder | Combines 29 visual styles with stroke, cap, corner, colour, background, lighting and safe margin into bilingual prompts, ready to copy or export |
| Icon builder | Loads a sprite sheet, detects the real cell boundaries, slices, keys out background, recolours, softens, and exports multi-resolution ICO or single PNG |
| Interface | Custom-drawn frameless title bar, light/dark theme, bilingual switching, window geometry memory, no OS-native widget styling anywhere |

### Tab 1 · Prompt Builder

Four blocks from top to bottom: visual style, output type, cell count, cell descriptions.

#### Visual style

Seven dimensions form the shared fragment of every prompt. Changing any of them is reflected in the output.

| Dimension | Options |
| --- | --- |
| Visual style | 29 styles, listed below |
| Stroke weight | Thin 1.5px / Medium 2.5px / Bold 4px |
| Line cap | Butt / Round |
| Corners | Sharp / Soft / Pill |
| Colour | Pure white `#FFFFFF` / Dark gray `#2B2B2B` / Two-tone / Full colour / Custom hex |
| Background | Transparent / Pure black `#000000` / Pure white `#FFFFFF` / Context tint |
| Lighting | Flat (no gradient, no shadow) / Soft shadow / Inner glow |
| Safe margin | Slider 8%–30%, default 15% |

The style list follows, shown with matching names in the current interface language.

| Category | Styles |
| --- | --- |
| General expression | Monochrome line, Solid silhouette, Duotone, Flat colour, Isometric 3D, Glassmorphism, Hand-drawn doodle, Pixel art, Skeuomorphic |
| Design systems | Material Design, Fluent Design, Apple SF Symbols, Windows Segoe MDL2, Carbon Design System, Ant Design Icons, Material Symbols |
| Type and icon sets | Font Awesome, Bootstrap Icons, Tabler Icons, Lucide Icons, Feather Icons, Phosphor Icons, Remix Icon, Heroicons, Radix Icons, Octicons, Iconoir, Eva Icons, Line Awesome |

Each style carries its own grid and stroke baseline (Material Design is a 24px grid with 2px stroke, Carbon is a 16px grid with 1px stroke, and so on). That baseline is written into the prompt so the model does not improvise.

#### Output type

The three modes differ in how descriptions are assembled.

| Type | Behaviour |
| --- | --- |
| Icon set (multi-cell, one style) | Several objects share one style fragment, suited to producing a consistent set in one pass |
| Single app icon | Uses only the first description and targets a 1024×1024 rounded-square canvas |
| Prompt text only | Emits one independent prompt per cell, convenient to use one at a time |

#### Cell count

Presets cover 1×1, 1×2, 2×2, 3×3 and 4×4, and you can set rows and columns manually from 1 to 8 each. Changing the count adds or removes description fields immediately, keeping what was already typed in place.

#### Descriptions and assembly

- Each cell takes one short object name, for example "search" or "settings". Empty cells are skipped and produce no prompt.
- Paste list reads the clipboard, one description per line, and fills the cells in order.
- Assembly either merges everything into one prompt or emits one prompt per cell.

The output area has two panes side by side: English on the left and the current language on the right. Both are produced at once, so you can feed different models separately. The shared fragment ends with negative constraints (no gradient, drop shadow, photo texture, text, watermark, bevel or noise) to keep models from adding unwanted decoration.

#### Copy and export

The copy button takes the current-language pane and falls back to the English pane when that one is empty.

Export supports three formats.

| Format | Contents |
| --- | --- |
| TXT | English prompts followed by current-language prompts |
| JSON | Full style parameters (style, stroke, cap, corners, colour, background, lighting, safe margin, output type, assembly) plus both prompt arrays |
| CSV | Three columns: index, English prompt, current-language prompt, saved as UTF-8 with BOM so Excel opens it without mojibake |

### Tab 2 · Icon Builder

The layout is source image and output preview stacked on the left, with a parameter column on the right split into four sections: source, grid slicing, processing, output.

#### Source

Four ways to load: choose files (multi-select), choose a folder, paste a clipboard image or image URL (Ctrl+V), or drag an image or folder onto the window. You can also paste an image link into the URL field and press Enter to download it. With multiple files, the first is previewed and the rest join the batch.

The input guidance sits on the panel, because everything downstream assumes a single-colour glyph on a flat background:

- Prefer a transparent PNG, or a single-colour glyph on pure black or pure white.
- For AI output, use a pure black background with a pure white shape, no gradient and no shadow.
- Multi-colour photos are flattened into a single-colour silhouette and lose their detail.

#### Grid slicing

Two slicing modes can be combined:

- Presets 1×1, 2×2, 3×3, 4×4 and 5×5, or manual rows and columns from 1 to 24 each.
- Auto-detect grid: builds a mask from the difference against the background colour, then projects it onto rows and columns to find the real glyph bands and derive cell boundaries. Uneven sheets, for example 3×3 with irregular spacing, still slice correctly. When detection fails it falls back to even slicing and says so in the log.
- Inset trims pixels inward on each cell edge, from 0 to 300, to remove leftover padding or strokes between cells.

The panel shows how many icons the current settings will produce, so you can confirm the cell count before generating.

#### Processing

| Parameter | Effect |
| --- | --- |
| Auto-remove background | Samples the four borders, quantises and takes the mode as background colour, then keys out pixels close to it |
| Tolerance | 4–120, default 40. Pixels within this distance from the background are removed. Raise it when a dark halo remains, lower it when the glyph is being eaten |
| Soften edges | A very light Gaussian blur on the alpha channel to suppress stair-stepping at small sizes |
| Glyph ratio | 50%–92%, default 70%. How much of the square canvas the glyph spans; around 70% leaves a 15% safe margin |

#### Icon colour

Four choices for different situations.

| Option | Description |
| --- | --- |
| Keep original | No recolouring, keeps the original palette after background removal |
| White | Flattens every glyph to pure white, good for dark backgrounds or overlays |
| Black | Flattens every glyph to pure black, good for light interfaces |
| Custom | Any colour you pick from the built-in palette |

The palette is drawn in-app and offers 20 preset swatches, a hex input and a live preview. It never opens the OS-native colour dialog, so no foreign-looking window appears. Recolouring replaces only the visible pixels and keeps the alpha contour intact, so stroke weight and anti-aliased edges are preserved.

#### Output format and sizes

- Multi-resolution ICO: one file holding several size frames. Sizes 256, 128, 96, 64, 48, 40, 32, 24, 20 and 16 are selectable, with 256, 128, 64, 48, 32, 24 and 16 enabled by default.
- Single PNG: writes the largest of the selected sizes.

For compatibility, the 256 frame is stored as compressed PNG and the smaller frames as 32bpp BMP, which balances file size against support across Windows versions.

#### Filename parts

Six parts can be toggled independently, in a fixed order.

| Part | Value |
| --- | --- |
| Folder | Name of the folder holding the source image |
| Date | Source file creation date as `YYYYMMDD` |
| Source name | Base name of the source file |
| Prefix | Custom text such as `app` |
| Index | Three-digit number with an adjustable start |
| Size | Pixel size of that output |

The main parts are joined with underscores. Separators around the prefix and suffix are never inserted automatically; tick "Add - after prefix" or "Add - before suffix" when you want them. An example filename is shown live under the panel, so every parameter change is visible immediately.

#### Numbering continuation

If the output folder already holds files that match the current naming rule, the program scans it before generating, finds the highest index under that same rule, and continues from the next number. With the rule set to `AIcraft-` plus an index starting at 001 and files `AIcraft-001` through `AIcraft-010` already present, this run writes `AIcraft-011` onward and leaves the old files untouched.

Detection works by substituting an index value that cannot occur, building a sample filename from the current rule, locating the index segment, and turning it into a regex that only matches identically structured names, so other files in the folder cannot skew the result. When several sources are mixed in one batch, each source continues independently under its own rule, so different prefixes never collide. If the configured start is already higher than the existing maximum, no continuation happens.

#### Name collision guard

Before generating, every output filename in the batch is checked. If duplicates exist, for instance multiple same-named sources with the index part disabled, a built-in dialog reports how many collide and aborts, so nothing is overwritten silently.

#### Preview and generation

Both the source and the output have previews, with transparency shown against a checkerboard so background removal is easy to judge. The output area is a grid; click a cell to enlarge it above, double-click to open it in a separate preview window. The log below records grid detection, numbering continuation, how many files were written, and any errors.

The Generate button responds to state:

- It stays disabled when there is no source, or when the parameters match the previous run exactly, preventing accidental duplicate writes.
- While running, the bottom fills with progress and shows a percentage.
- The label colour switches between light and dark according to the background luminance, staying readable when disabled or mid-progress.

When finished, Open Folder jumps straight to the output directory in File Explorer.

### Interface and preferences

- The title bar is custom drawn and holds the language switch (English / Traditional Chinese), the light/dark toggle, minimise, maximise/restore and close.
- Every combo box, slider, checkbox, button, palette and dialog is custom drawn for a consistent look, with no reliance on OS-native controls.
- The window remembers its last position and size and restores them on next launch. If that spot is no longer on any screen, for example after unplugging an external monitor, it is ignored and the default is used.
- The default window size is 1180×840 and it can shrink to 1040×660.
- The mouse wheel does not change combo or numeric values by accident; a control must be focused first.

### How images are processed

These details decide how clean small sizes look. They are internal, and useful when diagnosing output.

- Supersampled master: each sliced cell is background-keyed and recoloured, then placed centred on a 1024×1024 transparent master, and every size is derived from that master.
- Stepped downsampling: going from 1024 to the target size halves the image repeatedly, so each step is a small ratio and the aliasing and ringing of one big jump never appear.
- Edge softening: only the final step applies a sub-pixel Gaussian blur to the alpha channel, about 0.4px at large sizes and 0.25px at small ones, enough to flatten hard steps without making the glyph look soft.
- Background estimation: samples evenly along the four borders, quantises to steps of 8 and takes the mode, so slightly uneven or noisy backgrounds still resolve reliably.

### Requirements

- Windows 10/11 (macOS and Linux work too, but you install Python and the Qt dependencies yourself)
- Python 3.9 or newer
- Dependencies: PySide6 6.5 or newer, Pillow 10.0 or newer

### Install and run

The program is not tied to an install location. Unzip it anywhere, for example the desktop, a D: drive folder or a USB stick.

#### Option 1: prebuilt exe

1. Unzip the whole package into any folder.
2. Double-click `IconForge.exe`.
3. No Python installation and no administrator rights required.

#### Option 2: from source

1. Install Python 3.9 or newer and tick `Add python.exe to PATH` during setup.
2. Unzip the whole package into any folder.
3. Double-click `run.bat`. On first run it creates a `.venv` virtual environment and installs dependencies, which needs internet access and takes one to three minutes; later launches take a few seconds.
4. If the folder is read-only, unzip somewhere writable and run from there.

You can also do it by hand on the command line:

```
pip install -r requirements.txt
python main.py
```

If it closes instantly without a visible reason, run `run_debug.bat` instead. It starts in console mode and keeps the error output; if `IconForge_error.log` exists afterwards, the script tells you where to look.

### Settings location

Settings are not written into the program folder. They live in the user configuration directory:

- Windows: `%APPDATA%\IconForge\IconForge.ini`
- macOS/Linux: `~/.config/IconForge/IconForge.ini`

Nothing is created on first launch. The file is written when you have actually changed parameters or the language and the program closes. It stores language, theme, output folder, tolerance, glyph ratio, background removal, icon colour, edge softening, inset, filename parts and prefix, index start, and the window geometry.

### Updating

Unzip a new version over the existing folder. Program files are replaced, and since the settings file lives outside the program folder, your language, output folder, tolerance and other preferences survive.

To reset completely, delete `IconForge.ini` and start the program again.

### Building the exe

When you are ready to publish, double-click `build_exe.bat`. It runs the following steps.

1. Checks the Python environment and explains how to install it when missing
2. Creates or reuses `.venv`
3. Installs runtime dependencies, then PyInstaller and its hooks package
4. Verifies the PyInstaller toolchain is self-consistent and repairs it if not
5. Cleans the old `build`, `dist` and spec files
6. Builds a single-file `dist\IconForge.exe` with `app.ico` embedded as the window icon

When it finishes, the `dist` folder is what you publish. If dependency installation fails on a flaky network, the script prints the full command with a mirror so you can paste and retry.

Step 4 exists because a stale PyInstaller combined with a newer `pyinstaller-hooks-contrib` fails at runtime with `ModuleNotFoundError: No module named '_pyi_rth_utils'`, because the runtime hook imports a helper package only newer PyInstaller ships. The check catches that pairing before the build and reinstalls both packages when it does not match.

`build.bat` is the shorter version of the same flow, for verifying a local build.

### Diagnostics

If startup fails or something misbehaves, double-click `diagnose.bat`. It checks and prints, in order:

1. Whether `.venv` exists
2. The Python version
3. Whether PySide6 imports cleanly
4. Whether `main.py` imports, with a traceback when there is a syntax or dependency problem
5. Whether the `core.py` image pipeline works, by running one real render
6. Whether `dist\IconForge.exe` has been produced

Send the whole output back and the problem can be located quickly.

### Project layout

```
main.py            Interface: windows, two tabs, custom widgets, prompt assembly
core.py            Image processing core (pure Pillow, no UI dependency)
requirements.txt   Dependencies
run.bat            Launch from source (creates .venv on first run)
run_debug.bat      Launch in console mode to see errors
build.bat          Short build script
build_exe.bat      Full single-file exe build with toolchain check
diagnose.bat       Environment self-check
pack_source.bat    Pack the source archive
app.ico            Application icon
LICENSE            License text
```

### License

MIT License, see `LICENSE`.
