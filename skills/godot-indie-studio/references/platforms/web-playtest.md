# 浏览器试玩

从开始到结果，操作受影响的路径。正常时钟看真实节奏，手动时钟查边界。用项目已有自动化或下方探针。触控、手柄、后台恢复、声音与性能由对应设备或工具验证。[现场诊断](../workflows/diagnostics.md)只在难复现时用。

## 接入约定


项目测试入口可暴露只读 `window.__studio.snapshot()`，返回当前可验证规则状态；已有 `window.render_game_to_text()` JSON输出也支持。记录坐标系、单位、相关模式、角色/敌人状态及生效数据版本。不要返回测试自己的期望值；状态应来自真正运行和绘制的数据。

手动模式另需 `window.__studio.clock === 'manual'` 和 `advance(ms)`，约定如下：

1. 测试入口由项目显式启用（例如开发入口参数）；进入时停掉自动模拟，零毫秒不能推进一帧。
2. `advance(ms)`复用正式更新路径和物理/计时策略，保留余数；不按每次调用向上取整，不遗漏冷却、AI、碰撞。
3. 推进完成后更新表现；snapshot返回规则状态，排除墙钟、随机调试字段和与规则无关的视觉动画。
4. reset/seed必须接到实际初始化，不在测试端伪造；重新启动仍以正常按钮/按键验收。

脚本检查手动模式空闲100ms内快照是否稳定，能发现常见双循环，但不能证明adapter完整、玩法确定或随机源全受控。复杂引擎难以可靠手动推进时选realtime，或用项目已验证的Playwright Clock测试路径；不要混用两套时钟。

## 运行

先启动项目已有服务。Node需能加载项目的 `playwright` 依赖及其浏览器；也可将 `PLAYWRIGHT_MODULE_PATH` 设为已有Playwright包的绝对目录。脚本不下载依赖或启动服务。

```text
node <skill>/scripts/web_probe.mjs --project <web-root> --url http://127.0.0.1:5173/?studio_test=manual --scenario <scenario.json> --report <new-run.json>
```

已有报告拒绝覆盖。`--headed`打开可见浏览器，`--channel msedge`等选择已安装且Playwright支持的浏览器；不传则使用Chromium。报告旁保存截图，先查看再判断可读性。

```json
{
  "clock": "manual",
  "target": "#game",
  "viewport": {"width":960,"height":640},
  "steps": [
    {"down":["ArrowRight"],"ms":200,
     "assertions":[{"path":"player.x","op":"gt","value":100}]},
    {"down":["Space"],"ms":50,"capture":true},
    {"up":["Space","ArrowRight"],"mouse":{"at":[0.5,0.5],"down":["left"]},"ms":50,
     "assertions":[{"path":"mode","op":"eq","value":"playing"}]},
    {"mouse":{"up":["left"]},"ms":0}
  ]
}
```

示例字段和数值必须换成当前游戏实际值。键名使用Playwright Keyboard格式。按住持续到释放，结束清理；每步先处理viewport/焦点/DOM点击，再释放/按下键鼠，再推进，最后采样与断言。`mouse.at`是目标元素内归一化坐标，目标应为无边框画布/输入面；游戏负责实际世界坐标换算。`focus`用于聚焦DOM选择器，`click`用于正常点击选择器。

断言支持 `eq/ne/gt/gte/lt/lte/approx/contains`；`approx`必须提供`tolerance`。路径不存在即失败，`ne`也不能让缺字段蒙混通过。零断言或缺adapter是skipped；缺Playwright/浏览器是unavailable；断言、JS、console error、请求失败或HTTP错误为failed。状态/退出码沿用 `passed=0/failed=1/skipped=2/unavailable=3`。

报告保存场景副本/指纹、输入时间、实测状态、断言、错误、浏览器版本和入口/锁文件指纹；工程源码/构建仍需保留对应版本，入口指纹不是完整源码证明。数值对照导出实际配置，再显式映射到balance输入。

看实际截图，核对角色、提示、HUD 与状态。动作用原速，声音要试听。版本比较见[实验](../workflows/experiments.md)。
