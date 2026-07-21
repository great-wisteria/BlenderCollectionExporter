import bpy
import os
import sys
import tempfile
import json
import traceback

# リポジトリのルートディレクトリをモジュール検索パスに追加
repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(repo_root)

# カバレッジ計測の開始（モジュールがあれば）
try:
    import coverage
    cov = coverage.Coverage(source=['src'])
    cov.start()
except ImportError:
    cov = None
    print("Warning: 'coverage' module not found. Skipping coverage tracking.")

import src
from src.common.export_utils import export_collections

# 機能概要
# 単一コレクションの正常エクスポートのテスト
# 立方体が含まれる単一のコレクションをエクスポートし、ファイルが正しく生成されること、および成功メッセージが返ることを確認する。
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# 引数
# temp_dir：一時出力ディレクトリのパス
# 戻り値：なし
def test_VR001ID001_01_T01(temp_dir):
    """単一コレクションの正常エクスポート"""
    col_name = "TestCollection_E2E"
    collection = bpy.data.collections.new(col_name)
    bpy.context.scene.collection.children.link(collection)
    
    cube = bpy.data.objects.new("TestCube", bpy.data.meshes.new("TestMesh"))
    collection.objects.link(cube)
    
    settings = { col_name: temp_dir }
    text_data = bpy.data.texts.get("BlenderCollectionExporterSetting.json")
    if not text_data:
        text_data = bpy.data.texts.new("BlenderCollectionExporterSetting.json")
    text_data.clear()
    text_data.write(json.dumps(settings))
    
    success, message = export_collections(bpy.context, [collection])
    assert success is True, f"エクスポート失敗: {message}"
    
    expected_file = os.path.join(temp_dir, f"{col_name}.blend")
    assert os.path.exists(expected_file), f"ファイルが存在しません: {expected_file}"
    
    # 掃除
    bpy.data.objects.remove(cube)
    bpy.data.collections.remove(collection)
    if os.path.exists(expected_file):
        os.remove(expected_file)

# 機能概要
# 複数コレクションの正常エクスポートのテスト
# 複数のコレクションを同時にエクスポートした場合、それぞれのファイルが正しく生成されることを確認する。
# 来歴
# - [VR001ID001-02] コレクション毎のパス設定と複数選択対応
# 引数
# temp_dir：一時出力ディレクトリのパス
# 戻り値：なし
def test_VR001ID001_02_T01(temp_dir):
    """複数コレクションの正常エクスポート"""
    col1 = bpy.data.collections.new("MultiCol1")
    col2 = bpy.data.collections.new("MultiCol2")
    bpy.context.scene.collection.children.link(col1)
    bpy.context.scene.collection.children.link(col2)
    
    settings = { "MultiCol1": temp_dir, "MultiCol2": temp_dir }
    text_data = bpy.data.texts.get("BlenderCollectionExporterSetting.json")
    text_data.clear()
    text_data.write(json.dumps(settings))
    
    success, message = export_collections(bpy.context, [col1, col2])
    assert success is True, f"複数エクスポート失敗: {message}"
    
    file1 = os.path.join(temp_dir, "MultiCol1.blend")
    file2 = os.path.join(temp_dir, "MultiCol2.blend")
    assert os.path.exists(file1), "MultiCol1がエクスポートされていません"
    assert os.path.exists(file2), "MultiCol2がエクスポートされていません"
    
    # 掃除
    bpy.data.collections.remove(col1)
    bpy.data.collections.remove(col2)
    if os.path.exists(file1):
        os.remove(file1)
    if os.path.exists(file2):
        os.remove(file2)

# 機能概要
# 未保存状態でのエクスポート（エラー処理）のテスト
# 一度も保存されていない状態でエクスポートを実行した場合、ファイル出力が行われず適切にエラー終了することを確認する。
# 来歴
# - [VR002ID002-01] エラー処理の抜け漏れ対応
# 引数
# temp_dir：一時出力ディレクトリのパス
# 戻り値：なし
def test_VR002ID002_01_T01(temp_dir):
    """未保存状態でのエクスポート（エラー処理）"""
    # 現在のファイル状態を一時退避
    backup_file = os.path.join(temp_dir, "backup.blend")
    bpy.ops.wm.save_as_mainfile(filepath=backup_file)
    
    # 新規ファイルを作成して「未保存状態（filepathが空）」をエミュレート
    bpy.ops.wm.read_homefile(use_empty=True)
    
    col = bpy.data.collections.new("UnsavedCol")
    success, message = export_collections(bpy.context, [col])
    
    # 元のファイル状態に復元
    bpy.ops.wm.open_mainfile(filepath=backup_file)
    
    assert success is False, "未保存ファイルでもエクスポートが成功してしまいました"
    assert "You need to save blend file first" in message, f"予期せぬエラーメッセージ: {message}"

