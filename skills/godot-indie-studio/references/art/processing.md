# 可重建加工与资产包

用 Python 和 Pillow 按已查验的矩形与锚点加工。

```text
python <skill>/scripts/studio_art.py build --manifest <assets.json> --out <new-build-dir>
python <skill>/scripts/studio_art.py build --manifest <assets.json> --out <new-build-dir> --ids hero,panel
python <skill>/scripts/studio_art.py verify --manifest <assets.json> --bundle <build-dir>
```

输出新目录；拒绝覆盖现有目录。每项生成独立帧，sprite另有固定格图集和regions，输出 `asset-index.json`、接触表及可播放 `gallery.html`。图库由同一清单生成，只作浏览/复核，不形成另一份资产事实源。

## 配方字段

顶层 `assets`、可选 `references`（风格/说明文件依赖）、`required_ids`（完整任务所需ID）。每项 `id/kind/size/frames`；kind为sprite、texture、nine_patch。路径相对清单。`references/prompt_file/generation/consumers/status`记录真实来源和用途。

frame的 `source` 是源图，`rect:[x,y,w,h]` 是原图像素矩形；省略rect表示整图。sprite必须显式给每帧裁片坐标内的 `pivot`，统一 `size` 及目标 `anchor`，用资产级同一 `scale` 缩放；输出偏移是anchor减缩放后的pivot。允许锚点落在画布边界，不把alpha包围框边缘当解剖锚点。会裁掉可见像素时失败，不能静默截断。

sprite的 `duration_ms` 是每帧真实播放时长，`animations`列每个动作的帧下标和loop。每帧显式给时长，漏填会用工具默认的 100ms，循环标记必填。图集不旋转、不trim，每格保留完整画布，边缘extrude可配置0..8；纹理预算 `max_texture_size` 按项目设，默认4096仅为工具上限，不是设备实测结论。

texture/nine_patch允许显式rect裁切与目标size缩放，只有一帧。九宫格的margins/content_margins采用最终尺寸坐标；工具不自动推导。`theme_bindings`如 `{"type":"Button","item":"normal"}`，仅绑定明确指定状态；可选 `modulate:[r,g,b,a]`（0..1）用独立StyleBox副本实现明确的状态调色。重复绑定报错，不静默覆盖。

`filter`为nearest/linear；不凭题材判断像素画。`require_transparency:true`要求存在全透明像素且非全空，拒绝只有alpha通道却没有透明空白的输出，但不会识别画进RGB的假棋盘或边缘残色。工具不自动做有损量化/统一调色；需要时在版本化源文件或Aseprite中明确处理后再输入。

## 重建

verify 按清单、加工脚本、输入与输出指纹查变化。required_not_built 列出未覆盖项。Aseprite 等紧凑图集先还原 trim、旋转、原始尺寸与偏移，再组帧。
