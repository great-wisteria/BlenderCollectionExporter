# 操作说明

## Step 1: 保存文件
在进行导出之前，请确保当前的 `.blend` 文件已经保存。插件无法从未保存的文件中导出。

## Step 2: 选择集合
在 **大纲视图（Outliner）** 面板中，选择您想要导出的集合（文件夹图标）。（支持多选）。

## Step 3: 打开上下文菜单
**右键点击** 目标集合。

![上下文菜单图片](images/context_menu.png)

## Step 4: 执行导出
从菜单中选择 **`Collection Exporter`** > **`Export Collection(s)`**。

集合将自动导出为一个新的 `.blend` 文件（命名为 `[集合名称].blend`）。默认保存在与当前文件同级的 `BlenderCollectionExporter` 文件夹中。

*(可选)* 如果您想更改导出目标路径，请从菜单中选择 **`Change Export Folder`** 并指定一个文件夹。（设置的路径将针对每个集合单独保存）。
