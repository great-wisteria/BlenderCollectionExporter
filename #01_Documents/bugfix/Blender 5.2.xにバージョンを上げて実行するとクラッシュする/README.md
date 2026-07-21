# Blender 5.2.xにバージョンを上げて実行するとクラッシュする 仕様書

## 1. 概要 (Overview)
### 1.1 背景・課題
Blender 5.2.x環境にて、本プラグイン（BlenderCollectionExporter）を実行してコレクションを出力しようとすると、`BKE_view_layer_copy_data` 内部で `EXCEPTION_ACCESS_VIOLATION` が発生しクラッシュする。

### 1.2 目的・解決策
クラッシュの原因を特定し、将来の実装に向けた解決策（ワークアラウンド）をまとめる。具体的には、新規作成した一時シーンの `ViewLayer` が未初期化のまま `bpy.data.libraries.write` に渡される問題を回避する。

### 1.3 利用イメージ
ユーザーがこれまで通りアドオンからコレクション出力を実行しても、Blenderがクラッシュすることなく正常に `.blend` ファイルが生成されるようになる。

## 2. 要求項目・制約事項 (Requirements & Constraints)
| 要求ID | 要求項目 |
|---|---|
| [VR002ID001-01](#vr002id001-01) | `クラッシュ回避処理の実装` |

### 2.1 VR002ID001-01
`src/common/export_utils.py` のエクスポート処理において、一時シーン作成直後に以下の処理を挿入し、ViewLayerを初期化してから `bpy.data.libraries.write` を実行する。
1. 一時シーンをアクティブシーンに切り替える。
2. `context.evaluated_depsgraph_get().update()` を呼び出し依存関係グラフを更新する。
3. エクスポート完了後、元のアクティブシーンに確実に戻す。

## 3. クラス設計・データ構造 (Architecture)
変更なし。

## 4. 処理フロー・図解 (Workflow & Diagrams)
```mermaid
graph TD
    A[コレクション出力実行] --> B[一時シーン temp_scene 作成]
    B --> C[temp_scene にコレクションをリンク]
    C --> D[context.window.scene を temp_scene に変更]
    D --> E[context.evaluated_depsgraph_get の update を実行]
    E --> F[datablocks に temp_scene 等を追加]
    F --> G[bpy.data.libraries.write 実行]
    G --> H[アクティブシーンを元に戻す]
    H --> I[temp_scene 削除]
```

## 5. AIエージェント向け特記事項 (AI Context)
- Blender 2.8系以降、非アクティブな新規シーンを直接 `libraries.write` 等で処理しようとすると依存関係グラフやLayerCollectionが生成されておらずクラッシュする既知の問題がある。
- 背景モード実行時などを考慮し、`context.window` が存在する場合のみアクティブシーンの切り替えを行うよう配慮すること。

## 6. 影響範囲・変更対象ファイル (Affected Files)
- 変更ファイル: `src/common/export_utils.py` (対応: VR002ID001-01)

## 7. 関連手順書 (Related Manuals)
- [要求ID: VR002ID001-01] 本件に関する実装プロンプト（指示書）は別途 `AiImplementation_VR002ID001-01.md` として作成する予定である。
