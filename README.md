# OpenClash Ruleset

OpenClash 自定义规则集仓库，自动从 [MetaCubeX/meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat) 同步合并规则，减少 rule-provider 数量，提高加载效率。

## 目录结构

```
├── .github/workflows/
│   ├── sync-rules.yml        # 每天 UTC 4:00 拉取 MetaCubeX 合并规则 + 构建 .mrs
│   └── build-mrs.yml         # 手动更新 .domain.list 时自动构建 .mrs
├── rules/
│   ├── custom_direct.domain.list   # [自定义] 直连域名列表（已合并到 direct-all）
│   ├── custom_proxy.domain.list    # [自定义] 代理域名列表
│   ├── dev.domain.list             # [自定义] 开发相关域名列表（已合并到 github-all）
│   ├── direct-all.domain.list      # [合并] 国内直连 → 全球直连
│   ├── instant-messaging.domain.list   # [合并] 即时通讯
│   ├── social-media.domain.list        # [合并] 社交媒体
│   ├── ai-services.domain.list         # [合并] AI服务
│   ├── global-streaming.domain.list    # [合并] 国外流媒体
│   ├── game-platforms.domain.list      # [合并] 游戏平台
│   ├── github-all.domain.list          # [合并] GitHub + dev
│   ├── google-all.domain.list          # [合并] 谷歌服务
│   ├── gfw.domain.list              # GFW 列表
│   ├── paypal.domain.list           # PayPal
│   ├── apple.domain.list            # 苹果服务
│   ├── microsoft.domain.list        # 微软服务
│   ├── tiktok.domain.list           # TikTok
│   └── bahamut.domain.list          # Bahamut
├── my-groups.yaml       # OpenClash 主配置文件（策略组 + 规则）
├── my-overwrite.conf    # 基础覆写模块（不强制切换内核类型）
├── Overwrite-smart-LGBM-custom.conf  # Smart 内核 + LightGBM 覆写模块
└── README.md
```

## 规则合并对照

| 策略组 | 合并后的规则集 | 来源 |
|---|---|---|
| **全球直连** | `direct-all` | google-cn + category-games@cn + category-game-platforms-download + category-public-tracker + cn + private + geoip:cn + geoip:private + custom_direct |
| **即时通讯** | `instant-messaging` | category-communication + geoip:telegram |
| **社交媒体** | `social-media` | category-social-media-!cn + geoip:twitter + geoip:facebook |
| **AI服务** | `ai-services` | openai + google-gemini + category-ai-!cn |
| **国外流媒体** | `global-streaming` | youtube + netflix + disney + hbo + primevideo + apple-tvplus + spotify + category-emby + category-entertainment + geoip:netflix |
| **游戏平台** | `game-platforms` | steam + category-games |
| **GitHub** | `github-all` | github + dev |
| **谷歌服务** | `google-all` | google + geoip:google |
| **自定义代理** | `custom_proxy` | 手动维护 |

合并前：**39 个上游规则集** → 合并后：**22 个 rule-provider（17 个 domain + 5 个 ipcidr）**

## 工作流程

### 自动同步（每日）
`sync-rules.yml` 每天 UTC 4:00（北京时间 12:00）自动：
1. 从 MetaCubeX 下载对应 `.list` 文件
2. 按策略组合并、去重
3. 用 mihomo 内核构建 `.mrs` 文件
4. 提交推送至仓库

### 手动更新
1. 编辑 `rules/*.domain.list` 文件
2. 推送后 `build-mrs.yml` 自动构建 `.mrs` 文件
3. 路由器 OpenClash 下次更新规则时会拉取最新 `.mrs`

> `build-mrs.yml` 的 domain 与 ipcidr 输出文件名必须分别为
> `rules/${name}.mrs` 和 `rules/${name}-ip.mrs`，不能把 IP 规则写入同名 domain 文件。

## 自定义规则说明

- `custom_direct.domain.list`：自定义直连域名（已合并到 `direct-all`）
- `custom_proxy.domain.list`：自定义代理域名（独立 rule-provider，未合并）
- `dev.domain.list`：开发者常用域名（已合并到 `github-all`）

编辑后推送即可，GitHub Actions 自动构建 `.mrs`。

## 策略组设计

- **5 个地区节点组**：香港 / 美国 / 日本 / 新加坡 / 台湾（基础配置使用 url-test；Smart 配置由插件转换为 smart）
- **自动选择**：所有节点中测速选最优
- **全球直连**：DIRECT
- **服务组**：即时通讯、社交媒体、GitHub、AI服务、谷歌 / 苹果 / 微软服务、国外流媒体、TikTok、游戏平台、测速工具 等
- **手动选择** + **漏网之鱼**：Select 类型，可手动切换节点

