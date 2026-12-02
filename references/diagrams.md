# 図（SVG）の描き方

図はすべて SVG で描く。Mermaid は使わない。補足の書き込み、強調、囲み、なし／ありの比較を自由に描け、GitHub でも Confluence でも同じ作り方で済むから。そのかわり座標を自分で決めるので、崩れやすい。崩れを防ぐために、決まりを固定し、描いたら必ず画像にして見る。

## 目次
1. どの節にどんな図を描くか
2. キャンバスと文字
3. 箱・線・ラベルの置き方
4. 色の意味
5. 書き方（直しやすく、探せるように）
6. 雛形
7. 画像にして確かめる
8. 載せ方

---

## 1. どの節にどんな図を描くか

| 節 | 図 |
|---|---|
| README の全体像 | すべての部品と主なつながりの構成図 |
| §2 なぜ必要 | この部品が「ない場合」と「ある場合」を並べた比較の図 |
| §3 仕組み | 中の動き（入口から出口まで）、つながり、データの流れ。必要なら複数 |
| §6 壊れたとき | 故障がどこから広がるかの図、確かめる順番 |
| 流れのページ | 時間の順に部品を通る図（レーンを部品ごとに並べ、上から下へ） |

1つの図には1つの話だけを描く。言いたいことが2つあれば、図を2つにする。

## 2. キャンバスと文字

- 幅は 1200 に固定する（`viewBox="0 0 1200 H"`、`width="1200"`）。高さ H は 900 以下。
- 背景に明るい色の四角を敷く（`#FFFFFF` か `#FAF7F2`）。透明のままだと、ダークモードの画面で文字が読めなくなる。
- 文字の大きさ: 箱の名前は 22px の太字、補足とラベルは 18px。18px より小さくしない。GitHub や Confluence は図を本文の幅（だいたい 800〜900px）に縮めて表示するので、それより小さい文字は読めなくなる。
- 書体: `font-family="'Hiragino Sans','Noto Sans JP','Yu Gothic','Meiryo',sans-serif"`。コードや識別子は `'SFMono-Regular',Menlo,Consolas,monospace`。
- 文字の幅の見積もり: 日本語は1字 ≈ 文字の大きさ、英数字は ≈ 0.6 倍、等幅も ≈ 0.6 倍。見る人の環境で書体が変わるので、見積もりに 15% の余裕を足す。
- SVG の文字は折り返さない。2行にするときは `<tspan x="…" dy="1.3em">` で行を分ける。

## 3. 箱・線・ラベルの置き方

- 箱の幅は、中の一番長い行の幅 + 左右の余白 32px 以上（2章の余裕込み）。
- 箱と箱の間は 40px 以上空ける。
- 線は箱の辺の中点（または同じ辺の上の点）から出し、縦と横だけで曲げる。箱の上を通さない。
- 矢印の頭は、向きのある線にだけ付ける。
- ラベルは線と箱から 8px 以上離す。線の上に重ねない。
- 囲み（環境、ネットワークの区切り、チーム）は破線の四角にし、名前は囲みの左上の内側に書く。
- 補足は図の中に書いてよい。細い引き出し線か、①②③の番号で場所を示す。番号を使うときは、本文で番号ごとに説明する。
- 1つの図に置くもの（箱・線・ラベル・囲み）は 24 個まで。超えるなら図を分ける。

## 4. 色の意味

色は意味ごとに決め、資料全体で変えない。色だけで意味を伝えず、文字（「NG」「失敗」「OK」など）も添える。

| 意味 | 塗り | 枠 |
|---|---|---|
| 説明している部品（主役） | `#E4F2F7` | `#2A7B9B` |
| ほかの部品 | `#FFFDF9` | `#A89F92` |
| データの置き場（DB、バケット） | `#EEEAF6` | `#7B6DAA` |
| キューと非同期の処理 | `#FBF3DC` | `#A9821F` |
| 外部（SaaS、他チーム） | `#F1EEE9` | `#8A8075`（破線） |
| 困ること・失敗・NG | `#FBE4DE` | `#B8401F` |
| 解決・正常・OK | `#E8F5EE` | `#2D8B55` |
| 強調したい線 | — | `#D94F30`（太さ 3） |
| ふつうの線 | — | `#7A7064`（太さ 2） |
| 非同期の線 | — | ふつうの線を破線に（`stroke-dasharray="8 6"`） |

図に3種類以上の意味の色を使うときは、図の右下に凡例を置く。

## 5. 書き方（直しやすく、探せるように）

