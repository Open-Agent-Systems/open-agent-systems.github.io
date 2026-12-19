# Open Agent Systems website

组织官网：<https://open-agent-systems.github.io>

此站点介绍组织宗旨、建设方向、共建原则与参与方式。项目内容待正式开源后再建设。

## 维护

- `content/en.json`：英文内容，访问路径 `/en/`。
- `content/zh-CN.json`：简体中文内容，默认首页 `/`。
- `/zh/` 保留为中文兼容入口，章节链接仍可访问，规范地址指向 `/`。
- `scripts/build.py`：使用 Python 3 标准库生成各语言页面、站点地图与 404。
- `docs/assets/`：样式与品牌图片，无第三方字体或运行依赖。
- `docs/`：生成后的发布文件；GitHub Pages 从 `main` 分支的 `/docs` 发布。

修改内容或模板后运行：

```sh
python3 scripts/build.py
python3 scripts/check.py
python3 -m http.server 8080 --directory docs
```

完成构建、检查及浏览器验证后，直接提交并推送 `main` 发布最新官网；不再要求设计预览确认。保留 Git 历史用于回退，详见 [RELEASING.md](RELEASING.md)。

新增语言时复制一个内容 JSON，修改 `lang`、`name`、`path` 并完整翻译字段。构建脚本自动增加页面、语言导航及站点地图。项目名和 GitHub 地址保持一致，建设方向与已交付能力应明确区分。

Git 提交遵循维护者的 GitHub 专用邮箱配置。不写入凭据、私有设计资料或本机运行数据。

## 首页设计与验证

官网采用 H 版。首屏使用红色标志、衬线标题和飞鸟群动画。中英文标题分别为「每个人的智能体团队」和「An agent team of your own」。修改文案时编辑两份语言文件。首屏布局在 `docs/assets/site.css`，动画在 `docs/assets/flock.js`。

`layers` 和 `capabilityInsights` 定义能力全景的八项能力及关联关系。`flow` 定义架构图中的十二个组件，`returnFlow` 说明授权、证据回传、结果合并与拒绝流程。`examples` 与八项能力一一对应。`reviews` 提供每个场景的两个选项及反馈。更改报告口径并重新验收后，发布审批回到第一步。报告案例的三个场景由 `journeys` 和 `journeySteps` 维护。每一步依次记录能力编号、标题、说明、负责人和核验依据。

构建后在中英文桌面和手机页面检查导航、语言切换、减少动态效果、案例步骤、关联能力和架构图下载。
