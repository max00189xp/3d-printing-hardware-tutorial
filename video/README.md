# 3D 列印機原理｜從一捲線材到立體成品

[播放 1080p 教學影片](3D列印機原理_從一捲線材到立體成品.mp4) · [繁體中文字幕](字幕/3D列印機原理_從一捲線材到立體成品.srt) · [搭配講義](../v2/index.html)

全片約 5 分 33 秒。影片已包含臺灣華語合成旁白和繁體中文字幕。直接播放 MP4 即可，SRT 另存供剪輯使用。

| 時間 | 課堂內容 |
| --- | --- |
| 00:00 | 觀察花瓶逐層成形 |
| 00:13 | 沿著橘色線材認識機器構造 |
| 00:46 | 擠出頭剖面、三軸相對移動與換層 |
| 01:55 | 從模型到成品的六個步驟 |
| 02:23 | 切片預覽中的外殼與填充 |
| 03:02 | 比較 PLA、PETG、ABS 和 TPU |
| 03:29 | 辨認六種列印問題與檢查方向 |
| 04:38 | 三題課堂複習，每題留約三秒思考時間 |
| 05:20 | 回看花瓶的成形過程 |

## 在 Windows 重建影片

在這個資料夾的 PowerShell 7 執行下列指令。製作環境使用 Microsoft Yating 臺灣華語語音、Noto Sans TC、Windows Media Foundation，以及已安裝 Pillow、NumPy 和 OpenCV 的 Python。重建會重新產生同名影片及字幕。

```powershell
.\narrate.ps1
python produce.py --preview
python produce.py
python check.py
```

`lesson.txt` 每行一句，直線後的文字僅供語音引擎發音。各段動畫使用句子順序對時，增減句子時需同步調整 `scenes.py` 和 `track.py`。`art.py` 和 `illustrations.py` 依第二版講義繪製花瓶和機構示意圖。動畫比例及速度僅供教學示意。

旁白、預覽圖及編碼中間檔保存在 `work/`。`check.py` 會產生方便串流播放的 MP4，解碼影音並檢查片長與字幕。`soundcheck.py` 使用原始 WAV 的取樣時間，將成品解碼後的旁白逐句切成重疊的 100 毫秒片段，比對波形與音量，檢查句內斷音和錯序。