- 先頭に `<title>`（図の題）と `<desc>`（図の内容を1〜2文）を入れる。
- その下に、箱の一覧をコメントで書く（名前、x、y、幅、高さ）。直すとき、座標の計算に使う。
- 1行に1つの要素を書く。並びは、背景 → 囲み → 箱 → 線 → ラベル → 補足 → 凡例。差分が読みやすくなる。
- 外部のファイル（画像、書体、スクリプト）を読み込まない。`<foreignObject>` と `<script>` は使わない。
- 図の結論の1文と、図に書いた大事な内容は、本文にも書く。画像の中の文字は検索に出てこない。

## 6. 雛形

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 420" width="1200" height="420" role="img" aria-labelledby="t d" font-family="'Hiragino Sans','Noto Sans JP','Yu Gothic','Meiryo',sans-serif">
<title id="t">注文の確定で通る部品</title>
<desc id="d">api-gateway が受けた注文を orders-api が orders-db に保存し、payment-queue に支払いの依頼を積む。</desc>
<!-- 箱の一覧（名前 x,y,幅,高さ）
     api-gateway    40,150,240,96
     orders-api     440,150,240,96
     orders-db      880,40,240,96
     payment-queue  880,260,240,96
     線: gateway→api は y=198、api→db は x=780 で折れる、api→queue は x=780 で折れる -->
<defs>
<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="14" markerHeight="14" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#7A7064"/></marker>
<marker id="arrow-hot" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="16" markerHeight="16" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#D94F30"/></marker>
</defs>
<rect x="0" y="0" width="1200" height="420" fill="#FAF7F2"/>
<rect x="40" y="150" width="240" height="96" rx="12" fill="#FFFDF9" stroke="#A89F92" stroke-width="2"/>
<rect x="440" y="150" width="240" height="96" rx="12" fill="#E4F2F7" stroke="#2A7B9B" stroke-width="3"/>
<rect x="880" y="40" width="240" height="96" rx="12" fill="#EEEAF6" stroke="#7B6DAA" stroke-width="2"/>
<rect x="880" y="260" width="240" height="96" rx="12" fill="#FBF3DC" stroke="#A9821F" stroke-width="2"/>
<text x="160" y="192" font-size="22" font-weight="700" text-anchor="middle" fill="#1F1B16">api-gateway</text>
<text x="160" y="224" font-size="18" text-anchor="middle" fill="#4A4238">外からの入口</text>
<text x="560" y="192" font-size="22" font-weight="700" text-anchor="middle" fill="#1F1B16">orders-api</text>
<text x="560" y="224" font-size="18" text-anchor="middle" fill="#4A4238">注文を確定する</text>
<text x="1000" y="82" font-size="22" font-weight="700" text-anchor="middle" fill="#1F1B16">orders-db</text>
<text x="1000" y="114" font-size="18" text-anchor="middle" fill="#4A4238">注文を保存</text>
<text x="1000" y="302" font-size="22" font-weight="700" text-anchor="middle" fill="#1F1B16">payment-queue</text>
<text x="1000" y="334" font-size="18" text-anchor="middle" fill="#4A4238">支払いの依頼</text>
<path d="M280 198 H440" stroke="#D94F30" stroke-width="3" fill="none" marker-end="url(#arrow-hot)"/>
<path d="M680 180 H780 V88 H880" stroke="#7A7064" stroke-width="2" fill="none" marker-end="url(#arrow)"/>
<path d="M680 216 H780 V308 H880" stroke="#7A7064" stroke-width="2" stroke-dasharray="8 6" fill="none" marker-end="url(#arrow)"/>
<text x="360" y="182" font-size="18" text-anchor="middle" fill="#B8401F" font-weight="700">POST /orders</text>
<text x="792" y="114" font-size="18" fill="#4A4238">INSERT</text>
<text x="792" y="296" font-size="18" fill="#4A4238">非同期</text>
</svg>
```

## 7. 画像にして確かめる

描いたら、載せる前に必ず画像にして目で見る。座標の計算だけでは、文字のはみ出しや重なりに気づけない。

```bash
scripts/render_svg.sh diagrams/<ID>-1.svg /tmp/<ID>-1.png
```

PNG を開いて、次を確かめる。
- 文字が箱からはみ出していない。意図しない所で切れていない
- ラベルが線や箱に重なっていない（8px 以上離れている）
- 線が箱を突き抜けていない。矢印の向きが合っている
- 一番小さい文字が、縮めて表示しても読める大きさか
- 色だけで意味を伝えていないか

直したら、もう一度だけ画像にして確かめる。確かめていない図は載せない。

## 8. 載せ方

- GitHub: Markdown から相対パスで載せる（`![注文の確定で通る部品](../diagrams/checkout-1.svg)`）。
- Confluence: SVG を添付ファイルとして上げ、画像として挿入する。SVG を表示できない設定の Confluence では、`scripts/render_svg.sh` で幅 2400 の PNG を作って代わりに上げ、SVG も添付として残す（直すときの元にする）。
- どちらでも、図のすぐ下に図の結論を1文で書く。
