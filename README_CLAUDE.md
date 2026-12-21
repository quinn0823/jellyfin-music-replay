# Jellyfin Music Replay

此文件为 Claude Code (claude.ai/code) 讲解此工具的规范和逻辑。

## 声明

- 文内伪变量引用使用 Python f-string 格式 `{foo}` 表示；Curl 示例 Bash 代码块内用 `${bar}` 表示。
    - 例外：各 `*_REPLAY_TITLE_TEMPLATE` 内的 `{foo}` 为占位符，是传入的实际内容。
- Curl Bash 脚本仅展示请求内容，实际代码可以使用 Requests 库等方式。
- 本文涉及 Python、SQLite、Jellyfin API 等多种变量格式。实际代码变量名统一使用 Python 惯例的 `snake` 或 `constant` 格式。
- 虽本文用中文书写，但用户前端展示内容需使用英文。

## 变量

### 本地存储

保存到 `platformdirs.user_data_path('jellyfin-music-replay') / {变量名}` 指向的文本文件。有此文件时，优先从本地读取。

| 变量名      | 文件名      | 类型  | 值        | 说明                        |
| ----------- | ----------- | ----- | --------- | --------------------------- |
| `device_id` | `device_id` | `str` | 随机 UUID | 设备唯一 ID（鉴权请求头用） |

### 内部变量

| 变量名                 | 类型  | 值                        | 说明                       |
| ---------------------- | ----- | ------------------------- | -------------------------- |
| `MEDIA_BROWSER_CLIENT` | `str` | `'Jellyfin Music Replay'` | 客户端名称（鉴权请求头用） |
| `VERSION`              | `str` | `'0.1.0'`                 | 客户端版本（鉴权请求头用） |

### 环境变量

环境变量或存储于配置文件。有默认值的为可选配置项，允许此环境变量为空或不存在；`{}` 为占位符，用于程序自动生成。环境变量优先级：

1. 会话环境变量
2. 配置文件（不覆盖会话环境变量）：
    - 指定 `--config` 时，只读取该文件，不存在时在此创建示例文件并退出
    - 未指定 `--config` 时，读取首个存在的文件：
        1. 当前目录的 `config.env`（若存在）
        2. `platformdirs.user_config_path('jellyfin-music-replay') / 'config.env'`（若存在）
3. 默认值

当最终必需的环境变量缺失时，提示用户前往找到的配置文件（都不存在时，在 `platformdirs.user_config_path('jellyfin-music-replay')` 创建示例文件 `config.env`）填写。

| 变量名                           | 类型               | 默认值                       | 说明                               |
| -------------------------------- | ------------------ | ---------------------------- | ---------------------------------- |
| `DEVICE`                         | `str`              | `'Python'`                   | 设备名（鉴权请求头用）             |
| `JELLYFIN_URL`                   | `str`              |                              | Jellyfin JELLYFIN_URL              |
| `JELLYFIN_USERNAME`              | `str`              |                              | Jellyfin 用户名                    |
| `JELLYFIN_PASSWORD`              | `str`              |                              | Jellyfin 密码                      |
| `PLAYBACK_REPORTING_DB`          | `str`              |                              | 播放记录数据库路径                 |
| `IS_PUBLIC`                      | `bool`             | `false`                      | 是否允许公开访问播放列表           |
| `ALL_TIME_REPLAY`                | `bool`             | `true`                       | 生成全时段回忆                     |
| `ALL_TIME_REPLAY_LIMIT`          | `int`              | `100`                        | 全时段回忆数量限制（`0` 为不限制） |
| `ALL_TIME_REPLAY_TITLE_TEMPLATE` | `str`              | `'Replay All Time'`          | 全时段回忆标题模板                 |
| `YEAR_REPLAY`                    | `bool`             | `true`                       | 生成年度回忆                       |
| `YEAR_REPLAY_LIMIT`              | `int`              | `100`                        | 年度回忆数量限制（`0` 为不限制）   |
| `YEAR_REPLAY_YEAR_FORMAT`        | `str` (`strftime`) | `'%Y'`                       | 年度回忆年格式                     |
| `YEAR_REPLAY_TITLE_TEMPLATE`     | `str`              | `'Replay {year}'`            | 年回忆标题模板                     |
| `HALF_REPLAY`                    | `bool`             | `false`                      | 生成半年回忆                       |
| `HALF_REPLAY_LIMIT`              | `int`              | `75`                         | 半年回忆数量限制（`0` 为不限制）   |
| `HALF_REPLAY_YEAR_FORMAT`        | `str` (`strftime`) | `'%Y'`                       | 半年回忆年格式                     |
| `HALF_REPLAY_TITLE_TEMPLATE`     | `str`              | `'Replay {year} H{half}'`    | 半年回忆标题模板                   |
| `QUARTER_REPLAY`                 | `bool`             | `false`                      | 生成季度回忆                       |
| `QUARTER_REPLAY_LIMIT`           | `int`              | `50`                         | 季度回忆数量限制（`0` 为不限制）   |
| `QUARTER_REPLAY_YEAR_FORMAT`     | `str` (`strftime`) | `'%Y'`                       | 季度回忆年格式                     |
| `QUARTER_REPLAY_TITLE_TEMPLATE`  | `str`              | `'Replay {year} Q{quarter}'` | 季度回忆标题模板                   |
| `MONTH_REPLAY`                   | `bool`             | `false`                      | 生成月度回忆                       |
| `MONTH_REPLAY_LIMIT`             | `int`              | `25`                         | 月度回忆数量限制（`0` 为不限制）   |
| `MONTH_REPLAY_YEAR_FORMAT`       | `str` (`strftime`) | `'%Y'`                       | 月度回忆年格式                     |
| `MONTH_REPLAY_MONTH_FORMAT`      | `str` (`strftime`) | `'%m'`                       | 月度回忆月格式                     |
| `MONTH_REPLAY_TITLE_TEMPLATE`    | `str`              | `'Replay {year} M{month}'`   | 月度回忆标题模板                   |

