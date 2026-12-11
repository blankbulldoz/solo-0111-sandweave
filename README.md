# 砂纹 · 铸型压痕图交接台

以物理坐标复读铸型的离线压痕图，核定齐测、比较复扫和下载摘件。完整制件经确认交接后，可按摘要取回相同的字节。仓库内样件均为合成数据。

## 启动

需要 Python 3.10 或以上版本及其随附的 SQLite。无第三方 Python 依赖。

```bash
python3 -m compileall -q sandweave
python3 -m sandweave.server
```

用浏览器打开 `http://127.0.0.1:8111`。可用 `--port` 改端口，以 `--archive` 指定 SQLite 路径。默认档案位于 `.sandweave/impressions.sqlite`。

1. 点击「打开北模样件」。先查 `(-4, 12)`，确认零值仍为实测。再查第 `13` 行，缺测段为 `[-3, -2)`。
2. 点击「载入示例复扫件」再点「对读」。在默认 4 微米限差下，找到 1 个超差点和 2 个状态变化。可以把 `specimens/clipped.swm` 选为原件查看拒收，随后重新打开正常样件。
3. 填写矩形左上角和宽高，下载摘件并重新选入，窗口定位仍使用原绝对坐标。整面交接只接受整面原件。
4. 打开北模样件，将所见修订填为 `0` 并确认交接。取回历史里的原件，得到与上传字节完全相同的文件。发布 `repeat.swm` 时填写所见修订 `1`，现行版将变为 `3`。

`specimens/north.json` 是北模源表，`north-flat.swm`、`north-runs.swm` 是同一深度图的其他合法表示。`later.swm` 是修订 5。`wrong-mark.swm` 与 `clipped.swm` 是固定的合成拒收样件。`python3 -m sandweave.specimens` 可重新生成这些文件。`sandweave.examples.large` 提供稠密、稀疏和混合的 256 × 256 合成图面。

## HTTP 入口

`POST /api/<操作>` 接收 JSON 对象。`wire`、`left`、`right` 是制件字节的 Base64 表示，`area` 为 `{x,y,w,h}`。二进制成品响应类型为 `application/vnd.sandweave.map`。拒收以 JSON 返回类别、中文消息和可用的字节偏移或物理行。

| 操作 | 字段 |
| --- | --- |
| `mint` | `source`, `mode`（`auto`、`flat`、`runs`） |
| `inspect` | `wire` |
| `point` | `wire`, `x`, `y` |
| `gaps` | `wire`, `y` |
| `coverage` | `wire`, `area`, `threshold`（整数百分比） |
| `compare` | `left`, `right`, `tolerance`（微米） |
| `crop` | `wire`, `area`, `mode` |
| `publish` | `wire`, `expected`（所见现行修订，新型面用 0） |
| `recall` | `digest`（完整小写 SHA-256） |
| `history` | `panel`, `before`（不含边界，首页用 2147483648） |

## 工位走查

以下命令逐项用临时档案启动真实本机 HTTP 入口，覆盖成品复读、错误响应、坐标边界和交接状态。自动化测试在此健康基线延后。

```bash
for workflow in mint inspect point gaps coverage compare crop publish recall history; do
    python3 -m sandweave.walkthrough "$workflow" || exit 1
done
```
