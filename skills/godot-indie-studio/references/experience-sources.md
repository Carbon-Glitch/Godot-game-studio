# 体验方法的研究依据

这是按需查阅的来源说明，日常任务不必加载。下列方法帮助提出和检查设计假设，不是自动生成乐趣的公式。

## 体验设计参考

- **bunhine0452/ai-game-designer**，固定到 `e5ae0b776b8fe307a4a479a3acd45205de526e86`。取可推翻的体验假设、按段定位停滞/过载、把疑问交给具体试玩。未采用默认情绪0–10分、峰谷比例、闲置扣分/重试加分或任意通用阈值。它比本包1.0的泛体验说明更具体，不代表整体能力或实际玩家结果更强。[相关提交](https://github.com/bunhine0452/ai-game-designer/commit/3aa0be907379d84fbb08826fdd9f0e4032e08c71)
- **Ddrubok/bettermakegame**，固定到 `814c5c714df743d6625ee037391a6c25f1d67294`。取重要时刻的触发/预感/执行/变化/结果/恢复，以及表现、输入解释、规则、时钟的分工。方法已改写进战斗、表现与主程序岗位；不全量加载技术库，不增加自动审计。[选择与调校方法](https://github.com/Ddrubok/bettermakegame/blob/814c5c714df743d6625ee037391a6c25f1d67294/references/game-feel-selection.md)

## 一手设计与研究资料

| 来源 | 在本包中的用途 | 适用边界 |
|---|---|---|
| Hunicke、LeBlanc、Zubek，[MDA](https://users.cs.northwestern.edu/~hunicke/MDA.pdf) | 从希望产生的体验反推行为与规则；区分不同乐趣 | 原文明确不存在保证好玩的统一配方。叙事/审美与项目特殊性不能被表格抹平。 |
| Daniel Cook，[Interaction loops](https://lostgarden.com/2021/03/13/the-chemistry-of-game-design-2/) 与 [Loops and Arcs](https://lostgarden.com/2012/04/30/loops-and-arcs/) | 看见、预测、行动、反馈和理解的循环；区分可反复掌握的系统与一次性内容 | 作为设计模型使用，不继承文章中的全部生物学解释或“所有乐趣只有学习”的强结论。 |
| Ryan、Rigby、Przybylski，[The Motivational Pull of Video Games](https://selfdeterminationtheory.org/wp-content/uploads/2020/10/2006_RyanRigbyPrzybylski_MandE.pdf) | 留意自主、胜任、联结、直观控制与存在感 | 研究关联不是某个功能的保证；本包未复制问卷或生成心理测量得分。 |
| Michael Booth / Valve，[The AI Systems of Left 4 Dead](https://cdn.fastly.steamstatic.com/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf) | 压力、兑现和恢复的变化；区分节奏与难度 | 取设计思路，不照搬合作恐怖游戏的威胁分数、秒数、刷怪或动态难度。 |
| Moby Francke、Randy Lundeen / Valve，[Art Direction to Gameplay](https://cdn.fastly.steamstatic.com/apps/valve/2008/GameFest08_ArtInSource.pdf) | 视觉信息的读取顺序、轮廓、对比和场景识别 | 静态布局和源码只能支持假设，实际注意焦点需运行观察。 |
| Mike Ambinder / Valve，[Approach to Playtesting](https://cdn.fastly.steamstatic.com/apps/valve/2009/GDC2009_ValvesApproachToPlaytesting.pdf) | 设计假设→试玩实验→迭代；行为、报告与测量分开 | 观察会有偏差，边玩边讲会改变节奏，平均数可能掩盖差异；不从日志直接猜情绪。 |

1.1新增内容是对这些方法和当前项目需要的综合，不把任何来源当作完整创作权威。书籍/角色/Skill作者名称也不能替代运行与玩家证据。
