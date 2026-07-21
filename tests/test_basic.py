import sys
from unittest.mock import MagicMock

# Blenderの環境外（GitHub Actionsの標準サーバーなど）でテストを実行するため、
# bpy（Blender Python API）モジュールをダミー（モック）に置き換えます。
sys.modules['bpy'] = MagicMock()

# ここで初めてsrcフォルダを読み込みます
import src

def test_registration():
    """
    アドオンの登録処理（register）と解除処理（unregister）が
    エラーなく実行できるかを検証する簡単なテストです。
    """
    try:
        src.register()
        src.unregister()
    except Exception as e:
        assert False, f"アドオンの登録/解除中にエラーが発生しました: {e}"

def test_bl_info():
    """
    アドオンのメタ情報（bl_info）が正しく定義されているかをテストします。
    """
    assert hasattr(src, "bl_info"), "bl_infoが定義されていません"
    assert "name" in src.bl_info, "bl_infoに 'name' がありません"
    assert src.bl_info["name"] == "Blender Collection Exporter"
