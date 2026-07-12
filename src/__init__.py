"""
機能概要
コレクション個別出力プラグインのエントリーポイント
プラグインの登録・解除および初期化処理を行う
来歴
- [VR001ID001-01] コレクション個別出力プラグイン
引数
なし
戻り値：なし
"""

import bpy

bl_info = {
    "name": "Blender Collection Exporter",
    "author": "Development Team",
    "version": (1, 0, 0),
    "blender": (4, 5, 0),
    "location": "Outliner > Context Menu",
    "description": "Exports selected collections into separate blend files",
    "warning": "",
    "doc_url": "",
    "category": "Import-Export",
}

classes = (
    # ここに今後作成するプロパティクラスやオペレータークラスを追加する
)

def register() -> None:
    """
    機能概要
    プラグインの各クラスをBlenderに登録する
    来歴
    - [VR001ID001-01] コレクション個別出力プラグイン
    引数
    なし
    戻り値：なし
    """
    for cls in classes:
        bpy.utils.register_class(cls)
        
    # ロード時にJSONから設定を復元するハンドラー機構等も今後ここで登録予定

def unregister() -> None:
    """
    機能概要
    プラグインの各クラスの登録を解除する
    来歴
    - [VR001ID001-01] コレクション個別出力プラグイン
    引数
    なし
    戻り値：なし
    """
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

if __name__ == "__main__":
    register()