## 选项

### `app`—标准运行

执行下方完整流程。

### `app -c`、`app --check`—检查匹配

执行流程 1 至流程 4。忽略时段和播放列表配置，对全时段播放记录项目进行 Jellyfin ID 匹配，将未匹配的项目以制表符分隔的 TSV 输出至工作目录 `unmatched_items.tsv`。保持当前排序（播放时长倒序）即可。

```tsv
PlayTime	PlayCount	ItemName
{total_durations[index]}	{total_counts[index]}	{items[index]}
```

### `app -e`、`app --config`—指定配置

指定配置文件。指定时，配置文件只读取或创建此文件。

### `app -n`、`app --dry-run`—演练运行

在不作任何更改的情况下进行试运行：

- 标准运行，不提交播放列表。
- 检查匹配，不保存项目至文件。

## 流程

### 1. 登录用户

API 密钥连接没有指定用户，无法更新 / 删除项目，故使用用户名和密码登录。

1. 使用 API，携带 `MediaBrowser Client="{MEDIA_BROWSER_CLIENT}", Device="{DEVICE}", DeviceId="{device_id}", Version="{VERSION}"` 鉴权请求头登录。
    - Curl 示例：
        ```bash
        curl -X 'POST' \
          '${JELLYFIN_URL}/Users/AuthenticateByName' \
          -H 'accept: application/json' \
          -H 'Content-Type: application/json' \
          -H 'Authorization: MediaBrowser Client="${MEDIA_BROWSER_CLIENT}", Device="${DEVICE}", DeviceId="${device_id}", Version="${VERSION}"' \
          -d '{
          "Username": "${JELLYFIN_USERNAME}",
          "Pw": "${JELLYFIN_PASSWORD}"
          }'
        ```
    - 响应示例： @samples/response_users_authenticatebyname.json 。
2. 从响应中获取：
    - `AccessToken`
    - 用户 `Id`，用于限定后续操作范围。

此后所有请求，需携带 `MediaBrowser Client="{MEDIA_BROWSER_CLIENT}", Device="{DEVICE}", DeviceId="{device_id}", Version="{VERSION}", Token="{access_token}"` (`snake` 写法的 `AccessToken`) 鉴权请求头。

### 2. 构建索引

预构建 Jellyfin 的项目 `Id` 和播放记录数据库 `ItemName` 之间的索引。

1. 使用 API 获取用户所有音乐。
    - Curl 示例：
        ```bash
        curl -X 'GET' \
          '${JELLYFIN_URL}/Items?userId=${user_id}&recursive=true&includeItemTypes=Audio' \
          -H 'accept: application/json' \
          -H 'Authorization: MediaBrowser Client="${MEDIA_BROWSER_CLIENT}", Device="${DEVICE}", DeviceId="${device_id}", Version="${VERSION}", Token="${access_token}"'
        ```
    - 响应示例： @samples/response_items_audio.json 。
