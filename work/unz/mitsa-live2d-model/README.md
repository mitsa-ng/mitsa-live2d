# Mitsa Live2D 模型包 — 說明

角色：mitsa.ng 頭像那隻，淺棕短髮、綠眼睛、米色蝴蝶結帽、米色襯衫＋紅色笑臉領帶、綠色外套。

## 這個包裡有什麼

- `textures/texture_00.png` — Live2D 綁骨架用的正面底圖，半身、正面、手放下、嘴巴看得到、透明底 1600x1600
- `textures/texture_01.png` — 表情／部件參考圖：睜眼、閉眼、笑眼、閉嘴微笑、張嘴、開口大笑、眉毛、腮紅、前髮、後髮、帽子、外套、襯衫
- `mitsa.model3.json` — VTube Studio / Cubism Viewer 用的模型描述檔骨架
- `preview.png` — 同 texture_00，快速預覽用

## 重要：還缺什麼

真正的 Live2D 模型核心是 `mitsa.moc3`，那個檔只能在 Live2D Cubism Editor 裡綁骨架、調參數後匯出，沒辦法只用一張圖自動生出一個能追蹤臉、眨眼、對嘴的真 .moc3。
所以這個包是「綁骨架前最完整的一步」：原畫已經是正面＋可動姿勢＋分好表情，不是直接拿舊頭像去硬綁。

原本的頭像不能直接用，因為：
1. 手遮住嘴，嘴巴沒辦法做 LipSync
2. 有點側臉，左右轉頭會破圖
3. 只有一張圖，眼睛／嘴／頭髮都黏在一起

## 怎麼完成它（約 1-2 小時）

1. 下載安裝 Live2D Cubism Editor（免費試用版就可以）
2. 把 `texture_00.png` 當底圖匯入，如果要分層，在 Photoshop / Clip Studio 把 `texture_01.png` 的部件照著底圖位置切開，分成：後髮、身體、外套、臉、眉毛、眼睛左／右、嘴、腮紅、前髮、帽子，存成 PSD 再匯入
3. 在 Cubism 裡用自動網格＋手動修，綁這些參數：
   - ParamAngleX / ParamAngleY / ParamAngleZ：頭左右、上下、歪頭
   - ParamEyeLOpen / ParamEyeROpen、ParamEyeBallX / ParamEyeBallY：眨眼、看方向
   - ParamMouthForm / ParamMouthOpenY：說話對嘴
   - ParamBrowLY / ParamBrowRY：眉毛
   - ParamBodyAngleX / ParamBodyAngleY、ParamBreath：身體、呼吸
4. 加表情：smile（微笑）、happy（笑眼＋張嘴，參考 texture_01 右上）、talk（張嘴，參考 texture_01 中間）
5. 檔案 → 匯出 moc3，會自動生出 `mitsa.moc3`，跟這個資料夾裡的 `mitsa.model3.json` 放一起
6. 丟進 VTube Studio：匯入模型 → 選 `mitsa.model3.json`，開相機追蹤就能用了

## 如果不想自己綁

把 `texture_00.png` + `texture_01.png` 丟給 Live2D 建模師，說「半身 Q 版、要 ParamAngle / EyeBlink / LipSync 全套」，他們拿到就能直接開工，不用重畫。

## 檔案來源

底圖是從你現在的 Muse 頭像（mitsa.ng IG 頭像）重畫的正面版，保留原本配色跟造型。
