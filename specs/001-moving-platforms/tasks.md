# Tasks: 新增左右移動平台

**輸入**：來自 `/specs/001-moving-platforms/` 的設計文件

**前置條件**：plan.md、spec.md、research.md、data-model.md、contracts/

**範圍限制**：僅允許實作檔案 `class10/prj_AI.py`；本工作只產生任務清單，不修改程式碼

**驗收方式**：依專案憲章不撥寫自動化測試；各階段完成後直接執行遊戲，由真人操作 Pygame 視窗驗收

## Format: `[ID] [P?] [Story] Description`

- **[P]**：可與其他任務平行執行，且不修改相同檔案
- **[Story]**：僅供使用者故事階段使用
- 所有描述均包含明確檔案路徑

---

## Phase 1: Setup（共用準備）

**目的**：確認既有遊戲結構與功能資源，建立可直接實作的基準

- [x] T001 確認 `class10/prj_AI.py` 中既有 Platform、Spring、update_camera()、reset_game()、主迴圈及圖片載入流程
- [x] T002 [P] 確認 `class10/image/src.png` 是否包含綠色平台及可切割的藍色平台精靈資源
- [x] T003 確認手動驗收指令可由專案根目錄執行 `python .\class10\prj_AI.py`

---

## Phase 2: Foundational（阻擋性基礎）

**目的**：建立所有使用者故事共用的最小平台與彈簧資料能力

**關鍵：本階段完成前不得開始任何使用者故事實作**

- [x] T004 [US1] 在 `class10/prj_AI.py` 的 Platform 類別增加依 [data-model.md](./data-model.md) 所述的 `is_moving` 與 `speed` 欄位，並維持既有靜止平台預設值
- [x] T005 [US2] 在 `class10/prj_AI.py` 的 Spring 類別增加依 [data-model.md](./data-model.md) 所述的平台參照與建立時水平相對偏移量欄位
- [x] T006 [US1] 在 `class10/prj_AI.py` 的 Platform 建立流程中保留紅色特殊平台與遊戲開始／重置平台為不移動的既有分類
- [x] T007 [US3] 在 `class10/prj_AI.py` 的主迴圈更新順序中預留更新平台後、彈簧跟隨後再進行碰撞檢查的契約位置

**Checkpoint**：基礎欄位與更新順序就緒，可開始實作各使用者故事

---

## Phase 3: User Story 1 - 遇見左右移動的平台（Priority: P1）🎯 MVP

**目標**：分數超過 50 分後，新生成的一般平台有 25% 機率成為藍色左右移動平台；平台會逐幀移動並在左右邊界反向

**獨立驗收**：由真人執行遊戲，確認分數 50 分及以下無移動平台，超過 50 分後約有 25% 應機率出現藍色平台，平台可逐幀移動且碰邊反向而不離開視窗

### User Story 1 實作

- [x] T008 [US1] 在 `class10/prj_AI.py` 的 `update_camera()` 上方一般平台建立流程中依 [data-model.md](./data-model.md) 的 `score` 生成規則加入分數門檻判定：`score > 50` 時個別以 25% 概率設定移動平台，分數為 50 或以下時不設定
- [x] T009 [US1] 在 `class10/prj_AI.py` 的 Platform 類別實作依 [data-model.md](./data-model.md) 所述的水平移動與邊界反向規則：移動平台依 `Platform.speed` 每幀移動 3 像素，並保持整個矩形於視窗左右範圍內
- [x] T010 [US1] 在 `class10/prj_AI.py` 的 Platform繪製流程中加入藍色精靈切片或藍色矩形降級外觀：優先切割 `src.png`座標 `(0, 36, 116, 30)`，無精靈時繪製 RGB `(0, 120, 255)` 整塊矩形
- [x] T011 [US1] 在 `class10/prj_AI.py` 的主迴圈調整平台更新順序，使所有 Platform 在碰撞檢查前完成依 [contracts/platform-spring-update.md](./contracts/platform-spring-update.md) 所定義的水平更新
- [x] T012 [US1] 依 `quickstart.md` 中的情境一與二，在 Pygame 視窗中真人驗收分數門檻、25% 概率、逐幀位移、左右邊界反向及藍色外觀

**Checkpoint**：User Story 1 可獨立運作並驗收，移動平台核心玩法完成

---

## Phase 4: User Story 2 - 彈簧留在移動平台上（Priority: P2）

**目標**：放置於移動平台上的彈簧保存平台參照，平台左右移動或反向時彈簧同步保持原相對水平位置

**獨立驗收**：由真人執行遊戲並找到帶有彈簧的藍色移動平台，觀察平台往返及反向時彈簧是否持續貼齊平台上方且不留在原處

### User Story 2 實作

- [x] T013 [US2] 在 `class10/prj_AI.py` 建立 Spring 時傳入所在 Platform，並依 [data-model.md](./data-model.md) 計算及保存彈簧建立時相對平台左座標的水平偏移量
- [x] T014 [US2] 在 `class10/prj_AI.py` 的 Spring 類別實作 `follow_platform()`，依 [contracts/platform-spring-update.md](./contracts/platform-spring-update.md) 以平台左座標加原相對水平偏移量更新彈簧水平座標，不改變既有垂直座標流程
- [x] T015 [US2] 在 `class10/prj_AI.py` 的主迴圈調整更新順序，使所有 Platform 完成水平更新後，再呼叫所有 Spring 的 `follow_platform()`，最後才進行碰撞檢查
- [x] T016 [US2] 依 `quickstart.md` 中的彈簧跟隨情境，在 Pygame 視窗中真人驗收移動及反向期間彈簧始終維持平台相對位置

