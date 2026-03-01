---
Type: Documentation
Status: DRAFT
Version: 1.0
Created: 2026-02-20
Layer: L3
Owner: TBD
Authority: 06-context/INDEX.md
---


# P0-2: Neural Pulsar 自主心跳系统修复计划

## 问题分析

**当前状态**:
- PID 文件存在 (18697)，但进程已停止运行
- 日志显示脉冲曾正常工作 (从 06:54 到 14:11，共运行约 7+ 小时)
- 最后一次 Pulse: #27 at 14:11:26

**根本原因**:
- Neural Pulsar 进程意外终止 (可能是系统重启或其他原因)
- PID 文件未清理
- 需要重新激活

## 修复方案

### 1. 清理过时 PID 文件
```bash
rm -f /Volumes/Model/Workspace/SharedBrain/.brain/neural-pulsar.pid
```

### 2. 修复启动脚本 - 使用完整版 daemon
当前 `activate-neural-pulsar.sh` 启动的是 wrapper (轻量心跳)，但应该使用完整的 `neural-pulsar-daemon.py` 以获得全部功能：
- 环境感知
- 意图预测
- 内存同步
- 系统进化

### 3. 与 Cortex 集成
在 cortex.py 中添加 Neural Pulsar 调用，确保两个系统协调工作。

### 4. 验证启动
- 启动 daemon
- 验证 5 分钟间隔心跳
- 验证与 cortex 的通信

## 实施步骤

1. **清理 PID 文件** - 删除过时的 PID 文件
2. **修改启动脚本** - 确保使用完整版 daemon (interval=300)
3. **Cortex 集成** - 在 cortex.py 中添加 neural-pulsar 集成代码
4. **启动验证** - 运行单次 pulse 测试
5. **后台启动** - 使用 activate-neural-pulsar.sh 启动守护进程

## 验收标准

- [ ] neural-pulsar-daemon.py 能正常启动
- [ ] 5-min (300秒) 自主心跳正常工作
- [ ] 与 cortex 正确集成
- [ ] 日志正确记录脉冲
