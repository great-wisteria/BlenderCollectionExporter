# 操作說明

## Step 1: 儲存檔案
在進行匯出之前，請確保目前的 `.blend` 檔案已經儲存。外掛無法從未儲存的檔案中匯出。

## Step 2: 選擇集合
在 **大綱視圖（Outliner）** 面板中，選擇您想要匯出的集合（資料夾圖示）。（支援多選）。

## Step 3: 開啟快顯功能表
**右鍵點擊** 目標集合。

![快顯功能表圖片](images/context_menu.png)

## Step 4: 執行匯出
從選單中選擇 **`Collection Exporter`** > **`Export Collection(s)`**。

集合將自動匯出為一個新的 `.blend` 檔案（命名為 `[集合名稱].blend`）。預設儲存在與目前檔案同級的 `BlenderCollectionExporter` 資料夾中。

*(可選)* 如果您想更改匯出目標路徑，請從選單中選擇 **`Change Export Folder`** 並指定一個資料夾。（設定的路徑將針對每個集合單獨儲存）。