**Checkpoint**：User Story 2 可獨立運作並驗收，彈簧與移動平台對齊

---

## Phase 5: User Story 3 - 保持既有平台行為（Priority: P3）

**目標**：紅色特殊平台及遊戲開始時的平台全程保持靜止，不受移動平台生成機率或移動更新影響

**獨立驗收**：由真人重置並開始遊戲，觀察起始平台不移動；繼續遊玩至紅色特殊平台出現並確認它保持靜止

### User Story 3 實作

- [x] T017 [US3] 在 `class10/prj_AI.py` 的重置與起始平台建立流程中明確設定 [data-model.md](./data-model.md) 所述的靜止平台欄位，使起始平台不參與移動平台判定
- [x] T018 [US3] 在 `class10/prj_AI.py` 的紅色特殊平台建立及更新流程中維持 `is_moving=False` 或等效靜止規則，且不套用分數大於 50 的一般平台機率
- [x] T019 [US3] 依 `quickstart.md` 中的外觀與例外情境，在 Pygame 視窗中真人驗收起始平台與紅色特殊平台均全程保持靜止

**Checkpoint**：三個使用者故事均可獨立運作且既有平台行為未被破壞

---

## Phase N: Polish & Cross-Cutting Concerns

**目的**：完成最終整合與手動驗收，不新增其他功能

- [x] T020 檢查 `class10/prj_AI.py` 的移動平台是否完整位於視窗水平範圍內，並修正邊界反向與相對位置累積問題
- [x] T021 在 `specs/001-moving-platforms/quickstart.md` 核對所有手動驗收情境；不執行或新增任何自動化測試
- [x] T022 執行 `python .\class10\prj_AI.py`，真人完成移動平台、彈簧跟隨、起始平台及紅色特殊平台驗收後才記錄完成

---

## Phase 6: 後續遊戲功能增補

**目的**：依分數調整破裂平台機率，並加入可碰撞扣分的怪物

- [x] T023 在 `class10/prj_AI.py` 以 `min(max(score, 0) / 1000, 0.4)` 計算破裂平台機率，保留分數大於 100 才生成的門檻
- [x] T024 在 `class10/prj_AI.py` 從 `class10/image/src.png` 載入怪物精靈，並提供無圖時的繪製替代
- [x] T025 在 `class10/prj_AI.py` 以 12% 機率在新平台生成怪物，讓怪物跟隨平台及鏡頭，並在重置時清除
- [x] T026 在 `class10/prj_AI.py` 加入玩家怪物碰撞；碰撞時扣 30 分並移除該怪物，避免重複扣分
- [ ] T027 依 `specs/001-moving-platforms/quickstart.md` 手動驗收分數機率曲線、40% 上限、怪物精靈、扣分與單次碰撞

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup（Phase 1）**：無相依，可立即開始
- **Foundational（Phase 2）**：依賴 Setup 完成，並阻擋所有使用者故事
- **User Stories（Phase 3+）**：均依賴 Foundational 完成，可依 P1 → P2 → P3 優先順序實作
- **Polish（Final Phase）**：依賴所有欲交付的使用者故事完成

### User Story Dependencies

- **User Story 1（P1）**：可在 Foundation 完成後獨立開始；完成後即為 MVP
- **User Story 2（P2）**：依賴 Platform 基礎與移動平台能力，但可獨立驗收彈簧跟隨
- **User Story 3（P3）**：依賴既有 Platform 分類不被移動邏輯改變，可獨立驗收靜止例外

### Within Each User Story

- 本功能依專案憲章不撰寫自動化測試；實作後進行真人手動驗收
- Foundation 與模型欄位完成後再實作建立與更新規則
- Platform 更新完成後再整合 Spring.follow_platform()
- 核心功能完成後進行主迴圈順序與碰撞整合

---

## Parallel Opportunities

- Setup 中的資源與執行前置確認可平行進行，但實作仍只修改 `class10/prj_AI.py`
- 三個使用者故事共用同一程式檔，因此實際編輯時不應同時平行修改，以避免檔案衝突
- 如果由多人協作，可分配不同故事進行分析與手動驗收準備，但合併實作仍須依單一檔案順序進行

## Parallel Example: User Story 1

```text
可平行準備：確認藍色精靈資源與確認分數門檻位置
單檔實作：依序修改 class10/prj_AI.py 的建立、更新、繪製及主迴圈流程
真人驗收：實作完成後執行 quickstart.md 情境一與二
```

---

## Implementation Strategy

### MVP First（僅 User Story 1）

1. 完成 Phase 1 Setup
2. 完成 Phase 2 Foundational
3. 完成 Phase 3 User Story 1
4. 停下並真人驗收移動平台生成、移動、反向與藍色外觀
5. 驗收通過後再進行 User Story 2

### Incremental Delivery

1. 完成 Setup 與 Foundational
2. 完成 User Story 1 並驗收 MVP
3. 完成 User Story 2 並驗收彈簧跟隨
4. 完成 User Story 3 並驗收起始平台與紅色特殊平台靜止
5. 完成 Phase N 的整合與最終真人驗收

### Parallel Team Strategy

1. 團隊先共同確認 Setup 與 Foundational
2. Foundation 完成後可分工準備各故事的驗收情境
3. 實作仍在 `class10/prj_AI.py` 依序整合，以保持單檔限制與檔案一致性

---

## Notes

- [P] 工作表示不同檔案可平行；本功能的實作任務不應互相衝突地平行修改同一檔案
- [Story] 標籤僅用於使用者故事階段任務以維持需求追溯
- 每個使用者故事應可由真人獨立驗收
- 本功能不撰寫自動化測試；只有實際開啟 Pygame 視窗並操作確認後才可標記完成
