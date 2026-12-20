# mitsa-live2d

我的 VTuber 形象 mitsa 從一張設定圖做成可直播 Live2D 模型的完整過程：原始美術、切件腳本、
每一版的建模輸出和除錯筆記都在這裡，包括失敗的版本。

## 流程

1. **設定圖 → 三視圖**：以 `mitsa/參考人設.psd` 為準，用 Gemini（Nano Banana）生成正／側／背三視圖，
   對照 PSD 驗收髮色、帽子、領帶與外套（v1 外套被畫成三個袖子，重做成 v2）。
2. **三視圖正面 → 部件**：一次只要一個部件、以純藍 #0000FF 為底（角色配色裡唯一沒用到的原色），
   `key.py` 去背成 RGBA。共 18 個部件，含被遮住區域的補畫。
3. **部件 → 模型**：`parts_map.json` → nb3-import（look IoU 0.993）→ [PSD2Live](https://github.com/tsunehimatoi/psd2live)
   `run-p2l` 建網格、變形器與物理 → 匯出 moc3 與 VTube Studio 格式。
4. **QA 迭代 v1 → v8**：每版跑匯出驗證和轉頭 pose sheet，針對破圖改綁定。例如帽子轉頭時懸空，
   原因是臉做 3D yaw 壓縮而帽子只平移，最後把帽子與後髮綁到面部彎曲變形器解決。
   每一版的原因與修法記在 `work/p2l_mitsa_3view/NOTES.md`。

## 目錄

| 路徑 | 內容 |
| --- | --- |
| `mitsa/` | 原始設定 PSD、三視圖、各版成品模型 zip、PSD → Cubism 手動綁定教學 |
| `work/p2l_mitsa_3view/` | 三視圖版主線：`RECIPE.md`（部件與提示詞）、`NOTES.md`（版本紀錄）、`run.sh` 一鍵重建 |
| `work/p2l_mitsa*`、`work/p2l_sankaku*` | 其他版本與對照用的範例角色 |
| `work/slice_mitsa.py`、`work/build_mitsa_shou.py` | 把平面圖切成 [langcore-live2d-studio](https://github.com/Misakago/langcore-live2d-studio) 的 schema-2 角色包 |
| `studio-packs/` | 上面腳本產出的 mitsa / mitsa_shou 角色包，放進 langcore-live2d-studio 即可在瀏覽器面捕驅動 |
| `星奈/` | 另一個角色 sankaku 的 PSD 與 VTube Studio 模型 |

大型檔案（PNG、PSD、模型）用 Git LFS 存放，clone 前請先 `git lfs install`。

## 授權

角色美術 © mitsa.ng，僅供參考與學習，未授權再散布或商用。
`work/**/p2l.js`、`p2l_runtime.wasm` 來自 PSD2Live（GPL-3.0）。
