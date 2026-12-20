# 自己綁 Live2D：切 PSD + Cubism 第一步

角色：mitsa.ng，淺棕短髮、綠眼睛、米色蝴蝶結帽、米色襯衫＋紅色笑臉領帶、綠色外套，半身 Q 版。

## 0. 先準備什麼

- 電腦：Windows 或 macOS，Cubism Editor 沒有 Linux 版
- 軟體 1：Photoshop / Clip Studio Paint / Krita，任一個能存 PSD 的就好
- 軟體 2：Live2D Cubism Editor，官網下載
  - https://www.live2d.com/en/cubism/download/editor/editor_dl/
  - 第一次開會問要不要開 PRO 試用，選「Start Free Trial of PRO Version」，42 天，期間內不用卡，過期自動變 FREE 版
  - FREE 版限制：1 張 2048 貼圖、100 個 ArtMesh、30 個參數、50 個變形器、30 個部件，超過就不能存檔。這個半身 Q 版照下面切，大概 25-35 個部件，塞得下，但不要亂拆太多小碎片
  - PRO for indie：月付約 $13.26，年付第一年約 $91.02，價格以官網為準

## 1. 切 PSD：觀念只有一句話

**一個會動的東西，就是一個圖層。**

眼睛、嘴巴、頭髮、帽子不能黏在同一層，不然 Cubism 沒辦法分開拉。

### 1-1 開啟 starter PSD

檔案：`mitsa-live2d-starter.psd`，1600 x 1600，透明底，已經驗證過 Photoshop / psd-tools 都讀得到。

裡面有 11 層：
- `00_REFERENCE_base_hide_when_done`：完整正面底圖，不透明度 50%，只用來對位，完成後隱藏、不要匯入 Cubism
- `01_hat` ~ `10_jacket`：從部件圖裁下來的參考層，預設隱藏，點眼睛打開就能看，拖去對位、描邊、重畫都行

這份 starter 不是成品，它是讓你不用從白紙開始的對位底稿。

### 1-2 正確的圖層順序（上 → 下）

在 Photoshop 裡照這個順序排，Cubism 匯入後才不會穿幫：

```
帽子 hat
前髮 hair_front（左 / 中 / 右，至少拆 3 束）
眉毛 brow_L / brow_R
眼睛 eye_L / eye_R（眼白、虹膜、高光分開更好）
睫毛 / 眼線（可跟眼睛同一層）
嘴 mouth（閉嘴、張嘴、微笑要分開畫，見 1-4）
腮紅 blush
臉 face
後髮 hair_back
脖子 neck
襯衫 shirt + 領帶 tie
外套 jacket
身體 body（手臂、手）
```

重點：後髮要在臉下面，前髮要在臉上面，帽子在最上面。

### 1-3 怎麼切（Photoshop 實作）

1. 把 `live2d-base-transparent.png` 放在最底層當參考，鎖定
2. 新增圖層，用套索 / 鋼筆沿著要切的部位描，Ctrl+J 複製到新層，命名照上面
3. 每切一層，就把底圖那一塊擦掉一點，確認沒有殘影重疊
4. 邊緣不要硬切留白邊，放大 200% 修，用柔邊筆刷補 1-2px

### 1-4 一定要補畫的隱藏部分（新手最常漏）

這些在正面圖上看不到，但一轉頭就會露餡，沒補就會破圖：

- **後髮**：比正面看到的再往左右各多畫 20-30px，頭轉過去後面不能是空的
- **臉**：眼睛、嘴巴拿掉後，下面要有一張完整的臉，不能是洞
- **眼睛**：閉眼圖層要畫一條閉眼線，不是把睜眼圖層壓扁而已；眼白要比虹膜大一圈，轉眼球才不會穿幫
- **嘴**：至少畫 3 種，全部對齊同一個嘴巴位置：
  - `mouth_closed`：小微笑，底圖那個
  - `mouth_open`：張嘴說話，參考部件圖中間那顆粉紅嘴
  - `mouth_big`：大笑，參考部件圖右上那顆大粉紅嘴
  - 嘴巴裡面要畫舌頭＋口腔暗色，不要只畫一個粉紅橢圓
