# sector_delta

![test](https://github.com/SeiyaFukushima/sector_delta/actions/workflows/test.yml/badge.svg)

PCで動くレーシングシミュレータなどのセクター通過を受け取り、「今周がセクターごとのベストタイムの合計(理論的なベストタイム)に対して何秒遅れているか」をリアルタイムで配信する ROS 2 パッケージです。ゲームやデバイスがなくても、トピックを送るだけで動かせます。

## 動作環境

- Ubuntu 24.04 LTS
- ROS 2 Jazzy
- Python 3.12

上記の環境で GitHub Actions によるテストを行っています。

## インストール

```
$ mkdir -p ~/ros2_ws/src
$ cd ~/ros2_ws/src
$ git clone https://github.com/SeiyaFukushima/sector_delta.git
$ cd ~/ros2_ws
$ colcon build --packages-select sector_delta
$ source install/setup.bash
```

## 使い方

### デモ

セクター通過を自動で送るデモ用ノードと、本体のノードを同時に起動します。約5秒後から、周回ごとに delta が表示されます。`Ctrl+C` で終了します。

```
$ ros2 launch sector_delta demo.launch.py
```

### 手動で動かす

端末1でノードを起動します。

```
$ ros2 run sector_delta sector_delta
```

端末2で delta を表示します。

```
$ ros2 topic echo /delta
```

端末3でセクター通過を送ります。最初の1周は比較対象がないので、何も表示されません。2周目から表示されます。

```
$ for s in 3 1 2 3 1 2 3; do ros2 topic pub --once /sector std_msgs/msg/UInt8 "{data: $s}"; sleep 1; done
```

記録したベストを消すには、次のサービスを呼びます。

```
$ ros2 service call /reset std_srvs/srv/Empty
```

## ノード

### sector_delta

セクター通過の時刻から、セクターごとのベストを記録し、delta を計算します。時刻は、メッセージを受け取った時刻を使います。

セクター番号は 1 から `num_sectors` までで、最後のセクターを通過するとゴールライン通過になります。次に来るはずの番号以外が来ると、その周は比較に使わず、数え直します。範囲外の番号は警告を出して無視します。

| 種類 | 名前 | 型 | 説明 |
|---|---|---|---|
| サブスクライブ | `/sector` | `std_msgs/msg/UInt8` | 通過し終えたセクターの番号 |
| パブリッシュ | `/delta` | `std_msgs/msg/Float64` | 今周の経過時間から、そこまでのセクターのベストの合計を引いた値(秒)。+なら遅れています |
| パブリッシュ | `/theoretical_best` | `std_msgs/msg/Float64` | 全セクターのベストが揃ったときの合計(秒) |
| サービス | `/reset` | `std_srvs/srv/Empty` | 記録したベストを消去する |

パラメータ:

| 名前 | 型 | 既定値 | 説明 |
|---|---|---|---|
| `num_sectors` | int | 3 | セクターの数 |

### demo_sector_publisher

架空のコースを走っているものとして、セクター通過を `/sector` に送るデモ用ノードです。所要時間にはランダムなゆらぎが加わります。

| 種類 | 名前 | 型 | 説明 |
|---|---|---|---|
| パブリッシュ | `/sector` | `std_msgs/msg/UInt8` | 通過したセクターの番号 |

パラメータ:

| 名前 | 型 | 既定値 | 説明 |
|---|---|---|---|
| `sector_times` | double の配列 | `[3.0, 3.2, 2.8]` | セクターごとの所要時間(秒) |
| `jitter` | double | 0.3 | 所要時間に加えるゆらぎの幅(秒) |

## テスト

```
$ bash ~/ros2_ws/src/sector_delta/test/test.bash
```

単体テスト、launch での起動と delta の確認、不正な入力と `/reset` の確認を行います。

## ライセンス・謝辞

- このソフトウェアパッケージは、MIT ライセンスの下、再頒布および使用が許可されます。
- テストの構成(`test.bash` と GitHub Actions のワークフロー)は、ロボットシステム学の講義資料(CC BY-SA 4.0、鈴木 太郎、原著: 上田 隆一)を参考にしています。
- © 2026 Seiya Fukushima