# 機能概要
# 名前衝突エラー（エラー処理）のテスト
# 大文字小文字の違いでファイル名衝突が発生しうる状態の場合、上書きを防ぐためエラー終了することを確認する。
# 来歴
# - [VR002ID002-01] エラー処理の抜け漏れ対応
# 引数
# temp_dir：一時出力ディレクトリのパス
# 戻り値：なし
def test_VR002ID002_01_T02(temp_dir):
    """名前衝突エラー（エラー処理）"""
    col1 = bpy.data.collections.new("Collision")
    col2 = bpy.data.collections.new("collision") # 大文字小文字違い
    bpy.context.scene.collection.children.link(col1)
    bpy.context.scene.collection.children.link(col2)
    
    success, message = export_collections(bpy.context, [col1, col2])
    
    # 掃除
    bpy.data.collections.remove(col1)
    bpy.data.collections.remove(col2)
    
    assert success is False, "名前衝突エラーが発生しませんでした"
    assert "Name collision detected" in message, f"予期せぬエラーメッセージ: {message}"

# 機能概要
# 禁則文字の自動置換テスト
# コレクション名にOSの禁則文字が含まれている場合、アンダースコア（_）に自動置換して正常に出力されることを確認する。
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# 引数
# temp_dir：一時出力ディレクトリのパス
# 戻り値：なし
def test_VR001ID001_01_T02(temp_dir):
    """禁則文字の自動置換テスト"""
    col_name = "Test/Model:01"
    safe_name = "Test_Model_01"
    collection = bpy.data.collections.new(col_name)
    bpy.context.scene.collection.children.link(collection)
    
    settings = { col_name: temp_dir }
    text_data = bpy.data.texts.get("BlenderCollectionExporterSetting.json")
    if not text_data:
        text_data = bpy.data.texts.new("BlenderCollectionExporterSetting.json")
    text_data.clear()
    text_data.write(json.dumps(settings))
    
    success, message = export_collections(bpy.context, [collection])
    assert success is True, f"禁則文字エクスポート失敗: {message}"
    
    expected_file = os.path.join(temp_dir, f"{safe_name}.blend")
    assert os.path.exists(expected_file), f"置換された名前のファイルが存在しません: {expected_file}"
    
    # 掃除
    bpy.data.collections.remove(collection)
    if os.path.exists(expected_file):
        os.remove(expected_file)

# 機能概要
# 子コレクションを含むエクスポートテスト
# 親コレクション内に子コレクション（ネスト構造）が存在する場合でも、エラーなく出力されることを確認する。
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# 引数
# temp_dir：一時出力ディレクトリのパス
# 戻り値：なし
def test_VR001ID001_01_T03(temp_dir):
    """子コレクションを含むエクスポートテスト"""
    parent_col = bpy.data.collections.new("ParentCol")
    child_col = bpy.data.collections.new("ChildCol")
    parent_col.children.link(child_col)
    bpy.context.scene.collection.children.link(parent_col)
    
    settings = { "ParentCol": temp_dir }
    text_data = bpy.data.texts.get("BlenderCollectionExporterSetting.json")
    text_data.clear()
    text_data.write(json.dumps(settings))
    
    success, message = export_collections(bpy.context, [parent_col])
    assert success is True, f"子コレクションを含むエクスポート失敗: {message}"
    
    expected_file = os.path.join(temp_dir, "ParentCol.blend")
    assert os.path.exists(expected_file), "ファイルが存在しません"
    
    # 掃除
    bpy.data.collections.remove(parent_col)
    bpy.data.collections.remove(child_col)
    if os.path.exists(expected_file):
        os.remove(expected_file)