- **脖子 / 領口**：頭上下動時，脖子不能斷掉，領口後面多留一點布

### 1-5 存檔檢查

- 檔名：`mitsa-live2d.psd`
- 尺寸：1600 x 1600，維持透明底，不要合併圖層
- 色彩：RGB，8-bit
- 圖層數目標：25-35 層，FREE 版上限 30 個部件（Part），一個 Part 可以含多個圖層，所以用資料夾分 Part，不要每層都獨立成 Part
- 存檔前：把 `00_REFERENCE` 那層隱藏或刪掉

## 2. Cubism 第一步：匯入 PSD

1. 開 Cubism Editor，選 PRO 試用
2. File → Import → PSD，選 `mitsa-live2d.psd`
3. 跳出匯入設定：貼圖尺寸選 2048，勾「自動產生 ArtMesh」先不要，先用手動，比較好控制
4. 匯入後左邊 Part 面板檢查：帽子、前髮、臉、眼睛、嘴、身體是不是都分開了
5. 存檔：File → Save，存成 `mitsa.cmo3`，這是 Cubism 的工作檔，還不是給 VTube Studio 用的

## 3. Cubism 第二步：先綁 3 個參數就好，不要一次全綁

新手第一次，先讓它會動，再求好看。

### 3-1 ParamAngleX（左右轉頭，-30 ~ 30）

1. 選全部臉部部件，Modeling → 建立變形器 → 角度
2. 在 -30、0、30 三個關鍵影格，稍微左右移前髮、帽子、鼻子方向
3. 拖動滑桿，頭左右轉時，後髮要露出來，不能看到背景

### 3-2 ParamEyeLOpen / ParamEyeROpen（眨眼，1 → 0）

1. 選眼睛圖層，建變形器
2. 1 = 睜眼，0 = 閉眼圖層，用 `04_eyes_open` / `05_eyes_closed` 交叉淡出
3. 在 Parameter 面板按 Play 測試，眨眼要 0.1-0.2 秒，不要太慢

### 3-3 ParamMouthOpenY（對嘴，0 → 1）

1. 選嘴巴圖層
2. 0 = `mouth_closed`，1 = `mouth_open`
3. 測試：按住滑桿上下拖，嘴巴開合要對齊臉，不要上下飄

這 3 個會動，模型就已經能開台講話了，其他再慢慢加：
ParamAngleY、ParamAngleZ、ParamEyeBallX / Y、ParamBrowLY / RY、ParamBreath

## 4. 匯出給 VTube Studio

1. File → Export → moc3 file，匯出 `mitsa.moc3`
2. 同資料夾放 `mitsa.model3.json`（模型包裡已經有一份骨架，匯出後 Cubism 會自己生一份新的，用新的）
3. VTube Studio → 匯入模型 → 選 `mitsa.model3.json`
4. 開相機追蹤，講話、眨眼、轉頭測試一次

## 5. 常見卡關

- **匯入後全黑 / 全白**：PSD 有隱藏的參考層沒刪，或圖層模式不是正常
- **轉頭破圖**：後髮、臉、脖子沒補畫，見 1-4
- **眨眼變鬥雞眼**：左右眼沒分開綁，兩眼共用一個變形器
- **嘴巴飄走**：嘴巴圖層的變形器中心沒對準嘴巴中心
- **存檔失敗**：FREE 版超過 100 ArtMesh / 30 參數，合併一些小碎片再存

## 檔案清單

- `live2d-base-transparent.png`：正面底圖
- `live2d-parts-transparent.png`：表情 / 部件參考圖
- `mitsa-live2d-starter.psd`：11 層 starter PSD，1600x1600，已驗證可讀
- `mitsa-live2d-model/`：模型包，含 `mitsa.model3.json` + README
- `PSD-Cubism-第一步.md`：就是這份
