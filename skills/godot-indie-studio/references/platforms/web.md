# 原生 Web

定位游戏入口、锁文件、启动脚本和目标设备。沿用已有工具链。新工程先查[技术选型](../research.md)，按核心需求决定。

- 小玩法可直接用 Canvas 2D，输入和生命周期自己管理。精灵、房间、相机与碰撞都需要时考虑 Phaser。已有模拟层主要缺渲染时考虑 PixiJS。
- 文字、菜单与卡牌可用 DOM。3D 按项目选 Three.js 或 React Three Fiber。
- 触控目标单独检查动作映射、可见范围、拇指遮挡、缩放与字体换行。

写代码读[运行](web-runtime.md)，测试读[浏览器验证](web-playtest.md)，构建发行读[交付](web-delivery.md)。[美术](../art/pipeline.md)产出的 PNG、区域、锚点与时长按项目加载器转换。[技术来源](web-sources.md)
