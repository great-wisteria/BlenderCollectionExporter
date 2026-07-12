import bpy

# 機能概要
# コンテキストメニューから呼び出されるCollection Exporter用のサブメニュー
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# - [VR001ID001-02] コレクション毎のパス設定と複数選択対応
# 引数
# なし
# 戻り値：なし
class COLLECTION_MT_exporter_submenu(bpy.types.Menu):
    bl_idname = "COLLECTION_MT_exporter_submenu"
    bl_label = "Collection Exporter"
    
    def draw(self, context):
        layout = self.layout
        layout.operator("object.export_selected_collections", text="Export Collection(s)")
        layout.operator("object.set_export_folder", text="Change Export Folder")

# 機能概要
# アウトライナーの右クリックメニューの末尾にサブメニューを描画する
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# 引数
# self：UIメニューのインスタンス
# context：Blenderのコンテキスト
# 戻り値：なし
def draw_collection_context_menu(self, context):
    layout = self.layout
    layout.separator()
    layout.menu(COLLECTION_MT_exporter_submenu.bl_idname)
