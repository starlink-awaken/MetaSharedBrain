'use client';

import { useEffect, useState, useCallback } from 'react';
import { cn } from '@/lib/utils';

interface AuditLogEntry {
  id: string;
  timestamp: string;
  type: string;
  actor: string;
  path: string;
  mode: string;
  permitted: string;
  layer: number;
  result: 'success' | 'failed' | 'warning';
}

interface AuditLogProps {
  className?: string;
}

const TYPE_OPTIONS = [
  { value: 'all', label: '全部' },
  { value: 'access', label: '访问' },
  { value: 'evolution', label: '演进' },
  { value: 'system', label: '系统' },
  { value: 'security', label: '安全' },
];

const RESULT_OPTIONS = [
  { value: 'all', label: '全部' },
  { value: 'success', label: '成功' },
  { value: 'failed', label: '失败' },
  { value: 'warning', label: '警告' },
];

const TYPE_COLORS: Record<string, string> = {
  access: '#00f5d4',
  evolution: '#a78bfa',
  system: '#fbbf24',
  security: '#f43f5e',
};

const TYPE_LABELS: Record<string, string> = {
  access: '访问控制',
  evolution: '系统演进',
  system: '系统感知',
  security: '安全审计',
};

export function AuditLog({ className }: AuditLogProps) {
  const [logs, setLogs] = useState<AuditLogEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [typeFilter, setTypeFilter] = useState('all');
  const [resultFilter, setResultFilter] = useState('all');

  const fetchLogs = useCallback(async () => {
    try {
      const params = new URLSearchParams();
      if (typeFilter !== 'all') params.set('type', typeFilter);
      if (resultFilter !== 'all') params.set('result', resultFilter);
      params.set('limit', '50');

      const response = await fetch(`/api/audit?${params.toString()}`);
      if (!response.ok) {
        throw new Error('Failed to fetch audit logs');
      }

      const data = await response.json();
      setLogs(data.logs || []);
      setError(null);
    } catch (err) {
      console.error('Error fetching audit logs:', err);
      setError(err instanceof Error ? err.message : '加载失败');
    } finally {
      setLoading(false);
    }
  }, [typeFilter, resultFilter]);

  // Initial load and auto-refresh every 10 seconds
  useEffect(() => {
    fetchLogs();

    const interval = setInterval(() => {
      fetchLogs();
    }, 10000);

    return () => clearInterval(interval);
  }, [fetchLogs]);

  const getResultIcon = (result: string) => {
    switch (result) {
      case 'success':
        return <span className="text-[#00f5d4]">✓</span>;
      case 'failed':
        return <span className="text-[#f43f5e]">✕</span>;
      case 'warning':
        return <span className="text-[#fbbf24]">⚠</span>;
      default:
        return <span className="text-gray-400">-</span>;
    }
  };

  const getTypeColor = (type: string) => {
    return TYPE_COLORS[type] || '#a0a0a0';
  };

  const getTypeLabel = (type: string) => {
    return TYPE_LABELS[type] || type;
  };

  return (
    <div className={cn('rounded-2xl overflow-hidden', className)}>
      {/* Header */}
      <div
        className="p-4 border-b"
        style={{
          background: 'rgba(255, 255, 255, 0.03)',
          borderColor: 'rgba(0, 245, 212, 0.1)',
        }}
      >
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <span
              className="h-6 rounded-full"
              style={{
                width: '4px',
                background: 'linear-gradient(180deg, #00f5d4 0%, #00b8a9 100%)',
              }}
            ></span>
            <h3 className="text-lg font-bold text-white">审计日志</h3>
            <span className="text-xs text-gray-500 ml-2">
              ({logs.length} 条记录)
            </span>
          </div>
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-[#00f5d4] animate-pulse"></span>
            <span className="text-xs text-gray-500">实时</span>
          </div>
        </div>

        {/* Filters */}
        <div className="flex flex-wrap gap-4">
          {/* Type Filter */}
          <div className="flex items-center gap-2">
            <span className="text-xs text-gray-400">类型:</span>
            <div className="flex gap-1">
              {TYPE_OPTIONS.map((option) => (
                <button
                  key={option.value}
                  onClick={() => setTypeFilter(option.value)}
                  className={cn(
                    'px-3 py-1 text-xs rounded-md transition-all duration-200',
                    typeFilter === option.value
                      ? 'text-white'
                      : 'text-gray-400 hover:text-white'
                  )}
                  style={{
                    background:
                      typeFilter === option.value
                        ? 'rgba(0, 245, 212, 0.2)'
                        : 'rgba(255, 255, 255, 0.05)',
                    border:
                      typeFilter === option.value
                        ? '1px solid rgba(0, 245, 212, 0.5)'
                        : '1px solid rgba(255, 255, 255, 0.1)',
                  }}
                >
                  {option.label}
                </button>
              ))}
            </div>
          </div>

          {/* Result Filter */}
          <div className="flex items-center gap-2">
            <span className="text-xs text-gray-400">结果:</span>
            <div className="flex gap-1">
              {RESULT_OPTIONS.map((option) => (
                <button
                  key={option.value}
                  onClick={() => setResultFilter(option.value)}
                  className={cn(
                    'px-3 py-1 text-xs rounded-md transition-all duration-200',
                    resultFilter === option.value
                      ? 'text-white'
                      : 'text-gray-400 hover:text-white'
                  )}
                  style={{
                    background:
                      resultFilter === option.value
                        ? 'rgba(0, 245, 212, 0.2)'
                        : 'rgba(255, 255, 255, 0.05)',
                    border:
                      resultFilter === option.value
                        ? '1px solid rgba(0, 245, 212, 0.5)'
                        : '1px solid rgba(255, 255, 255, 0.1)',
                  }}
                >
                  {option.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Log List */}
      <div
        className="max-h-96 overflow-y-auto"
        style={{
          background: 'rgba(0, 0, 0, 0.2)',
        }}
      >
        {loading && logs.length === 0 ? (
          <div className="flex items-center justify-center py-12">
            <div
              className="w-8 h-8 rounded-full animate-spin"
              style={{
                border: '3px solid rgba(0, 245, 212, 0.2)',
                borderTopColor: '#00f5d4',
              }}
            ></div>
          </div>
        ) : error && logs.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-12 text-center">
            <span className="text-[#f43f5e] text-lg mb-2">加载失败</span>
            <span className="text-gray-500 text-sm">{error}</span>
          </div>
        ) : logs.length === 0 ? (
          <div className="flex items-center justify-center py-12 text-gray-500 text-sm">
            暂无审计日志
          </div>
        ) : (
          <div className="divide-y" style={{ borderColor: 'rgba(255, 255, 255, 0.05)' }}>
            {logs.map((log) => (
              <div
                key={log.id}
                className="border-l-2 px-4 py-3 hover:bg-[rgba(0,245,212,0.05)] transition-colors duration-200 cursor-pointer"
                style={{ borderLeftColor: getTypeColor(log.type) }}
              >
                <div className="flex items-center gap-3">
                  {/* Timestamp */}
                  <span className="text-xs text-[#a0a0a0] whitespace-nowrap">
                    {log.timestamp}
                  </span>

                  {/* Type */}
                  <span
                    className="text-xs px-2 py-0.5 rounded"
                    style={{
                      color: getTypeColor(log.type),
                      background: `${getTypeColor(log.type)}20`,
                    }}
                  >
                    {getTypeLabel(log.type)}
                  </span>

                  {/* Actor */}
                  <span className="text-[#e8e8e8] text-sm">
                    {log.actor}
                  </span>

                  {/* Path */}
                  <span className="text-gray-500 text-xs truncate max-w-xs" title={log.path}>
                    {log.path}
                  </span>

                  {/* Result */}
                  <span className="ml-auto">
                    {getResultIcon(log.result)}
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default AuditLog;
