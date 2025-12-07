# Google Cloud Run へのデプロイガイド (gcc9box_v01)

このガイドでは、`gcc9box_v01` アプリケーション（Claude 連携機能付き）を Google Cloud Run にデプロイする手順を説明します。

## 前提条件

1.  **Google Cloud Platform (GCP) アカウント**: 有効な請求先アカウントが設定された GCP プロジェクトが必要です。
2.  **Google Cloud SDK (gcloud CLI)**: ローカルマシンにインストールされ、認証されている必要があります。
3.  **API キー**:
    *   **Anthropic API Key** (Claude用): `sk-ant-...`
    *   **Google Gemini API Key** (オプション): `AIza...`

---

## ステップ 1: 必要なツールの準備

まず、Google Cloud SDK がインストールされていない場合は、[公式サイト](https://cloud.google.com/sdk/docs/install)からインストールしてください。

インストール後、以下のコマンドでログインとプロジェクト設定を行います。

```bash
# Google Cloud にログイン
gcloud auth login

# プロジェクトを設定 (YOUR_PROJECT_ID は実際のプロジェクトIDに置き換えてください)
gcloud config set project YOUR_PROJECT_ID
```

## ステップ 2: 必要な API の有効化

Cloud Run と Container Registry (または Artifact Registry) を使用するために、以下の API を有効化します。

```bash
gcloud services enable cloudbuild.googleapis.com run.googleapis.com
```

## ステップ 3: アプリケーションのデプロイ

以下のコマンドを実行して、アプリケーションをビルドし、Cloud Run にデプロイします。
このコマンドは、ソースコードを Google Cloud にアップロードし、コンテナをビルドしてデプロイします。

**注意**: `YOUR_ANTHROPIC_API_KEY` の部分は、実際の API キーに置き換えてください。

```bash
gcloud run deploy gcc9box-app \
  --source . \
  --platform managed \
  --region asia-northeast1 \
  --allow-unauthenticated \
  --set-env-vars ANTHROPIC_API_KEY="YOUR_ANTHROPIC_API_KEY",GOOGLE_API_KEY="YOUR_GOOGLE_API_KEY"
```

*   `--region asia-northeast1`: 東京リージョンを指定しています。
*   `--allow-unauthenticated`: インターネットからのアクセスを許可します（認証なしでアクセス可能）。
*   `--set-env-vars`: API キーなどの環境変数を設定します。

### オプション: 環境変数を後から設定する場合

デプロイコマンドにキーを含めたくない場合や、後から変更したい場合は、Google Cloud Console の Cloud Run の設定画面から「変数の編集とデプロイ」で環境変数を追加・変更できます。

## ステップ 4: デプロイの確認

デプロイが成功すると、以下のような URL が表示されます。

```
Service [gcc9box-app] revision [gcc9box-app-00001-xxx] has been deployed and is serving 100 percent of traffic.
Service URL: https://gcc9box-app-rx2345678-an.a.run.app
```

この URL にブラウザでアクセスして、アプリケーションが動作することを確認してください。「AI分析」タブで Claude が正常に動作するかテストしてください。

## トラブルシューティング

*   **ビルドエラー**: `requirements.txt` に必要なパッケージがすべて含まれているか確認してください。
*   **API エラー**: 環境変数 `ANTHROPIC_API_KEY` が正しく設定されているか確認してください。Cloud Console のログで詳細を確認できます。
*   **メモリ不足**: アプリケーションがクラッシュする場合は、Cloud Run のメモリ割り当てを増やすことを検討してください（例: `--memory 2Gi` をデプロイコマンドに追加）。

---

## 補足: ローカルでの Docker テスト (オプション)

Docker がインストールされている場合、デプロイ前にローカルで動作確認ができます。

1.  **ビルド**:
    ```bash
    docker build -t gcc9box-app .
    ```

2.  **実行**:
    ```bash
    docker run -p 8080:8080 -e ANTHROPIC_API_KEY="your_key" gcc9box-app
    ```

3.  **アクセス**: `http://localhost:8080`
