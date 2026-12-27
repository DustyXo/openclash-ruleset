# OpenClash Ruleset

OpenClash 自定义规则集仓库，自动从 [MetaCubeX/meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat) 同步合并规则，减少 rule-provider 数量，提高加载效率。

## 目录结构

```
├── .github/workflows/
│   ├── sync-rules.yml        # 每天 UTC 4:00 拉取 MetaCubeX 合并规则并构建 .mrs
│   └── build-mrs.yml         # 修改规则列表后自动重建 .mrs
├── .github/scripts/
│   ├── setup-mihomo.sh       # 下载并校验固定版本的 Mihomo 转换工具
│   ├── build-mrs.sh          # 合并自定义规则并构建 .mrs
│   └── validate-lists.py     # 校验列表格式、条目下限、MRS 与图标
├── rules/
│   ├── custom_direct.domain.list       # [自定义] 直连域名（已合并到 direct-all）
│   ├── custom_proxy.domain.list        # [自定义] 代理域名（独立）
│   ├── dev.domain.list                 # [自定义] 开发域名（已合并到 github-all）
│   ├── *.domain.list / *.ip.list       # 合并或同步后的文本规则
│   └── *.mrs                           # 由 CI 生成的 Mihomo 二进制规则集
├── assets/icons/          # 策略组图标（CI 下载并校验 PNG）
├── my-groups.yaml         # OpenClash 主配置（策略组 + 规则 + 规则提供者）
├── my-overwrite.conf      # 仅处理无法在 LuCI 配置的加载、下载和凭据注入
└── README.md
```

## 规则合并对照

| 策略组 | 规则集 | 来源 |
|---|---|---|
| **全球直连** | `direct-all` | google-cn + category-games@cn + category-game-platforms-download + category-public-tracker + cn + private + geoip:cn + geoip:private + custom_direct |
| **即时通讯** | `instant-messaging` | category-communication + geoip:telegram |
| **社交媒体** | `social-media` | category-social-media-!cn + geoip:twitter + geoip:facebook |
| **AI服务** | `ai-services` | openai + google-gemini + category-ai-!cn |
| **国外流媒体** | `global-streaming` | youtube + netflix + disney + hbo + primevideo + apple-tvplus + category-emby + category-entertainment + geoip:netflix |
| **Spotify** | `spotify` | spotify（独立规则集与独立策略组） |
| **游戏平台** | `game-platforms` | steam + category-games |
| **GitHub** | `github-all` | github + dev |
| **谷歌服务** | `google-all` | google + geoip:google |
| **自定义代理** | `custom_proxy` | 手动维护 |

合并前：**39 个上游规则集** → 合并后：**22 个 rule-provider（17 个 domain + 5 个 ipcidr）**。

## 工作流程

### 自动同步（每日）

`sync-rules.yml` 每天 UTC 4:00（北京时间 12:00）自动：

1. 按固定版本和 SHA-256 下载 Mihomo 转换工具（不把二进制提交到仓库）；
2. 从 MetaCubeX 下载对应 `.list` 文件，失败会重试并让任务失败，不提交半成品；
3. 按策略组合并、去重，并校验条目下限与格式；
4. 构建并校验 `.mrs` 文件；
5. 提交推送至仓库。

### 手动更新

1. 编辑 `rules/*.domain.list` 或 `rules/*.ip.list`；
2. 推送到 GitHub 后，`build-mrs.yml` 使用同一套脚本重建并校验 `.mrs`；
3. 路由器 OpenClash 在规则集更新周期内拉取最新 `.mrs`。

> CI 的 domain 与 ipcidr 输出文件名必须分别为 `rules/${name}.mrs` 和 `rules/${name}-ip.mrs`，不能把 IP 规则写入同名 domain 文件。

## 自定义规则与域名写法

- `custom_direct.domain.list`：自定义直连域名（合并进 `direct-all`）
- `custom_proxy.domain.list`：自定义代理域名（独立 rule-provider）
- `dev.domain.list`：开发者常用域名（合并进 `github-all`）

Mihomo `behavior: domain` 的匹配语义：