2. `AlbumArtists`（**注意**！是专辑艺人列表）、`Name` 和 `Album` 组合成键，嵌套字典包含 `Id`、`IndexNumber`（曲目编号）和 `ParentIndexNumber`（光盘编号）。
    - 规则：
        - `ItemName`：结构为 `{AlbumArtists} - {Name} ({Album})`。
        - `AlbumArtists`：有多项时，用无空格英文逗号 `,` 依次连接。
        - 去重：当键重复时，`ParentIndexNumber`（光盘编号）小者优先；无法过滤，`IndexNumber`（曲目编号）小者优先。（重复只会发生在同专辑内。一般更前面的是主要曲目，后续的是从名称和专辑艺人上无法区分的合作 / 混音 / 不插电版。）
    - 示例：
        ```json
        [
            {
                "Name": "Burning Down",
                "Id": "3afa90ef44405f4b73f17c9c77e7181c",
                "IndexNumber": 1,
                "ParentIndexNumber": 1,
                "ArtistItems": [
                    {
                        "Name": "Alex Warren",
                        "Id": "f5432f63022825c9963ab070bcc51269"
                    },
                    {
                        "Name": "Joe Jonas",
                        "Id": "936ae6647a98aee7a360d21418b10739"
                    }
                ],
                "Album": "Burning Down",
            }
        ]
        ```
        ->
        ```json
        {
            "Alex Warren,Joe Jonas - Burning Down (Burning Down)": {
                "id": "3afa90ef44405f4b73f17c9c77e7181c",
                "index_number": 1,
                "parent_index_number": 1,
            }
        }
        ```

### 3. 统计数据

统计每首歌的各个周期内播放总时长（**注意**！不是次数），创建排名列表。全时段回忆把所有日期的记录合并成一个周期；其他周期按自然时间边界分组。

1. 从 `{PLAYBACK_REPORTING_DB}` (SQLite) 读取 `PlaybackActivity` 表。
    - 数据表结构示例： @samples/playback_reporting.PlaybackActivity.json 。
2. 筛选 `ItemType` 为 `Audio` 的项目。
3. 以 `ItemName`（**注意**！不是 `ItemId`）为单位，根据 `DateCreated`（播放记录创建日期）和 `PlayDuration`（单位：秒），按配置的启用周期和数量限制，分别统计各个周期内播放总时长排行前 `{LIMIT}` 名，降序排列。若 `{LIMIT}` 为 `0`，则不限制数量。
4. 每个周期的 `Period` 数据包含以下并行列表，列表项在相同下标处相互对应。
    - `items`：按播放总时长降序排列的 `ItemName` 列表。
    - `total_durations`：对应项目在该周期内的播放总时长（秒）。
    - `total_counts`：对应项目在该周期内的播放记录次数。

### 4. 匹配 ID

通过 `ItemName`，从流程 2 的索引，获取项目 `Id`。

1. 通过 `ItemName` 获取项目 `Id`。
    - 错误处理：记录没有找到的项目的周期排名下标，并控制台警告（同一 `ItemName` 只警告一次）。不补充项目，允许数量少于 `{LIMIT}`。
2. `resolve_periods()` 原地更新每个周期的 `Period` 数据：
    - `resolved_ids`：匹配成功的项目 `Id` 列表。
    - `unmatched_indices`：匹配失败项目在周期排名中的下标列表。

### 5. 提交列表

使用项目 `id`，逐周期构建请求体并更新至 Jellyfin。

1. 使用 API 获取用户所有播放列表。
    - Curl 示例：
        ```bash
        curl -X 'GET' \
          '${JELLYFIN_URL}/Items?userId=${user_id}&recursive=true&includeItemTypes=playlist' \
          -H 'accept: application/json' \
          -H 'Authorization: MediaBrowser Client="${MEDIA_BROWSER_CLIENT}", Device="${DEVICE}", DeviceId="${device_id}", Version="${VERSION}", Token="${access_token}"'
        ```
    - 响应示例： @samples/response_items_playlist.json 。
