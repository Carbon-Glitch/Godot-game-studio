# Godot美术交接

先读目标项目版本与已有模块。资产工具只产生视觉资源，不修改移动/伤害/命中范围、UI行为或场景布局；接入已有消费者时遵守它的接口。

## 自动资源路径

```text
python <skill>/scripts/studio_art.py godot --manifest <assets.json> --bundle <build-dir> --project <game> --target art/generated/v2 --godot <exe>
```

先验证包未陈旧，再复制到工程内新的目标目录，运行真实Godot导入和资源生成。目标已存在则停止，使用新版本或明确比较后迁移。不改已有autoload、项目主场景、旧Theme或玩法脚本。

| 清单类型 | 输出 | 游戏如何使用 |
|---|---|---|
| sprite | PNG图集、AtlasTexture region、SpriteFrames、AnimatedSprite2D的visual.tscn | 作为角色视觉子节点或替换既有动画资源，由角色状态机调用play |
| texture | PNG与Sprite2D visual.tscn | 场景装饰/道具视觉；UI直接读PNG |
| nine_patch | StyleBoxTexture `.tres`、按声明合成的Theme `.tres` | 赋给相关Control树或局部theme override |

SpriteFrames速度设1，frame duration用毫秒/1000，保留实际时长；输出node centered=false、offset=-anchor，图集完整画布保证动画切帧不丢锚点。运行时不再trim或按每帧bbox重居中。生成视觉子场景不自动播放动作，游戏状态负责动作选择/暂停/打断。

StyleBoxTexture给Theme/Control用；NinePatchRect的texture需要Texture2D，并分别填patch_margin，不能把StyleBoxTexture当Texture2D赋给它。TextureButton通常使用各状态Texture2D；Button使用Theme的stylebox，按现有控件类型接。

## 其余资产的配合

- 战斗：美术给关键姿势与事件时刻，程序把AnimationPlayer/状态机事件和规则对齐；攻击贴图尺寸不是Hitbox。武器挂点、特效出发点、脚点单独定义。
- TileSet/TileMapLayer：图集只解决像素分区，terrain连接、导航、碰撞、遮挡和自定义数据还需关卡语义。本工具不自动猜这些；以实际版本TileSetAtlasSource配置并放相邻地块检查接缝。
- Skeleton2D/Bone2D：分件重叠、关节、绘制顺序、背面补画与动作由骨骼资源处理；一个正面PNG不能自动给完整转身模型。复杂像素逐帧优先保留可编辑源。
- UI：字体、Control布局、Theme状态、TextureProgressBar与可点击区域分别接入。检查中文与本地化长文本；正式文字不从生成图OCR回填当真。
- Web：复用PNG、时长、regions和anchor JSON，再转换到项目Phaser/Pixi/Canvas的真实格式；不把本索引宣称成通用TexturePacker或Aseprite格式。

## 运行验收

实际加载场景，播放并打断动作，检查 offset、时长、UI 窄宽两版和焦点。保留画面与消费者路径。
