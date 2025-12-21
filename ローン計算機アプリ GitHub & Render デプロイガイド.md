# ローン計算機アプリ GitHub & Render デプロイガイド

このガイドでは、作成したReactアプリをローカル環境で構築し、GitHubにプッシュしてRenderで公開する手順を説明します。

## 手順 1: プロジェクトフォルダの作成

ターミナル（コマンドプロンプト）を開き、以下のコマンドを実行してフォルダを作成・移動します。

```
mkdir render_test
cd render_test
```

## 手順 2: 必要な設定ファイルの作成

このフォルダの中に、以下のファイルを作成してください。

### 1. `package.json`

（依存関係とビルドコマンドを定義します）

```
{
  "name": "loan-calculator",
  "private": true,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "lucide-react": "^0.344.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.64",
    "@types/react-dom": "^18.2.21",
    "@vitejs/plugin-react": "^4.2.1",
    "autoprefixer": "^10.4.18",
    "postcss": "^8.4.35",
    "tailwindcss": "^3.4.1",
    "vite": "^5.1.4"
  }
}
```

### 2. `vite.config.js`

（ビルドツールの設定です）

```
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
})
```

### 3. `tailwind.config.js`

（デザイン用CSSの設定です）

```
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
```

### 4. `postcss.config.js`

```
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
```

### 5. `index.html`

（アプリの入り口となるHTMLです）

```
<!doctype html>
<html lang="ja">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>ローン計算機</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
```

## 手順 3: ソースコードの配置

1. `src` という名前のフォルダを作成します。
    
2. その中に `main.jsx` と `index.css` を作成します。
    
3. **重要:** 先ほど作成した `calculator.jsx` の内容を `src/App.jsx` という名前で保存します。
    

**フォルダ構成のイメージ:**

```
render_test/
  ├── package.json
  ├── vite.config.js
  ├── tailwind.config.js
  ├── postcss.config.js
  ├── index.html
  └── src/
       ├── main.jsx   (新規作成)
       ├── index.css  (新規作成)
       └── App.jsx    (今の calculator.jsx をここに保存)
```

### `src/main.jsx` の中身

```
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
```

### `src/index.css` の中身

```
@tailwind base;
@tailwind components;
@tailwind utilities;

body {
  background-color: #111827; /* bg-gray-900 */
}
```

## 手順 4: GitHubへのプッシュ

すべてのファイルが準備できたら、ターミナルで以下のコマンドを順番に実行します。

```
# Gitの初期化
git init

# 全ファイルをステージング
git add .

# コミット
git commit -m "Initial commit: Loan Calculator App"

# ブランチ名をmainに変更（推奨）
git branch -M main

# リモートリポジトリを追加（あなたのURL）
git remote add origin [https://github.com/miyashitaosamujpr/render_test.git](https://github.com/miyashitaosamujpr/render_test.git)

# プッシュ
git push -u origin main
```

## 手順 5: Renderでの設定 (GitHubプッシュ後)

1. [Render.com](https://render.com/ "null") にログインし、「New +」ボタンから「Static Site」を選択します。
    
2. GitHubリポジトリ `render_test` を選択します。
    
3. 以下の設定を入力して作成します：
    
    - **Build Command:** `npm install && npm run build`
        
    - **Publish Directory:** `dist`
        

これでデプロイが完了し、ウェブ上でアプリが見られるようになります！