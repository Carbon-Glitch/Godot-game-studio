# Godot Game Studio · 一个人的 AI 游戏工作室

**你负责野心。让八个岗位一起把它做成能玩的那一关。**

[English](README.en.md) · [快速安装](#快速安装) · [看设计稿](examples/shadow_ferry/index.html) · [跑一遍战斗实验](#让数据拆穿手感错觉)

![Godot 4](https://img.shields.io/badge/Godot-4-478CBF?logo=godotengine&logoColor=white)
![Web games](https://img.shields.io/badge/Web-HTML5%20%2B%20Playwright-17634b)
![Agent Skill](https://img.shields.io/badge/Agent%20Skill-v1.5.0-222d37)
![Language](https://img.shields.io/badge/文档-简体中文-b84331)

Godot Game Studio 是为 **Godot 4 和原生 Web 游戏**打造的 AI 游戏开发 Skill。把玩法创意、战斗设计、数值平衡、美术指导、资产加工和自动化试玩装进一个入口。尤其适合做 2D 动作游戏、Roguelite 和独立游戏原型。

![借影渡概念交互稿。朱红丝线把白鹭的影子缝成一座桥，运药的小船被挡在桥下。](examples/shadow_ferry/hold.png)

> **如果你能把影子缝成一座桥，你会让谁先过河？**
>
> 你只有一枚针。留针，跨过鹭影，赶在落闸前进城。拔针，桥散了，运药的船才能走。  
> 船夫说，药我先送。你从芦苇滩绕，别踩白的，底下是空的。

这是仓库里的原创交互设计稿 **《借影渡》**。同一枚针决定了玩家的动作、关卡的两条路、船夫的态度，也决定了整幅画唯一一抹朱红该放在哪。

[看拔针后的画面](examples/shadow_ferry/cut.png) · [读设计取舍](examples/shadow_ferry/设计.md) · [下载独立 HTML](https://raw.githubusercontent.com/Carbon-Glitch/Godot-game-studio/main/examples/shadow_ferry/index.html)（保存后用浏览器打开，可切换两种选择）

## 快速安装

在支持 Agent Skills 的工具中使用。已安装 Node.js 时，可通过 [Skills CLI](https://github.com/vercel-labs/skills) 选择目标代理。

```bash
npx skills add Carbon-Glitch/Godot-game-studio --skill godot-indie-studio
```

也可以[下载仓库 ZIP](https://github.com/Carbon-Glitch/Godot-game-studio/archive/refs/heads/main.zip)，将 [godot-indie-studio](skills/godot-indie-studio) 整个目录复制到你的技能目录。Codex 可放在 `~/.codex/skills/`，Claude Code 可放在 `~/.claude/skills/`。已有同名技能时先保留本地改动。

打开你的游戏项目，可以这样开场。

```text
使用 $godot-indie-studio。我的肉鸽里，玩家拿到新武器后还是只会站桩输出。
先看项目里的武器和敌人，找出一个能让玩家主动换站位的点子。
拿同一间房试两种打法，选一个做进游戏，再告诉我实测发生了什么。
```

写策划可以直接开始。跑工程时按需准备 Godot 4、Python 3、Pillow 或 Node.js 与 Playwright。生图调用宿主已有的图像工具。[工具与依赖](skills/godot-indie-studio/references/tooling.md)

## 八个岗位，开工只叫用得上的人

八个岗位是同一个 Skill 按任务选用的专业方法。一次修手感，可能只需要战斗策划和主程序。

| 岗位 | 最该追问的一句话 | 交到你手里的东西 |
|---|---|---|
| [主策划](skills/godot-indie-studio/references/roles/lead-designer.md) | 玩家明天会把哪一幕讲给朋友听？ | 核心玩法、首局设计、该砍掉的功能 |
| [系统策划](skills/godot-indie-studio/references/roles/systems-designer.md) | 换个局面，玩家会改主意吗？ | 构筑联动、资源取舍、边界规则 |
| [数值策划](skills/godot-indie-studio/references/roles/balance-designer.md) | 降一点伤害，会多挨几次反击？ | 公式、击杀阈值、实战对照 |
| [剧情／文案](skills/godot-indie-studio/references/roles/narrative-writer.md) | 遮住名字，还听得出是谁说的吗？ | 可上屏对白、事件分支、跨局记忆 |
| [战斗策划](skills/godot-indie-studio/references/roles/combat-designer.md) | 第二刀明明按出来了，为什么打空？ | 招式时间轴、取消窗口、距离余量 |
| [关卡策划](skills/godot-indie-studio/references/roles/level-designer.md) | 这间房逼玩家做了什么新判断？ | 空间草图、遭遇顺序、生成约束 |
| [主美术](skills/godot-indie-studio/references/roles/art-director.md) | 缩成一张邮票，还认得出你的游戏吗？ | 黑白构图、色彩分工、角色剪影、资产规格 |
| [主程序](skills/godot-indie-studio/references/roles/lead-programmer.md) | 同一套操作，在发行版里还成立吗？ | 工程实现、性能定位、构建与验证 |

## 让数据拆穿手感错觉

**时间够了，刀却短了。** 示例中，目标在第 17 个模拟 tick 恢复，第二刀第 13 tick 已经生效。早了 4 tick，但双方间距 24，攻击只够到 18。先检查击退和追步，再决定要不要加快动画。

另一个实验在 **Godot 4.7.2** 里通过 InputMap 跑了两组配对测试。相同敌人、相同输入，改一处伤害。

| 目标生命 | 每击伤害 | 实际攻击次数 | 敌人剩余生命 |
|---:|---:|---:|---:|
| 14 | 7 | 2 | 0 |
| 14 | 6 | 2 | **2** |

少一点伤害，就跨过了两刀击杀的门槛。下面两条命令从仓库根目录运行，只需 Python 3，就能复算时序和已保存的 Godot 报告。

```bash
python skills/godot-indie-studio/scripts/studio_lab.py timing examples/combat/combo.json
python skills/godot-indie-studio/scripts/studio_lab.py compare examples/combat/combat.json
```

[原始观察与对照结果](examples/combat/) · [实验输入格式](skills/godot-indie-studio/references/workflows/experiments.md) · [如何接入自己的游戏](skills/godot-indie-studio/references/workflows/playtest.md)

这两组样本验证了工具能抓到数值差异。游戏好不好玩，还得看玩家下一局会怎么打。

## 从一张设定图，到引擎里的角色

| 制作环节 | 工作室能做什么 |
|---|---|
| [美术资产管理](skills/godot-indie-studio/references/art/pipeline.md) | 固定主参考，记录身份特征、提示词、源图与版本。源图变了，查出哪些产物需要重建 |
| [2D 角色动画](skills/godot-indie-studio/references/art/animation-2d.md) | 拆件、关节补画、转面和落脚设计。按指定锚点组帧，挥剑时不跟着剑尖重新居中 |
| [UI 与图集](skills/godot-indie-studio/references/art/processing.md) | 按配方切片、统一画布、扩展图集边缘，生成接触表与本地预览图库 |
| [Godot 美术接入](skills/godot-indie-studio/references/art/godot.md) | 生成 SpriteFrames、AnimatedSprite2D 视觉子场景、StyleBoxTexture 和 Theme |
| [特效与声音](skills/godot-indie-studio/references/art/vfx-audio.md) | 用同一条时间轴安排挥砍、接触、残留、音效分层和打断恢复 |

## 两条制作路线

**[Godot 4](skills/godot-indie-studio/references/platforms/godot.md)** 走真实引擎导入、GDScript 检查、Resource 数据读取、InputMap 回放与状态断言。Godot 导出网页也走这条路线。

**[原生 Web](skills/godot-indie-studio/references/platforms/web.md)** 沿用项目已有的 HTML、JavaScript、TypeScript、Canvas、Phaser、PixiJS 或 Three.js。用 [Playwright 探针](skills/godot-indie-studio/references/platforms/web-playtest.md)测试键鼠、失焦、缩放、重开和状态变化。自动断言需要游戏暴露真实状态快照。

## 下一次，试着这样指挥它

> **做一把舍不得丢的武器。** 设计一把每次格挡都会变短的剑。让它越短越危险，也越值得留下。拿两个具体房间证明。

> **把画风做出脾气。** 给这场海底葬礼做两个构图方向。一个让人先看见送葬队伍，一个让人先看见海里少了一条鱼。用游戏镜头选一个。

> **找出第一局最该删的东西。** 用独立新档走到第一次真正有意思的操作。中间哪些弹窗、说明和按钮可以推迟？改完再走一遍。

[技能入口](skills/godot-indie-studio/SKILL.md) · [46 个参考来源与取舍](skills/godot-indie-studio/assets/source-index.json) · [反馈问题](https://github.com/Carbon-Glitch/Godot-game-studio/issues)

