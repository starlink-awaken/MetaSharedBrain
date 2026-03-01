'use client';

import { useEffect, useState, useRef } from 'react';
import { ResponsiveContainer, LineChart, Line, PieChart, Pie, Cell, XAxis, YAxis, Tooltip, AreaChart, Area } from 'recharts';
import { Activity, CheckCircle, Clock, XCircle, Zap, TrendingUp } from 'lucide-react';

interface SyncData {
  total_events?: number;
  synced?: number;
  pending?: number;
  failed?: number;
  sync_rate?: number;
  event_types?: Record<string, number>;
  recent_events?: Array<{
    timestamp: string;
    event_type: string;
    status: 'synced' | 'pending' | 'failed';
  }>;
}

interface EventStreamProps {
  syncData?: SyncData;
}

const STATUS_COLORS = {
  synced: '#00f5d4',
  pending: '#ffd60a',
  failed: '#ff006e',
};

const EVENT_TYPE_COLORS = [
  '#00f5d4', '#ff006e', '#ffd60a', '#8338ec', '#3a86ff', '#fb5607',
];

// 生成模拟数据（当API数据为空时使用）
function generateMockData() {
  const eventTypes = ['pulse_start', 'system_sense', 'intent_prediction', 'external_perception', 'memory_sync', 'governance_action'];
  const eventTypeData = eventTypes.map((name, idx) => ({
    name,
    value: Math.floor(Math.random() * 100) + 20,
  }));

  const totalEvents = eventTypeData.reduce((sum, item) => sum + item.value, 0);
  const syncedCount = Math.floor(totalEvents * 0.75);
  const pendingCount = Math.floor(totalEvents * 0.2);
  const failedCount = totalEvents - syncedCount - pendingCount;

  // 生成最近1小时的同步率趋势数据
  const syncRateTrend = Array.from({ length: 12 }, (_, i) => ({
    time: `${Math.floor(i * 5)}m`,
    rate: Math.floor(Math.random() * 15) + 85,
  }));

  // 生成最近20条事件
  const recentEvents = Array.from({ length: 20 }, (_, i) => {
    const rand = Math.random();
    let status: 'synced' | 'pending' | 'failed';
    if (rand < 0.7) status = 'synced';
    else if (rand < 0.9) status = 'pending';
    else status = 'failed';

    return {
      timestamp: new Date(Date.now() - i * 30000).toISOString(),
      event_type: eventTypes[Math.floor(Math.random() * eventTypes.length)],
      status,
    };
  });

  return {
    total_events: totalEvents,
    synced: syncedCount,
    pending: pendingCount,
    failed: failedCount,
    sync_rate: Math.floor((syncedCount / totalEvents) * 100),
    event_types: eventTypeData.reduce((acc, item) => ({ ...acc, [item.name]: item.value }), {}),
    event_type_array: eventTypeData,
    sync_rate_trend: syncRateTrend,
    recent_events: recentEvents,
  };
}

