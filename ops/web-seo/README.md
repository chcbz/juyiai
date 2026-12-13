# 公开工具搜索入口

目标：同一个 `/quick-tools/:code` 对用户和爬虫返回同一份初始 HTML，仍由现有 Vue 工具组件接管。不改变工具发布、下架、扫码或事项流程。微信 `scene` 是否单独收录须真机确认，不由本服务决定。

- 数据只来自 API 的 `/agent/public-tools`（已发布且列出，沿用现有最多 100 项）及公开工具详情。SEO 只取标题、简介，不执行 Agent 产物，不读作者草稿或数据库。目录、索引和工具是否允许收录均以同一公开列表为准。工具标题和简介改动发布后无需重建页面。
- 已发布未列出的工具保留直达，返回 `noindex`，不进目录/站点地图。不存在或已下架返回 404。草稿沿用 Vue 权限，入口附 `X-Robots-Tag: noindex`。工具 URL 的微信/渠道参数不进入 canonical。
- API 或渲染异常不产生伪造的空 sitemap / 404。返回临时失败，Nginx 对工具 HTML 保留原 SPA 启动脚本。响应不缓存。公开目录继续使用原页面，页面变化仅在初始 HTML。

- 官网 `/` 在原 Web 壳中补充无 JavaScript 的工具目录链接。此入口不查工具 API；启用 JavaScript 时，由原 Vue 首页展示，页面样式和交互不变。渲染器不可用时，Nginx 直接退回原静态首页。

## 发布与回退

1. 固定只含本次改动的 Web 候选，走根 `AGENTS.md` 的指定 SSH Worker / 受控 Web 发布流程。先发布更新后的 Service Worker，避免把工具 HTML 存进离线首页壳。
2. 单独固定本目录 renderer、service 和 `../ci/aliyun-flow/host/nginx/cyf-tool-seo-locations.conf` 的来源与 SHA。经授权将 renderer 安装到 `/usr/local/libexec/cyf/tool_pages.py`，安装并启动 `cyf-tool-seo.service`；先验证仅监听 `127.0.0.1:18763`，能用匿名 API 和当前生产 Web 壳渲染。服务不需要账户密钥。
3. 备份当前 vhost；只在 `kit.chaoyoufan.cn` TLS vhost 加入片段，注意正则 location 顺序。以同一 nginx 二进制 `-t` 后才 reload。对比首页、工具目录、图片转 PDF、PDF 抽页、草稿、缺失工具、sitemap 和旧微信扫码链路。校验正常 canonical 不带 query、关闭 JS 能读正文、启用 JS 能实际操作、没有将工具条目写进离线首页壳。回退时先撤下 Nginx 片段并验证，再停独立 renderer，原静态 sitemap 恢复。
4. 生产验收后提交网站 sitemap；在微信真机分别搜「聚义」「聚义 AI」「手机图片转 PDF」，记录首页/工具直达/未出现。区分可抓取、已提交、实际收录和搜索转化，不拿浏览器冒烟当排名证据。

仅发布首页链接的候选不涉及 Web 产物：先切换 renderer、核对本机 `/`，再切 Nginx 片段；回退时先恢复 Nginx 片段，再恢复 renderer。验证关闭 JavaScript 时首页可以进入目录、正常首页仍加载 Vue，并在独立环境停掉候选 renderer 确认首页仍返回原静态壳和 HTTP 200。

验证入口：`python3 -B -m unittest discover -s ops/web-seo -v`，并复用 Web `tests/public-pwa-beta-entry.test.js`。Nginx 路由可先在独立 loopback 端口用实际公开 API 和当前生产 Web 壳做只读验收，不修改现用 vhost。

## 搜索平台验收（与 Web 发布分开）

| 环节 | 操作与证据 |
| --- | --- |
| 官网可抓取 | 匿名检查 `robots.txt` 指向 `sitemap.xml`，核对地图、公开目录和工具详情 canonical；记录实际数量，不能把这个结果当作已收录。 |
| 百度提交 | 用有站点权限的账号打开[百度搜索资源平台「普通收录」](https://ziyuan.baidu.com/linksubmit/index)，选择 `kit.chaoyoufan.cn`；如未登记则先完成站点验证。若该站点提供 Sitemap 提交入口，提交 `https://kit.chaoyoufan.cn/sitemap.xml` 并记录平台反馈；否则按页面提供的普通收录方式提交公开目录和重点工具的 canonical URL。未登录、待验证、已提交和已抓取分别记录。 |
| 微信小程序发布 | 微信包使用自己的 `miniprogram/juyiting/sitemap.json`，只允许公开入口 `pages/index/index`；下载、导入、横屏中转不参与搜索。新配置须随小程序包发布，不改变扫码 `scene`、页面跳转或权限，也不保证 `scene` 对应的 H5 工具被分别收录。 |
| 微信真机验收 | 发布后，从微信「搜一搜」分别搜索「聚义」「聚义 AI」「图片转PDF」「PDF抽页」；记录日期、搜索词、结果是否出现、实际跳转到首页还是目标工具。另扫一次已有工具码、走一次微信文件选择与下载回跳；扫码成功不等于搜索收录。 |
| 后续观察 | 用现有 Nginx 访问日志观察 `robots.txt`、`sitemap.xml`、`/quick-tools` 及详情的 HTTP 状态。爬虫 UA 是线索，不单独证明身份或收录；提交/收录以搜索平台可见证据为准，不把探测流量当搜索 PV/UV。 |

### 推广链接统计（按需）

在工具的公开 H5 地址上添加 `?utm_source=wechat&utm_campaign=print1213`，来源可用 `wechat`、`channels`、`xiaohongshu`、`douyin`、`bilibili`。执行 `python3.11 ops/web-seo/channel_visits.py 2026-12-13 print1213` 按服务器日志当日时间和渠道、工具汇总成功文档请求；可用 `--log` 指定单个未压缩日志。没有行表示该日志没有匹配记录。仅统计实际带参 GET（排除已知机器人和测试 UA）；UV 为同组 IP+UA 近似去重，不能相加，不代表账号数、平台曝光、站内跳转、微信搜索、登录或下单。无新增访客标识或原始日志导出。