## 使用方法

### OpenClash 路由器

1. 将 `my-groups.yaml` 上传到路由器 `/etc/openclash/config/my-groups.yaml`。
2. 打开 LuCI **服务 → OpenClash → 运行状态**，点击页面顶部的 **Overwrite Module**。
   这里才是编辑模块文件的入口；「服务 → OpenClash → 覆写设置」是插件内置覆写选项页，
   不是本仓库模块文件的编辑入口。
3. 在 Overwrite Module 窗口点击 **添加新模块**，选择仓库中的
   `my-overwrite.conf`（基础版）或 `Overwrite-smart-LGBM-custom.conf`
   （Smart 内核 + LightGBM 版）导入。两个模块**只能启用一个**。
   - 基础版不写 `CORE_TYPE`，沿用路由器现有内核和 Smart 全局设置。
   - Smart 版设置 `CORE_TYPE = Smart`，需要路由器已安装 Smart 内核。
4. 在模块的「匹配配置文件」中填 `all`，或填路由器**当前正在使用**的配置完整路径
   （例如 `/etc/openclash/config/HTT.yaml`）。只填 `my-groups.yaml` 不会匹配；
   模块里的 `CONFIG_FILE` 是加载后要切换到的目标配置，不是匹配条件。
5. 在模块的环境变量中添加 **`EN_KEY`**，值填**完整的订阅 URL**（包含 `https://` 和全部查询参数）。
   这是必填项：未设置时 `$EN_KEY` 会展开为空字符串，`[Overwrite]` 会把
   `proxy-providers.Sub-store.url` 写成空值，订阅节点无法获取。
6. 打开模块的启用开关并**重启 OpenClash**。只保存文件不会重新生成运行配置。

最小可用模块内容如下；仓库里的两个正式模块也是相同的 `[General]` + `[Overwrite]` 结构，
无需额外添加 `[YAML]` 段：

```ini
[General]
CONFIG_FILE = /etc/openclash/config/my-groups.yaml
ENABLE_CUSTOM_CLASH_RULES = 1
ENABLE_RULE_PROXY = 0
SUB_INFO_URL = $EN_KEY

[Overwrite]
ruby_map_edit "$CONFIG_FILE" "['proxy-providers']" "Sub-store" "['url']" "$EN_KEY"
```

模块必须包含至少一个可识别的段头（`[General]` / `[Overwrite]` / `[YAML]`）；
缺少段头的裸 `config_file: my-groups.yaml` 会被 OpenClash 判定为内容无效并跳过。

首次使用时请先手动上传 `my-groups.yaml`。仓库模块中的每周下载设置为
`force=false`：文件已存在时启动阶段不再联网下载，避免内核尚未启动、直连 GitHub
失败时整个模块被跳过。每周规则更新仍由 cron 完成。

### 未匹配流量走 `漏网之鱼`

仓库的两份模块都设置 `ENABLE_RULE_PROXY = 0`。此时 OpenClash 保留
`my-groups.yaml` 末尾的 `MATCH,漏网之鱼`，未命中显式规则的流量交给“漏网之鱼”策略组；
在 LuCI 中把该组选为 `DIRECT` 即直连，选为某个地区组或具体节点即走对应代理。

如果把 `ENABLE_RULE_PROXY` 改为 `1`，当前 OpenClash 会仅代理命中规则的流量，
把运行配置中的 `MATCH,漏网之鱼` 改写为 `MATCH,DIRECT`，并追加进程直连规则及
目标端口 80/443 指向“漏网之鱼”的规则。此时**未命中显式规则的流量会直连，
不会走“漏网之鱼”**。

### 自定义添加域名

1. 编辑对应 `.domain.list` 文件，添加域名（一行一个，支持 `+.` 前缀表示域名及子域名）
2. 推送至 GitHub
3. GitHub Actions 自动构建 `.mrs`
4. 路由器 OpenClash 24 小时内自动拉取更新，或手动触发更新

## 与 MetaCubeX 官方规则的关系

本仓库的大部分规则集内容源自 MetaCubeX 官方，优势在于：
- **合并去重**：多个相关规则集合并为一个，OpenClash 只需加载 22 个 rule-provider（17 个 domain + 5 个 ipcidr，原需 39 个）
- **每日同步**：自动跟踪上游更新
- **自定义混合**：可在合并规则中混入自定义域名（如 `custom_direct` 合并进 `direct-all`）
