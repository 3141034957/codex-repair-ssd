# Codex TRACE 日志控制工具

用于检查和控制 Codex 写入 `logs_2.sqlite` 的 TRACE 日志，减少 SQLite/WAL 高频 TRACE 写入带来的磁盘写放大。

本项目提供三个独立的 Codex Skill：

| Skill | 功能 |
| --- | --- |
| `codex-trace-log-control-check` | 检查近期日志级别、TRACE 数量及拦截器状态 |
| `codex-trace-log-control-start` | 启用 SQLite Trigger，仅阻止新增 TRACE 日志 |
| `codex-trace-log-control-end` | 移除 Trigger，恢复 TRACE 日志写入 |

## 工作原理

启用控制后，工具会在 Codex 日志数据库的 `logs` 表上创建一个 SQLite Trigger：

```sql
CREATE TRIGGER codex_block_trace_logs
BEFORE INSERT ON logs
WHEN upper(NEW.level) = 'TRACE'
BEGIN
    SELECT RAISE(IGNORE);
END;
```

该 Trigger 只拦截大小写不敏感的 `TRACE` 记录，不影响 DEBUG、INFO、WARN 和 ERROR。工具不会删除已有日志。

默认数据库位置为：

```text
$CODEX_HOME/logs_2.sqlite
```

未设置 `CODEX_HOME` 时使用：

```text
~/.codex/logs_2.sqlite
```

## 环境要求

- Python 3.10 或更高版本
- Codex 已运行并创建 `logs_2.sqlite`
- 当前用户对日志数据库具有读写权限

项目只使用 Python 标准库，无需安装第三方依赖。

## 直接使用

### 检查 TRACE 日志状态

```bash
python3 codex-trace-log-control-check/scripts/check.py
```

默认统计最近 10 分钟。指定统计窗口：

```bash
python3 codex-trace-log-control-check/scripts/check.py --minutes 30
```

常见 `verdict`：

| 值 | 含义 |
| --- | --- |
| `still-writing-trace` | 最近仍有 TRACE 日志写入 |
| `no-recent-trace` | 有其他日志活动，但未发现 TRACE，且未启用拦截器 |
| `protected-unverifiable` | 拦截器已启用，无法据此判断 Codex 上游是否已经修复 |
| `no-recent-activity` | 统计窗口内没有日志活动 |

### 启用 TRACE 拦截

```bash
python3 codex-trace-log-control-start/scripts/start.py
```

启用后可再次执行检查命令确认 `codex_block_trace_logs` 是否存在。

### 恢复 TRACE 写入

```bash
python3 codex-trace-log-control-end/scripts/end.py
```

该命令只移除本项目使用的 `codex_block_trace_logs` 和兼容的旧 Trigger `block_log_inserts`，不会删除数据库中的日志。

### 使用其他数据库

三个脚本均支持 `--db PATH`：

```bash
python3 codex-trace-log-control-check/scripts/check.py --db /path/to/logs_2.sqlite
python3 codex-trace-log-control-start/scripts/start.py --db /path/to/logs_2.sqlite
python3 codex-trace-log-control-end/scripts/end.py --db /path/to/logs_2.sqlite
```

## 安装为 Codex Skills

将三个 Skill 目录复制到个人 Codex Skills 目录：

```bash
cp -R codex-trace-log-control-check ~/.codex/skills/
cp -R codex-trace-log-control-start ~/.codex/skills/
cp -R codex-trace-log-control-end ~/.codex/skills/
```

安装后可在 Codex 中分别调用：

```text
$codex-trace-log-control-check
$codex-trace-log-control-start
$codex-trace-log-control-end
```

## 注意事项

- 这是针对 TRACE 写入放大的临时控制方案，不代表 Codex 上游问题已经修复。
- 启用拦截器后，检测不到 TRACE 属于预期行为，不能据此判断上游修复状态。
- 判断上游是否修复前，应先恢复 TRACE 写入，正常使用一次 Codex，再检查近期日志。
- 请勿将本地的 `logs_2.sqlite`、WAL 文件或日志内容提交到 Git。
- SQLite checkpoint 返回 `busy` 不表示 Trigger 创建或移除失败。

## 项目结构

```text
.
├── codex-trace-log-control-check/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   └── scripts/check.py
├── codex-trace-log-control-start/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   └── scripts/start.py
└── codex-trace-log-control-end/
    ├── SKILL.md
    ├── agents/openai.yaml
    └── scripts/end.py
```
