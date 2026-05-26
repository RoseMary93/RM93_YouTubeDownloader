# RM93 YouTube 音樂下載器

一個使用 Kivy 和 yt-dlp 開發的圖形化 YouTube 音樂下載工具，支援多種音訊格式和音量正規化功能。

## 功能特性

### 🎵 下載功能
- **多格式支援**
  - `MP3-vol`: 192kbps MP3（自動音量正規化至 -8dBFS）
  - `MP3`: 192kbps MP3
  - `MP3-HQ`: 320kbps 高品質 MP3
  - `MP4`: 影片下載

- **音訊處理**
  - 自動下載和嵌入專輯封面
  - 保留原始音訊元數據（藝人、標題等）
  - 支援三種音量預設（-15dBFS、-10dBFS、-5dBFS）
  - 即時音量檢測（LUFS）

- **使用者介面**
  - 簡潔友好的 Kivy GUI
  - 即時下載進度顯示
  - 一鍵開啟下載資料夾

### 🔧 技術特點
- 基於 yt-dlp（youtube-dl 的現代化分支）
- 使用 FFmpeg 進行音訊處理
- 多執行緒設計，不阻斷使用者介面

## 系統需求

### 必需軟體
- **Python 3.10+**
- **FFmpeg** 及 **FFprobe**
  - 需要支援 libmp3lame 編碼
  - [官方下載](https://ffmpeg.org/download.html)
  - 或使用 yt-dlp 提供的構建版本

### Python 依賴
```bash
pip install -r requirements.txt
```

相關套件：
- `kivy` - 使用者介面框架
- `yt-dlp` - YouTube 下載引擎
- `ffmpeg-python` - FFmpeg 介面（可選）

## 安裝和使用

### 1. 克隆或下載專案

```bash
cd RM93_YouTubeDownloader
```

### 2. 安裝依賴

```bash
pip install kivy yt-dlp
```

### 3. FFmpeg 配置

**✅ FFmpeg 已經包含** - `ffmpeg_bin` 資料夾中已包含 `ffmpeg.exe`、`ffplay.exe` 和 `ffprobe.exe`。

無需額外配置，程式會自動使用本地 FFmpeg。

或者，若要使用系統安裝的 FFmpeg，可在系統環境變數 PATH 中新增 FFmpeg 路徑。

### 4. 執行程式

```bash
python RM93_YouTubeDownloader.py
```

### 5. 使用步驟

1. **輸入 YouTube URL**
   - 貼上完整的 YouTube 影片 URL
   - 例：`https://www.youtube.com/watch?v=xxxxx`

2. **選擇格式**
   - `MP3-vol`: 推薦（自動正規化音量）
   - `MP3`: 標準 192kbps
   - `MP3-HQ`: 高品質 320kbps
   - `MP4`: 保留原始影片

3. **點擊下載**
   - 程式會自動下載並處理檔案
   - 下載位置：`~/Downloads/RM93_Music/`

4. **音量調整**（可選）
   - 若選擇 `MP3-vol`，程式會自動正規化音量至 -8dBFS
   - 若要手動調整，可使用「Choose File」按鈕選擇 MP3 檔案
   - 點擊預設按鈕（Quiet、Medium、Loud）調整音量

## 問題排除

### ❌ 常見錯誤

#### 1. "yt-dlp 套件未找到"
```
ModuleNotFoundError: No module named 'yt_dlp'
```

**解決方案：**
```bash
pip install --upgrade yt-dlp
```

> **重要提示**：YouTube 經常變更結構，yt-dlp 需要定期更新以保持相容性。若下載失敗，請先更新：
```bash
pip install --upgrade yt-dlp
```

#### 2. "FFmpeg 未找到"
```
Error: FFmpeg not found
```

**解決方案：**
- ✅ 本專案已包含 FFmpeg，通常無需額外配置
- 檢查 `ffmpeg_bin` 資料夾中是否存在 `ffmpeg.exe`
- 或在系統 PATH 環境變數中新增系統安裝的 FFmpeg 路徑

**快速測試：**
```bash
ffmpeg -version
```

若自動檢測失敗，可[手動下載 FFmpeg](https://ffmpeg.org/download.html)至 `ffmpeg_bin` 目錄

#### 3. "無法下載 YouTube 影片"

**可能原因：**
- yt-dlp 版本過舊
- YouTube 已變更 API
- 網路連線問題
- 影片受地理限制或已刪除

**解決方案：**
```bash
# 更新 yt-dlp 到最新版本
pip install --upgrade yt-dlp

# 查看詳細錯誤信息
python RM93_YouTubeDownloader.py --verbose
```

#### 4. "無法檢測音量" 或 "音量正規化失敗"

**可能原因：**
- FFprobe 未正確安裝
- 下載的音訊檔案格式不相容

**解決方案：**
```bash
# 檢查 FFprobe 是否可用
ffprobe -version

# 重新下載相同影片
# 程式會自動重試
```

#### 5. 程式無回應或當機

**解決方案：**
- 關閉程式後清空下載資料夾中的臨時檔案
- 重新啟動程式
- 嘗試下載不同的 YouTube 影片

### ⚠️ 下載失敗後的恢復

1. 檢查 `~/Downloads/RM93_Music/` 中是否有不完整的檔案
2. 刪除任何 `.part` 或 `_` 結尾的檔案
3. 清除快取：`pip cache purge`
4. 更新 yt-dlp：`pip install --upgrade yt-dlp`
5. 重新嘗試下載

### 🌐 網路問題

若遇到連線超時或被拒絕：

- 檢查網路連線
- 嘗試更換 DNS
- 考慮使用代理：在程式中新增 `--proxy` 參數
- 等待稍後再試（YouTube 可能暫時限制請求）

## 法律聲明 ⚖️

### 重要訊息

**本軟體僅提供作為教育與技術演示之用。**

#### YouTube 服務條款

根據 YouTube 服務條款第 9 節：
- 用戶不得「下載」內容，除非获得明確授權
- 用戶不得透過非個人和非商業用途使用服務
- 不得透過自動化工具存取服務（需符合特定例外條款）

#### 使用者責任

使用本軟體下載 YouTube 內容時：
- **您需承擔所有法律責任**
- 確保您有權下載所選內容
- 尊重創作者的著作權和知識產權
- 不得用於商業目的或公開發佈
- 遵守當地法律法規

#### yt-dlp 授權

- **主要授權**：Unlicense（公共領域）
- **某些版本**包含 GPLv3+ 代碼
- **完全開源**：可檢查並審計程式碼

#### 建議用途

✅ **允許的用途**
- 下載自己上傳的內容進行備份
- 下載創作者明確允許下載的內容
- 下載公開領域內容
- 下載您購買的受限內容
- 個人離線觀看

❌ **不允許的用途**
- 下載受著作權保護的內容進行發佈或販售
- 下載用於商業目的
- 大規模下載以重新上傳
- 侵犯創作者權利

## 更新和維護

### yt-dlp 更新

YouTube 經常變更其平台，yt-dlp 團隊會持續更新以適應這些變化。

**定期更新 yt-dlp：**
```bash
pip install --upgrade yt-dlp
```

**檢查版本：**
```bash
pip show yt-dlp
```

### 建議更新頻率
- **每月一次**：用於正常使用
- **立即更新**：若遇到下載失敗

## 專案結構

```
RM93_YouTubeDownloader/
├── RM93_YouTubeDownloader.py    # 主程式
├── LICENSE.md                    # 授權聲明
├── README.md                     # 本檔案
├── YT_DL.ico                     # 程式圖示
├── fonts/                        # 繁體中文字型
│   └── NotoSansTC-Medium.ttf     # ✅ 已包含
└── ffmpeg_bin/                   # FFmpeg 工具
    ├── ffmpeg.exe                # ✅ 已包含
    ├── ffplay.exe                # ✅ 已包含
    └── ffprobe.exe               # ✅ 已包含
```

## 作為作品集展示

本專案展示了以下技術技能：

### 🎯 核心技能
- **GUI 框架**：Kivy 跨平台應用開發
- **音訊處理**：FFmpeg 整合與 LUFS 檢測
- **API 整合**：yt-dlp 媒體下載庫使用
- **多執行緒**：非同步 UI 操作
- **系統整合**：檔案系統、子程序管理

### 🔍 代碼特色
- 正規表達式進行檔案名稱清理
- 複雜的 FFmpeg 命令列組合
- 中文 UI 支援和文本處理
- 錯誤處理和復原邏輯
- 模糊匹配進行檔案探測

### 📊 應用特色
- 使用者友好的圖形介面
- 實時進度回饋
- 軟體無故障設計
- 國際化支援

## 反饋與建議
如有任何問題或改進建議，歡迎聯繫作者。

## 相關資源

- [yt-dlp 官方倉庫](https://github.com/yt-dlp/yt-dlp)
- [FFmpeg 官方網站](https://ffmpeg.org/)
- [Kivy 文檔](https://kivy.org/doc/stable/)
- [YouTube 服務條款](https://www.youtube.com/t/terms)

## 常見問題

**Q: 我可以商業化使用本軟體嗎？**

A: 不可以。根據授權條款和 YouTube ToS，本軟體僅供個人學習和非商業用途使用。

**Q: 能下載受保護或私密影片嗎？**

A: 不能。本軟體只能下載公開影片。下載受保護內容可能違反法律。

**Q: 為什麼某些影片無法下載？**

A: 可能原因包括：
- 影片地理限制
- 影片已刪除或私密
- yt-dlp 版本過舊
- YouTube 更新了平台

更新 yt-dlp 通常能解決大多數問題。

**Q: 下載的檔案會包含水印嗎？**

A: 不會。程式下載的是原始音訊/影片檔案，不會新增任何水印。

## 授權
**Personal Use License** — 僅供個人學習和研究使用

本專案採用**個人使用授權**，具體條款詳見 [LICENSE.md](LICENSE.md)

---

版本: 1.0.0
最後更新: 2026 年 5 月 26 日
開發者: Jing ( RoseMary93 )

**免責聲明**：本軟體按「原樣」提供。使用者需自行承擔所有法律責任。作者不對因使用本軟體而造成的任何損失或損害負責。
