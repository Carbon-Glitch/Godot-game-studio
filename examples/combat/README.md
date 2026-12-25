# Combat lab · 战斗实验

在仓库根目录运行，使用 Python 3.10 或更高版本。

```bash
python skills/godot-indie-studio/scripts/studio_lab.py timing examples/combat/combo.json
python skills/godot-indie-studio/scripts/studio_lab.py compare examples/combat/combat.json
```

[时间与射程](combo.json)输入的是同一模拟时间轴上的时刻和同一单位的距离。[预期结果](combo-result.json)里 ticks_left 为 4，distance_left 为 −6。这里假设起手合法，真正的碰撞要回游戏核对。

[配对清单](combat.json)关联两版 Godot 4.7.2 的探针记录。a 版每次伤害 7，b 版为 6，41 和 42 是两组种子。每份报告保留状态、引擎版本、输入计数、实测快照、断言和场景指纹，移除了本机目录、命令与日志路径。相邻的 .scenario.json 保留原始字节，修改换行也会改变指纹。

[预期对照](combat-result.json)中两版都出手两次，b 版两组敌人都剩 2 点生命。工具按场景和策略分组，区间由实验者设定。此目录提供复算数据。采集新报告需在游戏工程内接入[运行探针](../../skills/godot-indie-studio/references/tooling.md)。
