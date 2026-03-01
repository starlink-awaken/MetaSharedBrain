'use client';

import { useEffect, useState } from 'react';
import { fetchMemorySync, MemorySyncData } from '@/lib/api';

interface MemorySyncCardProps {
  name: string;
  status: 'synced' | 'syncing' | 'failed';
  lastSyncTime: string;
  syncDelay?: number;
}

function MemorySyncCard({ name, status, lastSyncTime, syncDelay }: MemorySyncCardProps) {
  const getStatusIcon = () => {
    switch (status) {
      case 'synced':
        return (
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
          </svg>
        );
      case 'syncing':
        return (
          <svg className="w-5 h-5 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
          </svg>
        );
      case 'failed':
        return (
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        );
    }
  };

  const getStatusColor = () => {
    switch (status) {
      case 'synced':
        return 'text-[#00f5d4]';
      case 'syncing':
        return 'text-[#f59e0b]';
      case 'failed':
        return 'text-[#ff006e]';
    }
  };

  const getDotColor = () => {
    switch (status) {
      case 'synced':
        return 'bg-[#00f5d4]';
      case 'syncing':
        return 'bg-[#f59e0b]';
      case 'failed':
        return 'bg-[#ff006e]';
    }
  };

  const getStatusText = () => {
    switch (status) {
      case 'synced':
        return '已同步';
      case 'syncing':
        return '同步中';
      case 'failed':
        return '失败';
    }
  };

  return (
    <div className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-6">
      {/* 状态指示器 */}
      <div className="flex items-center gap-3 mb-4">
        <div className={`w-3 h-3 rounded-full ${getDotColor()}`}></div>
        <span className="text-[#e8e8e8] font-medium">{name}</span>
        <span className={`ml-auto ${getStatusColor()}`}>
          {getStatusIcon()}
        </span>
      </div>

      {/* 状态文字 */}
      <div className="mb-3">
        <span className={`text-sm font-medium ${getStatusColor()}`}>
          {getStatusText()}
        </span>
      </div>

      {/* 最后同步时间 */}
      <div className="text-sm text-[#8b8b9a] mb-1">
        最后同步: {lastSyncTime || '无记录'}
      </div>

      {/* 同步延迟 */}
      {syncDelay !== undefined && (
        <div className="text-sm text-[#8b8b9a]">
          延迟: {syncDelay < 1000 ? `${syncDelay}ms` : `${(syncDelay / 1000).toFixed(2)}s`}
        </div>
      )}
    </div>
  );
}

interface ProgressRingProps {
  percent: number;
  status: 'synced' | 'syncing' | 'failed';
}

function ProgressRing({ percent, status }: ProgressRingProps) {
  const radius = 36;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (circumference * percent / 100);

  const getColor = () => {
    switch (status) {
      case 'synced':
        return 'text-[#00f5d4]';
      case 'syncing':
        return 'text-[#f59e0b]';
      case 'failed':
        return 'text-[#ff006e]';
    }
  };

  return (
    <svg className="w-20 h-20 -rotate-90">
      <circle
        className="text-[#0a0a0f]"
        strokeWidth="4"
        stroke="currentColor"
        fill="transparent"
        r={radius}
        cx="40"
        cy="40"
      />
      <circle
        className={`${getColor()} transition-all duration-500`}
        strokeWidth="4"
        strokeDasharray={circumference}
        strokeDashoffset={strokeDashoffset}
        strokeLinecap="round"
        fill="transparent"
        r={radius}
        cx="40"
        cy="40"
      />
    </svg>
  );
}

interface MemorySyncProps {
  data?: MemorySyncData;
}

export function MemorySync({ data }: MemorySyncProps) {
  const [syncData, setSyncData] = useState<MemorySyncData | null>(data || null);
  const [loading, setLoading] = useState(!data);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (data) {
      setSyncData(data);
      return;
    }

    async function loadData() {
      try {
        const result = await fetchMemorySync();
        setSyncData(result);
      } catch (err) {
        console.error('[MemorySync] Error loading sync data:', err);
        setError(err instanceof Error ? err.message : '加载失败');
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, [data]);

  if (loading) {
    return (
      <div className="flex items-center justify-center p-8">
        <div className="w-8 h-8 border-2 border-[rgba(0,245,212,0.3)] border-t-[#00f5d4] rounded-full animate-spin"></div>
        <span className="ml-3 text-[#8b8b9a]">加载中...</span>
      </div>
    );
  }

  if (error || !syncData) {
    return (
      <div className="text-center p-8">
        <div className="text-[#ff006e] mb-2">加载失败</div>
        <div className="text-sm text-[#8b8b9a]">{error || '暂无数据'}</div>
      </div>
    );
  }

  const { sqlite, git, vector, overall_status } = syncData;

  // 计算总体进度
  const getProgressPercent = () => {
    const statusValues = {
      synced: 100,
      syncing: 50,
      failed: 0,
    };
    const total = statusValues[sqlite.status] + statusValues[git.status] + statusValues[vector.status];
    return Math.round(total / 3);
  };

  const formatTime = (timeStr: string) => {
    if (!timeStr) return '无记录';
    try {
      const date = new Date(timeStr);
      return date.toLocaleString('zh-CN', {
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit',
      });
    } catch {
      return timeStr;
    }
  };

  return (
    <div className="space-y-6">
      {/* 头部：总体状态和进度环 */}
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-lg font-bold text-white mb-1">记忆同步状态</h3>
          <p className="text-sm text-[#8b8b9a]">
            {overall_status === 'synced' && '所有存储已同步'}
            {overall_status === 'syncing' && '正在同步中'}
            {overall_status === 'partial' && '部分存储同步'}
            {overall_status === 'failed' && '同步失败'}
          </p>
        </div>
        <ProgressRing
          percent={getProgressPercent()}
          status={overall_status === 'partial' ? 'syncing' : overall_status}
        />
      </div>

      {/* 三个存储卡片 */}
      <div className="grid gap-4 md:grid-cols-3">
        <MemorySyncCard
          name="SQLite"
          status={sqlite.status}
          lastSyncTime={formatTime(sqlite.last_sync_time)}
          syncDelay={sqlite.sync_delay_ms}
        />
        <MemorySyncCard
          name="Git"
          status={git.status}
          lastSyncTime={formatTime(git.last_sync_time)}
          syncDelay={git.sync_delay_ms}
        />
        <MemorySyncCard
          name="Vector"
          status={vector.status}
          lastSyncTime={formatTime(vector.last_sync_time)}
          syncDelay={vector.sync_delay_ms}
        />
      </div>
    </div>
  );
}

export type { MemorySyncData };