2. 处理每一个周期列表：
    1. 构建周期播放列表请求体。示例：
        ```json
        {
          "Name": "{name}",
          "Ids": [
            "{id_0}",
            "{id_1}"
          ],
          "UserId": "{user_id}",
          "MediaType": "Audio",
          "Users": [],
          "IsPublic": {IS_PUBLIC}
        }
        ```
    2. 通过用户播放列表 API 响应中的 `Name` 字段，查找待处理的播放列表名称是否存在。`--dry-run` 模式模拟提交，保留控制台输出，但注明 dry run。
        - 如果存在，带请求体更新播放列表。
            - Curl 示例：
                ```bash
                curl -X 'POST' \
                  '${JELLYFIN_URL}/Playlists/${playlist_id}' \
                  -H 'accept: */*' \
                  -H 'Authorization: MediaBrowser Client="${MEDIA_BROWSER_CLIENT}", Device="${DEVICE}", DeviceId="${device_id}", Version="${VERSION}", Token="${access_token}"' \
                  -H 'Content-Type: application/json' \
                  -d '${request_body}'
                ```
            - 响应：`204`。
        - 如果不存在，带请求体创建播放列表。
            - Curl 示例：
                ```bash
                curl -X 'POST' \
                  '${JELLYFIN_URL}/Playlists' \
                  -H 'accept: application/json' \
                  -H 'Authorization: MediaBrowser Client="${MEDIA_BROWSER_CLIENT}", Device="${DEVICE}", DeviceId="${device_id}", Version="${VERSION}", Token="${access_token}"' \
                  -H 'Content-Type: application/json' \
                  -d '${request_body}'
                ```
            - 响应示例：
                ```json
                {
                  "Id": "045758b38bb0e36065f66b8b017119ff"
                }
                ```

## 周期

可配置禁用对应生成。播放列表名称和格式由环境变量配置，包含占位符。

### 划分规则

- 年：自然年
- 半年：
  | 编号 (`{half}`) | 自然月 |
  | ---- | --------- |
  | `1` | 1 月 - 6 月 |
  | `2` | 7 月 - 12 月 |
- 季度：
  | 编号 (`{quarter}`) | 自然月 |
  | ---- | ---------- |
  | `1` | 1 月 - 3 月 |
  | `2` | 4 月 - 6 月 |
  | `3` | 7 月 - 9 月 |
  | `4` | 10 月 - 12 月 |
- 月：自然月（按年和月份区分）

### 占位符

| 占位符      | 类型  | 取值范围          | 示例                | 说明                                                                     |
| ----------- | ----- | ----------------- | ------------------- | ------------------------------------------------------------------------ |
| `{year}`    | `str` | `strftime` 格式化 | `%Y`、`%y` 等       | 由 `*_REPLAY_YEAR_FORMAT` 控制。各周期使用相同的年占位符，但格式独立配置 |
| `{half}`    | `int` | [1, 2]            |
| `{quarter}` | `int` | [1, 4]            |
| `{month}`   | `str` | `strftime` 格式化 | `%m`、`%b`、`%B` 等 | 由 `MONTH_REPLAY_MONTH_FORMAT` 控制                                      |

全时段标题模板没有占位符；年和月均使用独立配置的格式。

### 名称配置示例

区别于默认值，这里展示了一套名称配置搭配。示例中所有配置应能在同一组中出现。

- 历年：
    - `ALL_TIME_REPLAY_TITLE_TEMPLATE` = `'Replay All Time'`
    - 仅生成一张合并所有年份播放记录的榜单。
- 年度：
    - `YEAR_REPLAY_YEAR_FORMAT` = `'%Y'`
    - `YEAR_REPLAY_TITLE_TEMPLATE` = `'Replay {year}'`
    - 播放列表名称：
        ```text
        Replay 2024
        Replay 2025
        Replay 2026
        ```
- 半年：
    - `HALF_REPLAY_YEAR_FORMAT` = `'%y'`
    - `HALF_REPLAY_TITLE_TEMPLATE` = `'Replay {year}H{half}'`
    - 播放列表名称：
        ```text
        Replay 24H2
        Replay 25H1
        ```
- 季度：
    - `QUARTER_REPLAY_YEAR_FORMAT` = `'%Y'`
    - `QUARTER_REPLAY_TITLE_TEMPLATE` = `'Replay {year} Q{quarter}'`
    - 播放列表名称：
        ```text
        Replay Q3 2025
        Replay Q4 2025
        Replay Q1 2026
        ```
- 月度：
    - `MONTH_REPLAY_YEAR_FORMAT` = `'%Y'`
    - `MONTH_REPLAY_MONTH_FORMAT` = `'%m'`
    - `MONTH_REPLAY_TITLE_TEMPLATE` = `'Replay {year}-{month}'`
    - 播放列表名称：
        ```text
        Replay 2025-01
        Replay 2025-02
        Replay 2025-03
        ```
