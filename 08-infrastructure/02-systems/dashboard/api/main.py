#!/usr/bin/env python3
"""
Pre-Execution Dashboard API
根据 RFC-20260216-EXEC-DASHBOARD 实现

功能:
- 指标采集与存储
- 实时仪表盘数据
- 告警触发
- 趋势分析
"""

import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

from fastapi import FastAPI, Query
from pydantic import BaseModel

app = FastAPI(title="Pre-Execution Dashboard API")

# 数据库路径
DB_PATH = Path(__file__).parent / "data" / "metrics.db"
DB_PATH.parent.mkdir(exist_ok=True)


# 数据模型
class ExecutionRecord(BaseModel):
    """执行记录"""

    timestamp: str
    operation: str
    worker: str
    check_completed: bool
    check_passed: bool
    duration: float
    violation: bool = False
    violation_reason: str | None = None


class DashboardMetrics(BaseModel):
    """仪表盘指标"""

    execution_rate: float
    pass_rate: float
    violation_rate: float
    avg_duration: float
    total_operations: int
    total_workers: int


class WorkerStats(BaseModel):
    """Worker统计"""

    worker: str
    execution_rate: float
    violations: int
    rank_change: int


# 数据库初始化
def init_db():
    """初始化数据库"""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()

    # 执行记录表
    c.execute("""
        CREATE TABLE IF NOT EXISTS execution_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            operation TEXT NOT NULL,
            worker TEXT NOT NULL,
            check_completed INTEGER NOT NULL,
            check_passed INTEGER NOT NULL,
            duration REAL NOT NULL,
            violation INTEGER DEFAULT 0,
            violation_reason TEXT
        )
    """)

    # 索引
    c.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON execution_records(timestamp)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_worker ON execution_records(worker)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_operation ON execution_records(operation)")

    conn.commit()
    conn.close()


# API端点
@app.post("/record")
async def record_execution(record: ExecutionRecord):
    """记录执行"""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()

    c.execute(
        """
        INSERT INTO execution_records
        (timestamp, operation, worker, check_completed, check_passed, duration, violation, violation_reason)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """,
        (
            record.timestamp,
            record.operation,
            record.worker,
            int(record.check_completed),
            int(record.check_passed),
            record.duration,
            int(record.violation),
            record.violation_reason,
        ),
    )

    conn.commit()
    conn.close()

    # 检查告警
    await check_alerts(record)

    return {"status": "recorded", "timestamp": record.timestamp}


@app.get("/metrics", response_model=DashboardMetrics)
async def get_metrics():
    """获取仪表盘指标"""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()

    # 最近7天数据
    since = (datetime.now() - timedelta(days=7)).isoformat()

    c.execute(
        """
        SELECT
            COUNT(*) as total,
            SUM(CASE WHEN check_completed THEN 1 ELSE 0 END) as completed,
            SUM(CASE WHEN check_passed THEN 1 ELSE 0 END) as passed,
            SUM(CASE WHEN violation THEN 1 ELSE 0 END) as violations,
            AVG(duration) as avg_duration
        FROM execution_records
        WHERE timestamp >= ?
    """,
        (since,),
    )

    row = c.fetchone()
    conn.close()

    total = row[0] or 0
    completed = row[1] or 0
    passed = row[2] or 0
    violations = row[3] or 0
    avg_duration = row[4] or 0

    execution_rate = (completed / total * 100) if total > 0 else 0
    pass_rate = (passed / completed * 100) if completed > 0 else 0
    violation_rate = (violations / total * 100) if total > 0 else 0

    return DashboardMetrics(
        execution_rate=round(execution_rate, 1),
        pass_rate=round(pass_rate, 1),
        violation_rate=round(violation_rate, 1),
        avg_duration=round(avg_duration, 1),
        total_operations=total,
        total_workers=0,
    )


@app.get("/workers", response_model=list[WorkerStats])
async def get_worker_stats():
    """获取Worker统计"""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()

    since = (datetime.now() - timedelta(days=7)).isoformat()

    c.execute(
        """
        SELECT
            worker,
            COUNT(*) as total,
            SUM(CASE WHEN check_completed THEN 1 ELSE 0 END) as completed,
            SUM(CASE WHEN violation THEN 1 ELSE 0 END) as violations
        FROM execution_records
        WHERE timestamp >= ?
        GROUP BY worker
        ORDER BY completed DESC
    """,
        (since,),
    )

    rows = c.fetchall()
    conn.close()

    stats = []
    for _i, row in enumerate(rows):
        worker = row[0]
        total = row[1]
        completed = row[2]
        violations = row[3]

        exec_rate = (completed / total * 100) if total > 0 else 0

        stats.append(
            WorkerStats(
                worker=worker,
                execution_rate=round(exec_rate, 1),
                violations=violations,
                rank_change=0,  # 简化版
            )
        )

    return stats


@app.get("/trends")
async def get_trends(days: int = Query(7, ge=1, le=30)):
    """获取趋势数据"""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()

    since = (datetime.now() - timedelta(days=days)).isoformat()

    c.execute(
        """
        SELECT
            DATE(timestamp) as date,
            COUNT(*) as total,
            SUM(CASE WHEN check_completed THEN 1 ELSE 0 END) as completed,
            SUM(CASE WHEN violation THEN 1 ELSE 0 END) as violations
        FROM execution_records
        WHERE timestamp >= ?
        GROUP BY DATE(timestamp)
        ORDER BY date
    """,
        (since,),
    )

    rows = c.fetchall()
    conn.close()

    trends = []
    for row in rows:
        date = row[0]
        total = row[1]
        completed = row[2]
        violations = row[3]

        exec_rate = (completed / total * 100) if total > 0 else 0

        trends.append(
            {
                "date": date,
                "execution_rate": round(exec_rate, 1),
                "total": total,
                "violations": violations,
            }
        )

    return trends


@app.get("/operations")
async def get_operation_stats():
    """获取操作类型分布"""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()

    since = (datetime.now() - timedelta(days=7)).isoformat()

    c.execute(
        """
        SELECT
            operation,
            COUNT(*) as count
        FROM execution_records
        WHERE timestamp >= ?
        GROUP BY operation
        ORDER BY count DESC
    """,
        (since,),
    )

    rows = c.fetchall()
    conn.close()

    operations = [{"type": row[0], "count": row[1]} for row in rows]

    return operations


# 告警检查
async def check_alerts(record: ExecutionRecord):
    """检查是否触发告警"""
    alerts = []

    # 检查违规
    if record.violation:
        alerts.append(
            {"type": "violation", "worker": record.worker, "reason": record.violation_reason}
        )

    # 检查超时
    if record.duration > 120:
        alerts.append({"type": "timeout", "worker": record.worker, "duration": record.duration})

    def send_alert(self, message: str, severity: str = "medium"):
        """Sends real-time alerts via WebSocket and 3PC Event Log."""
        print(f"🚨 [Alert] {severity.upper()}: {message}")
        try:
            # Integrate with ILS for security alerts
            from governance.standards.ils_core import ils

            ils.log_event("SYSTEM_ALERT", {"message": message, "severity": severity})
        except ImportError:
            pass

    return alerts


# 初始化
init_db()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
