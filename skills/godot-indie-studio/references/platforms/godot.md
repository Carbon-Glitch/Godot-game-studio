# Godot 执行适配

仅Godot工程加载；Godot导出Web仍使用本模块，导出产物的浏览器检查补读 [Web验证](web-playtest.md) 的普通操作部分，不假设GDScript具备JS快照接口。

选插件、导出方案或查陌生 API 时按[项目版本核实](../research.md)。

美术资源接入见 [Godot美术交接](../art/godot.md)，它生成独立资源并验证消费，不替换玩法规则。

读取 `project.godot`、实际引擎版本、语言、InputMap、导出preset。Resource定义与实例状态分离；区分GDScript引用计数、Node释放、C# GC。按实际版本查API，不自动升级。

`studio.py check`验证真实导入/指定脚本；`attach-runtime`与`probe`使用项目快照接口和真实InputMap。`export-resource`取得生效参数，`balance/assets`分别做显式模型和资产文件检查。命令与状态见 [工具](../tooling.md)。

真实导出与编辑器运行分别验证。无头probe不证明画面、声音和手感；本次改动涉及这些时看实际显示环境。
