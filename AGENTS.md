# openclash-ruleset 工作指引

## 项目说明

OpenClash 自定义规则集仓库，自动从 [MetaCubeX/meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat) 同步合并规则，减少 rule-provider 数量，提高加载效率。

## 目录结构

```
├── .github/workflows/
│   ├── sync-rules.yml        # 每天 UTC 4:00 同步上游并构建、校验、提交
│   └── build-mrs.yml         # 修改规则列表后重建 .mrs
├── .github/scripts/
│   ├── setup-mihomo.sh       # 按固定版本和 SHA-256 安装转换工具，不提交二进制
│   ├── build-mrs.sh          # 合并自定义规则并转换全部列表
│   └── validate-lists.py     # 校验条目下限、域名/CIDR、MRS 魔数、PNG
├── rules/                    # 自定义输入、合并后的 .list、生成的 .mrs
├── assets/icons/             # 策略组图标
├── my-groups.yaml            # 主配置（策略组 + 规则 + rule-providers）
├── my-overwrite.conf         # 仅包含 LuCI 无法配置的加载、下载、凭据注入
└── README.md
```

## 规则合并对照

| 策略组 | 合并后的规则集 | 来源 |
|---|---|---|
| 全球直连 | `direct-all` | google-cn + category-games@cn + category-game-platforms-download + category-public-tracker + cn + private + geoip:cn + geoip:private + custom_direct |
| 即时通讯 | `instant-messaging` | category-communication + geoip:telegram |
| 社交媒体 | `social-media` | category-social-media-!cn + geoip:twitter + geoip:facebook |
| AI服务 | `ai-services` | openai + google-gemini + category-ai-!cn |
| 国外流媒体 | `global-streaming` | youtube + netflix + disney + hbo + primevideo + apple-tvplus + category-emby + category-entertainment + geoip:netflix |
| Spotify | `spotify` | spotify（独立规则集与策略组） |
| 游戏平台 | `game-platforms` | steam + category-games |
| GitHub | `github-all` | github + dev |
| 谷歌服务 | `google-all` | google + geoip:google |
| 自定义代理 | `custom_proxy` | 手动维护 |

合并前 39 个上游规则集 → 合并后 22 个 rule-provider（17 个 domain + 5 个 ipcidr）。

## 域名语法（修改规则时必读）

Mihomo `behavior: domain`：

- `example.com`：仅精确匹配该主机；
- `+.example.com`：匹配主域及所有子域，**自定义域名族默认用这种写法**；
- `.example.com`：仅匹配子域，不含主域。

`rules/custom_direct.domain.list`、`rules/dev.domain.list`、`rules/custom_proxy.domain.list` 是手工输入；`direct-all.*`、`github-all.*`、`*.mrs` 为生成物，不要直接编辑。修改输入列表并推送后由 `build-mrs.yml` 重建。

## 工作流程

- `sync-rules.yml` 每天 UTC 4:00 下载上游，curl 失败即停止并重试；所有 `.list` 做保守条目下限与格式校验；`.mrs` 校验 Zstd 魔数。
- Mihomo 转换工具固定为 `v1.19.36`，两个 workflow 都校验 SHA-256；不要恢复提交的 `.github/bin/mihomo`。
- 两个 workflow 共用 `concurrency: ruleset-main-write`，避免自动构建互相覆盖。

## 覆写与 LuCI 的边界

- `my-overwrite.conf` 只允许保留 `CONFIG_FILE`、`SUB_INFO_URL`、`DOWNLOAD_FILE`、`RESTART` 等 LuCI 表单无法表达的项目，以及 `EN_KEY` 注入。
- **不得在覆写模块的 `[General]` 中加入可在 LuCI 配置的项**：内核类型、Smart/LightGBM、DNS、IPv6、嗅探、规则代理开关、认证、端口、模式等。它们会覆盖网页设置。
- Smart/LightGBM 由用户在 LuCI 配置；旧的 `Overwrite-smart-LGBM-custom.conf` 已删除。
- `ENABLE_RULE_PROXY` 由 LuCI「规则设置 → 仅代理命中规则流量」控制；要保留 `MATCH,漏网之鱼` 须在网页关闭它，不写入模块。
- 大内存设备/标准加载等是用户环境选择；模板保持 `profile.store-fake-ip` 等由 OpenClash 自身生成。
- 代理集合 `override` 不设置 `skip-cert-verify`，保留订阅逐节点策略；`udp: true` 可保留。
- 健康检查间隔统一 300 秒，避免 45 节点每 10 秒测速造成无谓负载。
