# 一次能改变决定的试玩

问一个能被推翻的问题。例如，缩短后摇能否让贴身第二刀接上，又不让长兵失去距离优势？先选局面、目标区间与例外，再看日志。工具路径为技能内 scripts/studio_lab.py，输出 JSON 到标准输出，输入中的文件相对 JSON 解析。

## 连招

运行 `python studio_lab.py timing hit.json`。把双方各自的停顿、取消、追步都折进同一条绝对 tick 轴，距离用同一单位。

```json
{"legal":4,"start":5,"active":13,"target_free":17,"gap":24,"reach":18}
```

假设最早能在第 4 tick 接招，第 5 tick 起手，第 13 tick 挥到，敌人第 17 tick 恢复。早了 4 tick，却短 6 个单位。先查距离。legal_start 为假时先查取消。卡在同一 tick 或刚好贴边要看实际结算与碰撞。曲线、多段和移动目标逐个关键时刻取样。

## 配对试玩

为目标游戏接[探针](../tooling.md)或 [Web 快照](../platforms/web-playtest.md)。记录真实命中、有效伤害、结束原因、技能可用次数和拾取。先用一条输入检查重开与新进程的起点和结算，查清残留计时器、存档和随机源。

脚本策略只读玩家可知的信息。分别做“看到预警就退”“贪完连段再退”等可描述的策略，改变反应延迟或决策条件。若研究跨局学习，用相同策略从同一存档分叉，另记局次、解锁和策略变化。自动轨迹给出行为线索，偏好留给真人。

`python studio_lab.py compare pairs.json` 读取现有探针的终局数值。每组保持输入、采样终点和种子相同。

```json
{"before":"v1","after":"v2","metrics":{"enemy.hp":[0,0],"player.attacks":[2,2]},
 "pairs":[{"scene":"bridge","strategy":"rush","seed":41,"a":"v1/run.json","b":"v2/run.json"}]}
```

Godot 报告旁保留同名 .scenario.json。Web 用 manual 模式，快照返回实际 seed。选择能确认测试正常执行的断言，把待比较目标放在 metrics。失败报告先查原因，单列未完成局。输出逐局值、分组差值中位数和超出区间数。版本、场景和策略标签由实验者提供，需与实测工程对应。

自适应策略会因局面改变而改按键。此时另按相同初始局面、策略版本和种子比较原始事件，保留首次分歧及回放。固定输入比较器仅接受相同输入。

## 画面

`python studio_lab.py frames shots.json` 需要 Pillow。输入示例 `{"frames":["a.png","b.png"],"region":[20,10,120,80]}`。固定相机与采样时间，用可选矩形隔离待查区域。输出相邻帧变化像素数量与区域内包围框。先排除有意的光影、粒子和 UI 动画，再回看原速。
