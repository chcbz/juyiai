# 公开工具搜索入口

目标：同一个 `/quick-tools/:code` 对用户和爬虫返回同一份初始 HTML，仍由现有 Vue 工具组件接管。不改变工具发布、下架、扫码或事项流程。微信 `scene` 是否单独收录须真机确认，不由本服务决定。

- 数据只来自 API 的 `/agent/public-tools`（已发布且列出，沿用现有最多 100 项）及公开工具详情。SEO 只取标题、简介，不执行 Agent 产物，不读作者草稿或数据库。目录、索引和工具是否允许收录均以同一公开列表为准。工具标题和简介改动发布后无需重建页面。
- 已发布未列出的工具保留直达，返回 `noindex`，不进目录/站点地图。不存在或已下架返回 404。草稿沿用 Vue 权限，入口附 `X-Robots-Tag: noindex`。工具 URL 的微信/渠道参数不进入 canonical。
- API 或渲染异常不产生伪造的空 sitemap / 404。返回临时失败，Nginx 对工具 HTML 保留原 SPA 启动脚本。响应不缓存。公开目录继续使用原页面，页面变化仅在初始 HTML。

## 发布与回退

1. 固定只含本次改动的 Web 候选，走根 `AGENTS.md` 的指定 SSH Worker / 受控 Web 发布流程。先发布更新后的 Service Worker，避免把工具 HTML 存进离线首页壳。
2. 单独固定本目录 renderer、service 和 `../ci/aliyun-flow/host/nginx/cyf-tool-seo-locations.conf` 的来源与 SHA。经授权将 renderer 安装到 `/usr/local/libexec/cyf/tool_pages.py`，安装并启动 `cyf-tool-seo.service`；先验证仅监听 `127.0.0.1:18763`，能用匿名 API 和当前生产 Web 壳渲染。服务不需要账户密钥。
3. 备份当前 vhost；只在 `kit.chaoyoufan.cn` TLS vhost 加入片段，注意正则 location 顺序。以同一 nginx 二进制 `-t` 后才 reload。对比首页、工具目录、图片转 PDF、PDF 抽页、草稿、缺失工具、sitemap 和旧微信扫码链路。校验正常 canonical 不带 query、关闭 JS 能读正文、启用 JS 能实际操作、没有将工具条目写进离线首页壳。回退时先撤下 Nginx 片段并验证，再停独立 renderer，原静态 sitemap 恢复。
4. 生产验收后提交网站 sitemap；在微信真机分别搜「聚义」「聚义 AI」「手机图片转 PDF」，记录首页/工具直达/未出现。区分可抓取、已提交、实际收录和搜索转化，不拿浏览器冒烟当排名证据。

验证入口：`python3 -B -m unittest discover -s ops/web-seo -v`，并复用 Web `tests/public-pwa-beta-entry.test.js`。Nginx 路由可先在独立 loopback 端口用实际公开 API 和当前生产 Web 壳做只读验收，不修改现用 vhost。
