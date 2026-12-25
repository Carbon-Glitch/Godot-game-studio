# 美术生产参考与适用范围

检索截止2026-11-03，窗口从2026-10-01开始。下表是本次核对结果；“仓库更新”与“方法新增”分开看。固定commit/选中文件/哈希见 [来源索引](../../assets/source-index.json)。完整交付包含6份选定文件快照，均未作为独立skill激活。

| 来源 | 核对日期/状态 | 用于本包 | 不直接移植 |
|---|---|---|---|
| [Layer skills](https://github.com/layerai/skills) | HEAD为11月2日上海时间；近期包含打包/依赖更新，不能说九宫格方法这天才诞生 | UI拆分、九宫格、图标语法、参考集策划 | Layer API/CU、训练服务与独立总控；GPT原生透明不采用其一律色幕建议 |
| [Aseprite Automation](https://github.com/aigengame/aseprite-automation) | 10月24日有0.5.2发布；skill最近实质帮助/schema修订为10月14日 | 可编辑源、显式加工、检查导出与Godot消费分开 | 外部Aseprite、Python3.13+/SPA依赖未安装；不声称已测试SPA |
| [GAM skills](https://github.com/hyhy111/gam-skills) | 10月17日上海时间创建，11月2日更新逐帧修图与背景指导 | 显式帧序、offset、时长与Godot交接 | GAM应用/自定义播放架构、默认背景/固定画幅；本包未接GAM应用 |
| [Stage Gen / FX Games](https://github.com/softmarshmallow/stage-gen) | 10月12日改名FX Games并切至Grida FX；锚点问题记录本身是9月旧经验 | 文件来源、原图/加工/消费者分离；锚点和UI状态/缩放语义 | 不安装完整FX；UI taxonomy内有尚未落地内容，不当已实现能力 |
| [AI Game Art Pipeline](https://github.com/ybuild-ai/ai-game-art-pipeline-skill) | HEAD为6月17日，非10—11月新增 | 按资产实际用途选静态/关键帧/视频路线 | 强制网格、最大连通域删碎片、固定阈值与全套色幕 |
| [Sprite Studio](https://github.com/JohnKinyanjui/sprite-maker) | HEAD为9月24日，非10—11月新增 | canonical主图、版本锚点、可编辑/骨骼路线 | 全量桌面应用、内部MCP和相似度自动验收；未运行其Rust rig |
| [OpenAI sprite-pipeline](https://github.com/openai/plugins/tree/0722921d5542fc593105c27bd52630babd8b8c2a/plugins/game-studio/skills/sprite-pipeline) | 沿用已下载固定快照 | 主帧参考、统一尺度、预览 | 不把整条生成或bottom-center对齐当所有动作的通用解法 |

## 可选工具怎么接

需要原生像素编辑或可编辑动画时才使用SPA/Aseprite：先确认实际安装，`spa version`、`spa info`和该命令的`--schema`，保存.aseprite与PNG/JSON。检查结果字段，不只看命令退出。没有这些工具时，本包PNG加工/Godot输出仍可独立运行；不为普通资产任务下载桌面应用或申请付费服务。

需要生成时使用当前宿主imagegen；抠图、语义切片或复杂骨骼需要专项能力时如实说明，不能把构建通过称作完成。研究里的演示/README不等于商业项目实测或行业统一最佳实践。

## 引擎与格式依据

- [Godot 4.7 SpriteFrames](https://docs.godotengine.org/en/4.7/classes/class_spriteframes.html)：帧duration与动画speed的时间关系。
- [StyleBoxTexture](https://docs.godotengine.org/en/4.7/classes/class_styleboxtexture.html)、[Theme](https://docs.godotengine.org/en/4.7/classes/class_theme.html)：纹理边距与控件主题。
- [AtlasTexture](https://docs.godotengine.org/en/4.7/classes/class_atlastexture.html)：region/filter_clip及平铺限制。
- [Aseprite CLI](https://www.aseprite.org/docs/cli/)、[Slices](https://www.aseprite.org/docs/slices/)：切片、trim、extrude与导出元数据。

本包独立编写加工与Godot导入脚本，吸收方法而非复制上述应用运行时。不能把本包JSON直接作为所有工具的通用格式；接入前按消费者真实字段转换。