| 写法 | 含义 |
|---|---|
| `example.com` | **仅精确匹配** `example.com` |
| `+.example.com` | 匹配 `example.com` 及任意层级子域（首选） |
| `.example.com` | 仅匹配子域，**不包含** `example.com` |

因此需要覆盖整个域名族时统一写 `+.example.com`；只有确实只针对某个字面主机时才使用裸域。仓库的三份自定义列表已按此规则规范化。

编辑并推送后，GitHub Actions 会自动重建 `.mrs`。不要手工编辑生成的 `direct-all`、`github-all` 或 MRS 文件。

## 使用方法

### OpenClash 路由器

1. 将 `my-groups.yaml` 上传到路由器 `/etc/openclash/config/my-groups.yaml`。
2. 打开 LuCI **服务 → OpenClash → 运行状态**，点击页面顶部 **Overwrite Module**，导入 `my-overwrite.conf` 并启用。
3. 在「匹配配置文件」中填 `all`，或填路由器当前入口配置的完整路径（例如 `/etc/openclash/config/HTT.yaml`）。`CONFIG_FILE` 是加载后切换到的目标配置，不是匹配条件。
4. 在模块环境变量中填写 `EN_KEY`，值为完整订阅 URL（含查询参数）。这是必填项；未设置时 `$EN_KEY` 展开为空，订阅节点无法获取。
5. 在 LuCI 配置需要的内核类型、Smart/LightGBM、DNS、IPv6、嗅探、规则代理等选项。
6. 启用模块并**重启 OpenClash**。

`my-overwrite.conf` 只保留这些不能由 LuCI 表单完成的功能：`CONFIG_FILE` 切换、`SUB_INFO_URL`、定时下载 `DOWNLOAD_FILE`、`RESTART`，以及环境变量 `EN_KEY` 的注入。**不要在模块里添加内核、Smart、DNS、IPv6、嗅探、认证或规则代理开关**，模块的 `[General]` 会在启动时写回 UCI，从而覆盖 LuCI 中设置的值。

> 早期仓库中的 `Overwrite-smart-LGBM-custom.conf` 已移除：它通过覆写强制设置大量 LuCI 选项。现在请在 LuCI 中设置内核类型、Smart 策略自动切换、LightGBM 和权重优先级，仓库不再覆盖这些选择。

### 未匹配流量走 `漏网之鱼`

`my-groups.yaml` 末尾保留 `MATCH,漏网之鱼`。请在 LuCI **插件设置 → 覆写设置 → 规则设置**中确认 **「仅代理命中规则流量」为关闭**（`ENABLE_RULE_PROXY=0`）。

- 关闭时：未命中显式规则的流量进入「漏网之鱼」，可在 LuCI 把它选为 `DIRECT`、节点或地区组。
- 开启时：OpenClash 会把运行配置中的 `MATCH,漏网之鱼` 改为 `MATCH,DIRECT`，并追加进程直连规则和端口 80/443 的代理规则；未命中显式规则的流量将直连。

这项属于网页可配置设置，因此模块不会覆盖它。

### 证书校验

`proxy-providers.Sub-store.override` 只强制 `udp: true`，不再设置 `skip-cert-verify`。这样各节点保留订阅里的证书校验策略：默认对 VLESS 校验证书，对声明自签证书的 Hysteria2 节点保持订阅原值。后续若要全量严格校验，应先确认 Hysteria2 服务端证书可验证。

## 自定义添加域名

1. 编辑对应 `.domain.list`，一行一个；通常添加 `+.example.com` 表示主域及所有子域，裸域只精确匹配。
2. 推送到 GitHub。
3. `build-mrs.yml` 自动重建 `.mrs`；路由器在 24 小时更新周期内拉取，或手动触发更新。

## 与 MetaCubeX 官方规则的关系

本仓库的大部分规则集内容源自 MetaCubeX 官方，主要改进是：

- **合并去重**：将多个相关规则集合并，减少 OpenClash 加载的 rule-provider 数量；
- **每日同步**：自动跟踪上游更新，并在落库前验证内容；
- **自定义混合**：可在合并规则中混入自定义域名，如 `custom_direct`、`dev`。