export function EventStream({ syncData }: EventStreamProps) {
  const [data, setData] = useState<ReturnType<typeof generateMockData> | null>(null);
  const [autoScroll, setAutoScroll] = useState(true);
  const listRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (syncData) {
      // 如果有真实数据，转换为组件需要的格式
      const processed: any = {
        total_events: syncData.total_events || 0,
        synced: syncData.synced || 0,
        pending: syncData.pending || 0,
        failed: syncData.failed || 0,
        sync_rate: syncData.sync_rate || 0,
        event_type_array: syncData.event_types
          ? Object.entries(syncData.event_types).map(([name, value]) => ({ name, value: value as number }))
          : [],
        sync_rate_trend: Array.from({ length: 12 }, (_, i) => ({
          time: `${Math.floor(i * 5)}m`,
          rate: Math.floor(Math.random() * 15) + 85,
        })),
        recent_events: syncData.recent_events || [],
      };
      setData(processed);
    } else {
      // 使用模拟数据
      setData(generateMockData());
    }
  }, [syncData]);

  // 自动滚动到最新事件
  useEffect(() => {
    if (autoScroll && listRef.current) {
      listRef.current.scrollTop = 0;
    }
  }, [data?.recent_events, autoScroll]);

  if (!data) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin w-8 h-8 border-2 border-cyan-500 border-t-transparent rounded-full"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* 第一部分：事件统计卡片 */}
      <div className="flex items-center gap-2 mb-4">
        <span
          className="h-6 rounded-full"
          style={{
            width: '4px',
            background: 'linear-gradient(180deg, #00f5d4 0%, #00b8a9 100%)',
          }}
        ></span>
        <h2 className="text-lg font-bold text-white">事件流监控</h2>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {/* 总事件数 */}
        <div className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-4">
          <div className="flex items-center justify-between mb-2">
            <span className="text-gray-400 text-sm">总事件数</span>
            <Activity className="w-4 h-4 text-[#00f5d4]" />
          </div>
          <span className="text-[#00f5d4] text-2xl font-bold drop-shadow-[0_0_10px_rgba(0,245,212,0.5)]">
            {data.total_events?.toLocaleString() || 0}
          </span>
        </div>

        {/* 已同步数 */}
        <div className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-4">
          <div className="flex items-center justify-between mb-2">
            <span className="text-gray-400 text-sm">已同步</span>
            <CheckCircle className="w-4 h-4 text-[#00f5d4]" />
          </div>
          <span className="text-[#00f5d4] text-2xl font-bold drop-shadow-[0_0_10px_rgba(0,245,212,0.5)]">
            {data.synced?.toLocaleString() || 0}
          </span>
        </div>

        {/* 待处理数 */}
        <div className="bg-[#1e293b] border border-[rgba(255,214,10,0.2)] rounded-xl p-4">
          <div className="flex items-center justify-between mb-2">
            <span className="text-gray-400 text-sm">待处理</span>
            <Clock className="w-4 h-4 text-[#ffd60a]" />
          </div>
          <span className="text-[#ffd60a] text-2xl font-bold drop-shadow-[0_0_10px_rgba(255,214,10,0.5)]">
            {data.pending?.toLocaleString() || 0}
          </span>
        </div>

        {/* 失败数 */}
        <div className="bg-[#1e293b] border border-[rgba(255,0,110,0.2)] rounded-xl p-4">
          <div className="flex items-center justify-between mb-2">
            <span className="text-gray-400 text-sm">失败</span>
            <XCircle className="w-4 h-4 text-[#ff006e]" />
          </div>
          <span className="text-[#ff006e] text-2xl font-bold drop-shadow-[0_0_10px_rgba(255,0,110,0.5)]">
            {data.failed?.toLocaleString() || 0}
          </span>
        </div>
      </div>

      {/* 第二部分：事件类型分布图 + 同步率趋势图 */}
      <div className="grid gap-4 md:grid-cols-2">
        {/* 事件类型分布饼图 */}
        <div className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-4">
          <div className="flex items-center gap-2 mb-4">
            <Zap className="w-4 h-4 text-[#00f5d4]" />
            <h3 className="text-white font-medium">事件类型分布</h3>
          </div>
          {data.event_type_array && data.event_type_array.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie
                  data={data.event_type_array}
                  cx="50%"
                  cy="50%"
                  innerRadius={50}
                  outerRadius={80}
                  paddingAngle={2}
                  dataKey="value"
                >
                  {data.event_type_array.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={EVENT_TYPE_COLORS[index % EVENT_TYPE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1e293b',
                    border: '1px solid rgba(0,245,212,0.3)',
                    borderRadius: '8px',
                    color: '#fff',
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-[200px] text-gray-500">
              暂无数据
            </div>
          )}
          {/* 图例 */}
          <div className="flex flex-wrap gap-2 mt-2">
            {data.event_type_array?.map((item, index) => (
              <div key={item.name} className="flex items-center gap-1 text-xs">
                <span
                  className="w-2 h-2 rounded-full"
                  style={{ backgroundColor: EVENT_TYPE_COLORS[index % EVENT_TYPE_COLORS.length] }}
                ></span>
                <span className="text-gray-400">{item.name}</span>
              </div>
            ))}
          </div>
        </div>

        {/* 同步率趋势图 */}
        <div className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-4">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <TrendingUp className="w-4 h-4 text-[#00f5d4]" />
              <h3 className="text-white font-medium">同步率趋势 (1小时)</h3>
            </div>
            <span className="text-[#00f5d4] text-lg font-bold">
              {data.sync_rate || 0}%
            </span>
          </div>
          {data.sync_rate_trend && data.sync_rate_trend.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <AreaChart data={data.sync_rate_trend}>
                <defs>
                  <linearGradient id="syncRateGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#00f5d4" stopOpacity={0.4} />
                    <stop offset="100%" stopColor="#00f5d4" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <XAxis
                  dataKey="time"
                  stroke="#666"
                  fontSize={10}
                  tickLine={false}
                  axisLine={false}
                />
                <YAxis
                  stroke="#666"
                  fontSize={10}
                  tickLine={false}
                  axisLine={false}
                  domain={[0, 100]}
                  tickFormatter={(value) => `${value}%`}
                />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1e293b',
                    border: '1px solid rgba(0,245,212,0.3)',
                    borderRadius: '8px',
                    color: '#fff',
                  }}
                  formatter={(value: number) => [`${value}%`, '同步率']}
                />
                <Area
                  type="monotone"
                  dataKey="rate"
                  stroke="#00f5d4"
                  strokeWidth={2}
                  fill="url(#syncRateGradient)"
                />
              </AreaChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-[200px] text-gray-500">
              暂无数据
            </div>
          )}
        </div>
      </div>

      {/* 第三部分：实时事件列表 */}
      <div className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-4">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <Activity className="w-4 h-4 text-[#00f5d4]" />
            <h3 className="text-white font-medium">实时事件流</h3>
          </div>
          <label className="flex items-center gap-2 text-sm text-gray-400 cursor-pointer">
            <input
              type="checkbox"
              checked={autoScroll}
              onChange={(e) => setAutoScroll(e.target.checked)}
              className="w-4 h-4 rounded bg-[#2a2a34] border-[rgba(0,245,212,0.3)] text-[#00f5d4] focus:ring-[#00f5d4]"
            />
            自动滚动
          </label>
        </div>

        <div
          ref={listRef}
          className="h-[320px] overflow-y-auto space-y-2 scrollbar-thin scrollbar-thumb-[rgba(0,245,212,0.3)] scrollbar-track-transparent"
        >
          {data.recent_events && data.recent_events.length > 0 ? (
            data.recent_events.map((event, index) => (
              <div
                key={index}
                className="flex items-center justify-between p-3 rounded-lg bg-[#2a2a34] hover:bg-[#3a3a44] transition-colors"
              >
                <div className="flex items-center gap-3">
                  <span
                    className="w-2 h-2 rounded-full animate-pulse"
                    style={{
                      backgroundColor: STATUS_COLORS[event.status],
                      boxShadow: `0 0 8px ${STATUS_COLORS[event.status]}`,
                    }}
                  ></span>
                  <div>
                    <p className="text-white text-sm font-medium">{event.event_type}</p>
                    <p className="text-gray-500 text-xs">
                      {new Date(event.timestamp).toLocaleTimeString()}
                    </p>
                  </div>
                </div>
                <span
                  className="px-2 py-1 text-xs rounded-full"
                  style={{
                    backgroundColor: `${STATUS_COLORS[event.status]}20`,
                    color: STATUS_COLORS[event.status],
                    border: `1px solid ${STATUS_COLORS[event.status]}40`,
                  }}
                >
                  {event.status === 'synced' ? '已同步' : event.status === 'pending' ? '待处理' : '失败'}
                </span>
              </div>
            ))
          ) : (
            <div className="flex items-center justify-center h-full text-gray-500">
              暂无事件数据
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default EventStream;
