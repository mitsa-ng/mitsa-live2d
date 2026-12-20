# mitsa 三視圖 → Live2D（2026-12-19）
目標：用 mitsa/參考人設.psd + Gemini.app（Nano Banana 3）做三視圖，再以新三視圖為準做 Live2D 模型。
驗收：
1. mitsa/三視圖.png：正／側／背三視圖，髮色、帽子（蝴蝶結＋扣帶）、綠眼、米色襯衫＋紅笑臉領帶、綠外套與 PSD 一致
2. 以三視圖正面為 source 切部件 → layout.json → PSD2Live run-p2l
3. export_moc3 / export_vtube-studio 驗證 ok，pose sheet 眨眼、張嘴、轉頭無破圖
4. 成品 zip 放回 mitsa/
進度：
- [x] ref/ 匯出 PSD 圖層（ref_front_white.png 為上傳用）
- [x] 三視圖：Gemini.app 生成，原圖 gemini/turnaround_v1.jpg（2688x1512），已複製到 mitsa/三視圖.jpg
- workers：_audit/REPORT.md（舊版教訓）、RECIPE.md（NB3 部件 recipe）完成；_smoke 進行中
- [x] 建模 source：gemini/front_v1.jpg → source.png（1752x2336 純藍底）
- 建模用本機腳本 work/p2l_sankaku_v5_noteeth/scripts/live2d_pipeline.py（skill 內建版在本機起不來，見 _smoke/REPORT.md）
- 部件（存 gemini/<id>.jpg）：body jacket face hair_back hair_front hat eye_white eye_iris eye_lash eye_closed brows mouth_closed mouth_open
- [!] 使用者回饋（12/19）：外套有「三個袖子」（前襟被畫成有袖口的袖子，三視圖正面就有）。→ 修三視圖 v2、front v2，外套只能兩袖、前襟敞開下垂；jacket 部件重做，舊檔在 gemini/rejected/
- [x] body 部件 OK（gemini/body.jpg，以 front_v1 生成，換 source 後需看 import match）
- [x] 三視圖 v2（外套兩袖）→ mitsa/三視圖.jpg；v1 移到 gemini/rejected/。front_v1、body_v1 一併作廢重做
- Gemini 操作法：先 bring_to_front；貼圖=前景點輸入框+cmd+v（可能要兩次）；文字用 AX type_text；送出=前景點擊右下；存圖=前景右鍵圖片→選單 AX pick 儲存圖片→存檔面板按 儲存→從 ~/Downloads 搬
- [x] front_v2（兩袖外套）→ source.png（舊的 source.png.bak-20261220）。部件一律以 front_v2 生成
- 部件進度（以 front_v2、無附件、背景 AX 送出）：body jacket face hair_back hair_front hat eye_white 已存 gemini/；剩 eye_iris eye_lash eye_closed brows mouth_closed mouth_open
- jacket.jpg 含內裡，建模時本機切成 jacket_front / jacket_back
- [x] Gemini 部件全數下載：body jacket face hair_back hair_front hat eye_white eye_iris eye_lash eye_closed brows mouth_open（mouth_closed 由 source 本機擷取）
- 待辦：prep（去背、jacket 切 front/back、hat 切 top/flap、mouth_closed）→ parts_map → nb3-import → post_rig → run-p2l → QA → zip
- [x] prep.py：去背→nb3_raw/（全部裁到 source 輪廓內；jacket 切 front/back；hat 以 y>=600&x>=1100 切 flap；mouth_closed 取自 source）
- [x] parts_map.json、post_rig.json 已寫。nb3-import 第一次：look IoU 0.9929；match<0.8 的有 hair_back(可見1%)、eye_white/iris 0.78、brow 0.61 → 判定可接受（可見處會被 source 重投影）
- 指令：l2d(本機腳本) nb3-import nb3_raw --map parts_map.json -o layout；run-p2l --layout layout/layout.json --out out_v1 --name mitsa_3view --p2l-dir /Applications/PSD2Live.app --app-version 3.14.0 --post-rig post_rig.json --face-rect 330,100,1150,960
- out_v1：驗證全過（moc3/vts ok, dropped 0）。轉頭破綻：hair_back 從下巴露出、hat_flap 與帽體分離、hair_front 髮根冒出帽外 → v2：hair_back 切到 y<890、flap 上疊 60px、hair_front 髮根只留 35px、兩片帽子 bind 到「头部容器」、拿掉 flap 物理
- [!] 01:07 起 run-p2l 全部失敗：dlopen /Applications/PSD2Live.app/Contents/app/resources/libp2l_runtime.dylib（com.apple.quarantine、adhoc 簽章）卡在 dyld fcntl（Gatekeeper 檢查無回應）；00:57 的 out_v1 還正常。用 python ctypes 可重現（25s 逾時）。不擅自拔 quarantine（系統防護，交使用者決定）；先輪詢等它恢復。run_p2l.py = 啟動等待放寬到 600s 的包裝
- out_v1 = 目前唯一成功的匯出（驗證全過，但轉頭有三個破綻）；layout/ 已是 v2 修正後的部件
- [x] 暫時成品：mitsa/mitsa_3view_v1_model.zip（out_v1：export_vtube-studio + export_moc3，VTS Name「mitsa 三視圖版」）
- run.sh <out_name> = 一鍵重建（prep→nb3-import→run-p2l→set_vts_identity）。背景工作 b5fuuzp8k 每 45s 測 dlopen，恢復就自動跑 ./run.sh out_v2（最多等 ~80 分）
- 未做：verify_web（本機沒有 playwright 模組）、VTube Studio 實機測試
- 12/20 使用者同意：已移除 libp2l_runtime.dylib 的 com.apple.quarantine（原值 0181;6b201550;Chrome;5B8A8122-0129-4342-89AA-24BF337EAF5B，只動這一個檔）
- out_v2（移除 quarantine 後建成，驗證全過）：鬍子沒了，但抬頭脖子有空隙、後髮切邊成直線、轉頭露光頭膚色 → v3：脖子上延 80px、face 去掉頭頂/太陽穴被髮帽蓋住的頭皮（留 25px）、hair_back 耳線以下收進頭型、hat_top 切邊淡出
- out_v3：脖子空隙、頭皮已修；抬頭仍露後髮平切邊（hair_back 在 body/hair 跟身體走）→ v4：hair_back 改 head/hair
- 使用者回饋（12/20）：帽子懸空。原因：hat 綁頭部容器（剛性）、瀏海有 3D 位移→相對滑開；後髮從帽上冒出。v5：hat_top/hat_flap 改綁「前发头部跟随」、hair_back 頂部只留 30px、底部 60px 淡出
- [x] out_v6：帽子改綁「前发头部跟随」+ 後髮帽下只留 12px → 轉頭/抬頭不懸空、驗證全過。成品 mitsa/mitsa_3view_model.zip（VTS+moc3+web），刪掉 v1 暫時檔
- 使用者回饋（12/20）：v6 B 帽左懸空右碎塊、C 帽偏右+後髮疊影。v4/v6 轉頭畫面幾乎相同→綁哪個頭部層不影響；原因是臉做 3D yaw 壓縮而帽子平移。v7：hat_top/hat_flap/hair_back 綁「面部弯曲变形器」，拿掉後髮物理
- v7（帽+後髮綁面部弯曲变形器）：C 不再偏右、疊影減少，B 左懸空變小；剩碎塊=髮層被帽裁出的孤島 → v8：hair_front/hair_back drop_crumbs（<2% 最大塊）
- [x] out_v8 → mitsa/mitsa_3view_model.zip（取代 v6）
- v9：hair_front 帽下 35→20px、hair_back/hair_front 都以 crown∪flap 裁（之前 hair_back 只算 crown，垂片下整塊後髮還在→E/B 右側露毛）
- v10 極端角度 QA（extra_poses.json）：X±30/Y+20 帽下透明洞（後髮被挖掉）→ v11：後髮不再挖帽下，只限制在頭部靜止外輪廓內縮 12px；AngleY 測試值改 ±20（±30 超出範圍頭會消失，非模型問題）
- v11：帽下透明洞只剩垂片下（後髮耳線下只留臉範圍）→ v12：後髮允許範圍加入垂片區
- v12：後髮在垂片下補一塊平塗陰影髮色（Gemini 後髮沒畫到垂片下，77% 空）。02:5x 起 PSD2Live dlopen 又卡（無 quarantine 也卡；homebrew python ctypes 可重現）→ 背景輪詢，恢復自動 rig_retry.sh out_v12。若長期卡住：需 sudo killall syspolicyd 或重開機（交使用者）
- v12：洞補上但補色太大，轉頭時從垂片下露出 → v13：補色只留離臉 60px 內。（syspolicyd 已用使用者授權的 sudo 重啟，dlopen 不再卡）
- v13：離臉 60px 限制錯（洞在垂片上半 x1340-1450,y600-770），垂片下緣仍有補色露出 → v14：補色改限 y<780
- v14：y<780 補色在 ±30° 從垂片外緣露出 → v15：補色離垂片邊 28px
- 根因：face 掛在 DeformFaceNinePose→DeformFaceContour(脸变形器)，帽/垂片/後髮只綁 NinePose，少輪廓層→極端角度對不上。v16：hat_flap+hair_back 綁 脸变形器，hat_top 留 面部弯曲变形器
- 發現：bind_to_deformer 對垂片/後髮幾乎無效，差異來自角色專屬 keyform（face 有 3D 轉向、back_hair 反向視差、headwear 只跟父層）。v17：hat_flap 標 ["ear"]（跟臉側一起變形）、拿掉後髮補色
- v17：垂片 ear 角色→洞與補色塊都消失；剩帽頂/垂片交界小階差 → v18：垂片藏帽頂下 90px、交界淡出 40px
- v18：垂片 90px 延伸帶到帽帶圖案→交界出現方形重影。v19：垂片在 y<620 的藏線段塗成純帽布色（只留真正外緣描線）
- v19：垂片藏線段左上角在轉頭時凸成方塊 → v20：藏線段限帽頂內縮 25px、帽頂淡出只在 x>=1250
- v20：帽帶尾端被劃進垂片→跟耳朵走而分離。v21：帽頂/垂片沿帽帶尾與帽簷內緣折線切（by=interp x[1100,1330,1345,1470]→y[700,690,600,560]），硬切、藏線段 90px 塗純帽布
- [x] out_v21 → mitsa/mitsa_3view_model.zip（取代 v8）。重建：./rig_retry.sh out_vN（含 dlopen 卡住看門狗與極端角度 QA 姿勢）
- 使用者要求修 v21 E–I 清單。v22：mouth_closed 改用膚色距離+3px 軟邊（臉層殘留嘴線重影）、hair_front 帽下 20→10、hair_back 外輪廓內縮 12→30、eye_white 內縮 4px、hat_flap reproject:false（暗色殘筆）、hat_top 也標 ear（測試帽頂/垂片同變形消接縫）
- v22 失敗：hat_top 標 ear → 帽頂被橫向壓扁（撤回）。v23：hat_top 回 headwear、hair_back 改 headwear（不再反向滑出帽旁）、face 嘴巴位置的灰色殘影補膚色
- v23：後髮改 headwear→帽旁不再露髮、髮尖與嘴重影修好；剩帽頂/垂片外角白縫 → v24：x>=1340 外緣藏線段延伸到帽外框並保留原描線
- v24 失敗：外緣延伸讓帽框變成翹起細片。v25：垂片回 headwear（與帽頂同動、接縫對齊）、新增 flap_fill（ear 角色、頭髮陰影色、在垂片後、離垂片外緣 30px）補抬頭破洞；face_midline_x=887 固定
- v25：帽頂/垂片同 headwear 後接縫消失；flap_fill(ear) 轉頭時從垂片外側凸出 → v26：拿掉 flap_fill，看無補層時是否有洞
- v26：flap 回 headwear 後無接縫、無洞（不需補層）。剩嘴下淡色殘影：face 嘴位被 source 重投影 → v27：加 mouth_cover（layout:false 不輸出，只擋重投影）、mouth_closed 去掉 0.15 透明底
- v27：嘴下殘影變成平塗色塊 → v28：face 嘴位改用 source 周圍膚色 inpaint，mouth_cover 範圍與 inpaint 一致
- [x] out_v28 → mitsa/mitsa_3view_model.zip（取代 v21）：E–I 清單全修
- 使用者（12/20）：先不管帽子，移除帽子。v29：去掉 hat 部件、look source 改 source_nohat.png（帽區用 Gemini 頭髮）、瀏海/後髮不再被帽裁、後髮回 back_hair 並恢復擺動物理、拿掉 bind_to_deformer
- v29 無帽：轉頭/抬頭時後髮下緣平切邊從臉側露出 → v30：後髮自 y>640 限頭型內、y 760–850 淡出
- v30 更糟（y640 平切變明顯）。v31：回 v29 裁切；hair_back 用 headwear 角色+綁 脸变形器（v28 證實不外滑），保留後髮擺動軸
- [x] out_v31（無帽）→ mitsa/mitsa_3view_model.zip；有帽 v28 備份在 work/p2l_mitsa_3view/mitsa_3view_model_v28_hat.zip
- 使用者：E–I 前後髮問題沒解。根因：前髮、後髮都有完整頭頂，轉頭時兩個頭頂錯開成雙層輪廓。v32：前髮只留帽簷以下（帽頂區 40px 淡出）、頭頂只由後髮提供、臉在原帽區去頭皮
- v33：前髮側邊改柔性保留（去掉 y580/x1100 硬邊造成的階梯）、淡出殘端 alpha<90 移除
- v34：右側瀏海尖限制在後髮+臉輪廓內（轉頭時從右緣戳出）
- v35：後髮臉側改 40px 淡出（原 y>760 硬切成直邊，轉頭時在右側成方塊缺口）
- v36：前髮在原垂片區的直角切邊（右側方塊缺口）→ 前髮全帽區淡出，側髮由後髮提供
- v37：前髮帽區淡出 40→80px（極端角度左上前髮頂緣成水平線）
- v37 變差（翹毛、右缺口回來），撤回為 v36 設定。out_v36 → mitsa/mitsa_3view_model.zip
- 使用者：E–I 前後髮不連貫（v36）。swarm 三組比較，採 A 組：hair_back 標 ["hair","front"]（與瀏海同角色/同變形器，轉頭不再錯開）、拿掉 hair_back→脸变形器 bind、face 只在瀏海實心處留膚色（25px 內縮）、刪右側瀏海尖裁切。out_A4 → out_v38 → mitsa/mitsa_3view_model.zip（v36 備份 mitsa_3view_model_v36.zip）。剩 F 右下下巴旁小段淡切邊。另：rig_retry.sh 的 pkill 會殺掉所有 PSD2Live（平行建置時注意）
- 使用者：追蹤時頭部詭異形變（近側眼放大、臉殼擠壓；v36 也有，非髮修改造成）。v39：post_rig modifier_updates face strength 1.0→0.46、headShellTurn 0.9→0.34、turn 45→20、look 100→42、depth 100→24（rig-patterns §8 值）。形變消失、E–I 仍連貫，但轉頭幅度變小。out_v39 → mitsa/mitsa_3view_model.zip（v38 備份 mitsa_3view_model_v38.zip）
- 使用者錄影：追蹤時右側頭髮直線平台、左上方缺口。原因：hair_back 底部 y880 水平裁切、瀏海頭頂 40px 淡出（兩層曾分開動時留下的）。v40：hair_back 改沿下巴曲線裁（每欄臉底上方 40px、40px 淡出），臉外側髮尾保留原畫；瀏海保留完整頭頂；後髮擺動併入 ParamFringeX（刪 ParamBackHairX/PhysBackHair）。out_v40 → mitsa/mitsa_3view_model.zip（v39 備份 mitsa_3view_model_v39.zip）。注意：預覽頁會快取舊 layout.p2lrt，換版要強制重新整理