# 機能概要
# 未作成フォルダの自動作成テスト
# 存在しない深い階層の出力先パスが指定された場合、自動的にフォルダが作成されて出力されることを確認する。
# 来歴
# - [VR001ID001-02] コレクション毎のパス設定と複数選択対応
# 引数
# temp_dir：一時出力ディレクトリのパス
# 戻り値：なし
def test_VR001ID001_02_T02(temp_dir):
    """未作成フォルダの自動作成テスト"""
    col = bpy.data.collections.new("AutoDirCol")
    bpy.context.scene.collection.children.link(col)
    
    deep_dir = os.path.join(temp_dir, "new_folder", "sub_folder")
    settings = { "AutoDirCol": deep_dir }
    text_data = bpy.data.texts.get("BlenderCollectionExporterSetting.json")
    text_data.clear()
    text_data.write(json.dumps(settings))
    
    success, message = export_collections(bpy.context, [col])
    assert success is True, f"自動フォルダ作成エクスポート失敗: {message}"
    
    expected_file = os.path.join(deep_dir, "AutoDirCol.blend")
    assert os.path.exists(expected_file), "深い階層にファイルが存在しません"
    
    # 掃除
    bpy.data.collections.remove(col)
    if os.path.exists(expected_file):
        os.remove(expected_file)

# 機能概要
# 設定ファイル（JSON）破損時のフォールバックテスト
# 不正なJSONフォーマットの場合、クラッシュせずにデフォルトのパス設定（//BlenderCollectionExporter）が適用されることを確認する。
# 来歴
# - [VR001ID001-02] コレクション毎のパス設定と複数選択対応
# 引数
# temp_dir：一時出力ディレクトリのパス
# 戻り値：なし
def test_VR001ID001_02_T03(temp_dir):
    """設定ファイル（JSON）破損時のフォールバックテスト"""
    col = bpy.data.collections.new("BrokenJsonCol")
    bpy.context.scene.collection.children.link(col)
    
    # 故意に壊れたJSONを書き込む
    text_data = bpy.data.texts.get("BlenderCollectionExporterSetting.json")
    text_data.clear()
    text_data.write("{ broken_json: [")
    
    success, message = export_collections(bpy.context, [col])
    assert success is True, f"JSON破損時のエクスポートが失敗しました: {message}"
    
    # デフォルトの //BlenderCollectionExporter フォルダに出力される
    # 今回 temp_dir 内に test_main.blend を保存しているため、同じ階層に BlenderCollectionExporter フォルダが作成される
    default_dir = os.path.join(temp_dir, "BlenderCollectionExporter")
    expected_file = os.path.join(default_dir, "BrokenJsonCol.blend")
    
    assert os.path.exists(expected_file), f"フォールバック先のファイルが存在しません: {expected_file}"
    
    # 掃除
    bpy.data.collections.remove(col)
    if os.path.exists(expected_file):
        os.remove(expected_file)

def run_tests():
    print("--- 結合テスト（E2Eテスト）を開始します ---")
    
    src.register()
    
    temp_dir = tempfile.mkdtemp()
    test_main = os.path.join(temp_dir, "test_main.blend")
    bpy.ops.wm.save_as_mainfile(filepath=test_main)
    
    tests = [
        test_VR001ID001_01_T01,
        test_VR001ID001_01_T02,
        test_VR001ID001_01_T03,
        test_VR001ID001_02_T01,
        test_VR001ID001_02_T02,
        test_VR001ID001_02_T03,
        test_VR002ID002_01_T01,
        test_VR002ID002_01_T02,
    ]
    
    for test_func in tests:
        print(f"[{test_func.__name__}] {test_func.__doc__} を実行中...")
        test_func(temp_dir)
        print("  -> パスしました (OK)")
        
    src.unregister()
    print("--- 結合テスト（E2Eテスト）が正常に完了しました ---")
    
    # カバレッジの終了とレポート出力
    if cov:
        cov.stop()
        cov.save()
        print("\n==================== コードカバレッジレポート ====================")
        cov.report(show_missing=True)
        print("==================================================================\n")

if __name__ == "__main__":
    try:
        run_tests()
    except Exception as e:
        if 'cov' in locals() and cov:
            cov.stop()
        print(f"\nテスト失敗: {e}")
        traceback.print_exc()
        sys.exit(1)
