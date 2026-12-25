# Web 模块参考与取舍

核查日期：2026-11-01。采用方法和任务路由，不安装第二套总控。来源指纹见 [source-index.json](../../assets/source-index.json)；完整交付包另含选定目录快照与研究记录，单独安装本skill即可使用。

| 来源 | 采用 | 裁剪与限制 |
|---|---|---|
| [openai/plugins · game-studio](https://github.com/openai/plugins/tree/0722921d5542fc593105c27bd52630babd8b8c2a/plugins/game-studio) | Web引擎分流，规则/表现/输入边界，Phaser执行，战场优先的UI，真实浏览器操作与截图 | 保留现有八岗位；不硬性要求模拟完全脱离框架、全部HUD用DOM、固定UI覆盖率或自动兼容移动端 |
| [phaserjs/phaser 官方skills](https://github.com/phaserjs/phaser/tree/02d8931b626d9764c133cbb3fbf99966c03c757c/skills) | 场景生命周期、资源加载、游戏配置及缩放/指针坐标 | 当前快照以Phaser 4为主；已有3.x工程查对应版本，不复制4.x API或升级工程；不是跨引擎运行工具 |
| [openai/skills · develop-web-game 历史版本](https://github.com/openai/skills/tree/0ed635aad23fb73b98f75e0f99f407ffcaeba4ea/skills/.curated/develop-web-game) | 小段输入→状态快照→截图→修正，render_game_to_text兼容入口 | 已由[移除提交](https://github.com/openai/skills/commit/11c643813b4645ca9f25d49ca180697732e0141a)从当前精选目录删除，不能标成当前推荐安装包。不搬其全局计时器包装、另建progress.md、固定F全屏或每次穷尽测试要求 |

`web_probe.mjs`为本包独立实现：明确manual/realtime、持有输入、字段存在性断言、错误分类、报告留存。未复制上游client，避免把真实时间等待误称确定性，也不叠加第二个游戏循环。

实现时按实际版本查以下一手资料，不能把参考页的最新版本当成项目版本：

- [Phaser场景生命周期](https://phaser.io/oss/docs/phaser/concepts/scenes)：shutdown与destroy的区别。
- [Phaser 3.90 Game API](https://docs.phaser.io/api-documentation/3.90.0/class/game)：既有3.x工程的版本化例子。
- [MDN requestAnimationFrame](https://developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame)与[Page Visibility](https://developer.mozilla.org/en-US/docs/Web/API/Page_Visibility_API)：显示帧、后台暂停与恢复。
- [MDN pointercancel](https://developer.mozilla.org/en-US/docs/Web/API/Element/pointercancel_event)：指针动作被浏览器取消时的收尾。
- [MDN音频自动播放](https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Autoplay)：用户激活与解锁失败。
- [Playwright Keyboard](https://playwright.dev/docs/api/class-keyboard)：浏览器输入。
- [Playwright Clock](https://playwright.dev/docs/clock)：如项目需要控制浏览器计时器，必须在页面计时器使用前安装；本包probe不采用此模式，也不将setFixedTime等同停止rAF。
