# 执行工具

本页介绍Python工具；Web浏览器工具另见 [Web验证](platforms/web-playtest.md)，需Node与Playwright。下列Python命令使用标准库；资产接触表另需Pillow。Godot命令需要实际引擎，可传 `--godot <exe>` 或设置 `GODOT_BIN`。下文 `<skill>` 是本技能绝对路径，`<game>` 是含 `project.godot` 的工程；只有 `init --platform web` 和 `tasks` 也支持含 `package.json` 或 `index.html` 的Web根目录。`assets/balance`与引擎无关。

连招余量、配对试玩和画面差异用 [studio_lab.py](workflows/experiments.md)。

## 项目记录与接入

```text
python <skill>/scripts/studio.py init --project <game>
python <skill>/scripts/studio.py init --project <web-game> --platform web
python <skill>/scripts/studio.py tasks --project <game>
python <skill>/scripts/studio.py attach-runtime --project <game>
```

`init`只创建缺少的工作室记录；不替换已有设计。`attach-runtime`把两个工具复制到 `tools/indie_studio/`，不添加autoload、hooks或InputMap；已有不同内容时拒绝覆盖，先检查差异再迁移。

## 导入与脚本

```text
python <skill>/scripts/studio.py check --project <game> --godot <exe> --script scripts/player.gd --report <check.json>
```

运行真实Godot导入，再检查指定脚本。命令退出0但日志有脚本/引擎错误仍算失败。结果只说明执行过的检查，不说明游戏可玩或画面合格。

## 真实输入场景

主场景实现 `func studio_probe_snapshot() -> Dictionary`，返回与当前任务有关的状态。工具通过 `Input.parse_input_event()`驱动InputMap；不直接调用攻击/伤害函数。

```json
{
  "seed": 42,
  "frames": 90,
  "sample_every": 15,
  "events": [
    {"frame": 5, "action": "move_right", "pressed": true},
    {"frame": 15, "action": "attack", "pressed": true},
    {"frame": 16, "action": "attack", "pressed": false},
    {"frame": 40, "action": "move_right", "pressed": false}
  ],
  "assertions": [
    {"frame": 45, "path": "player.x", "op": "gt", "value": 10},
    {"frame": 89, "path": "errors", "op": "eq", "value": 0}
  ]
}
```

路径必须匹配项目真实快照，示例不是默认成功条件。支持 `eq/ne/gt/gte/lt/lte/approx/contains`，`approx`可带`tolerance`。鼠标事件使用`mouse_position:[x,y]`或`mouse_button:"left"/"right"`与`pressed`。

```text
python <skill>/scripts/studio.py probe --project <game> --godot <exe> --scenario <scenario.json> --report <run.json>
```

同帧事件可并发，按住状态持续到释放；结束会清理。输出引擎版本、场景指纹、时间轴副本、实际快照、断言与日志。无快照接口或零断言返回skipped；时间范围外的断言失败。

当前自有probe执行无头功能检查，**不生成视觉通过结论**。截图/录像使用实际显示环境与项目或上游Director/Godot工具；写明哪些能力实际执行过。动作通过不证明真人难度或乐趣。

## 从Resource取得数值

```text
python <skill>/scripts/studio.py export-resource --project <game> --godot <exe> --resource res://data/combat.tres --report <resource.json>
python <skill>/scripts/studio.py balance --input <resource.json> --report <balance.json>
```

导出脚本读取实际Resource的存储脚本属性，递归编码嵌套Resource/字典/数组，循环引用用路径表示。输出资源SHA256与Godot版本；不会执行字段之外的游戏规则。

数值模型支持`damage/attack_interval/target_hp/accuracy/uptime/crit_chance/crit_multiplier/flat_reduction`，也支持`attacker/target`对象。字段不同先显式转换并记录来源，不猜字段。概率缺省为完整命中/输出，属于模型假设，不能当实测。

报告包含理想命中次数、有效DPS、固定seed的显式概率模型TTK分布。它不模拟实际走位、碰撞、AI或技能连锁，不自动给“平衡/好玩”结论。

## 资产文件与接触表

```text
python <skill>/scripts/studio.py assets --input <assets.json> --report <assets-report.json>
```

manifest示例：

```json
{"assets":[{"id":"hero_idle","file":"hero.png","frame_size":[32,32],"columns":4,"rows":1,"frames":4,"anchor":[16,29],"require_alpha":true,"durations_ms":[120,120,120,120],"filter":"nearest","status":"placeholder","reference":"style-v1"}]}
```

文件相对manifest解析。支持margin/gutter；非像素画可用`filter:"linear"`。输出真实尺寸、alpha、空帧、文件指纹与标注锚点的接触表。循环接缝、画风与实际可读性需要观看，不由脚本打分。

## 状态与退出码

`passed=0`、`failed=1`、`skipped=2`、`unavailable=3`。passed仅限报告所列范围。报告中的`not_measured`不能省略后当作验收通过。复现使用保存的scenario和对应版本的工程；修改规则后保留旧报告。

## 美术加工与资源交付

`studio.py assets`保持原有资产文件检查语义。实际切图、统一画布/锚点、图集、图库、依赖陈旧检查用独立 `studio_art.py build/verify`；Godot接入用 `studio_art.py godot`。配方和边界见 [加工工具](art/processing.md) 与 [Godot美术交接](art/godot.md)。二者处理不同输入，不能把旧assets检查manifest直接当加工配方。
