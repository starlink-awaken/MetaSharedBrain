'use client';

import { useEffect, useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { fetchGovernanceCompliance, GovernanceCompliance } from '@/lib/api';
import { cn } from '@/lib/utils';

interface GovernancePanelProps {
  className?: string;
}

export function GovernancePanel({ className }: GovernancePanelProps) {
  const [data, setData] = useState<GovernanceCompliance | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadData() {
      try {
        const result = await fetchGovernanceCompliance();
        setData(result);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load governance data');
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  if (loading) {
    return (
      <Card className={cn('w-full', className)}>
        <CardHeader>
          <CardTitle>治理合规</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-center h-40">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-[#00f5d4]"></div>
          </div>
        </CardContent>
      </Card>
    );
  }

  if (error || !data) {
    return (
      <Card className={cn('w-full', className)}>
        <CardHeader>
          <CardTitle>治理合规</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center text-slate-500 py-8">
            {error || '暂无数据'}
          </div>
        </CardContent>
      </Card>
    );
  }

  const { active_rules_count = 0, conflicts_count = 0, compliance_rate = 0, rules = [], recent_conflicts = [] } = data || {};

  // Handle legacy API format (returns active_rules instead of rules array)
  const actualActiveRules = typeof active_rules_count === 'number' ? active_rules_count : rules.length;
  const actualConflicts = typeof conflicts_count === 'number' ? conflicts_count : 0;
  const actualCompliance = typeof compliance_rate === 'number' ? compliance_rate : 0;

  // Default empty arrays if not present
  const rulesList = Array.isArray(rules) ? rules : [];
  const conflictsList = Array.isArray(recent_conflicts) ? recent_conflicts : [];

  // Calculate rule counts by type and status (only if rules exist)
  const constitutionalRules = rulesList.filter(r => r.type === 'constitutional');
  const metaRules = rulesList.filter(r => r.type === 'meta');
  const ethicalRules = rulesList.filter(r => r.type === 'ethical');

  const activeCount = (arr: typeof rulesList) => arr.filter(r => r.status === 'active').length;
  const pendingCount = (arr: typeof rulesList) => arr.filter(r => r.status === 'pending').length;
  const revokedCount = (arr: typeof rulesList) => arr.filter(r => r.status === 'revoked').length;

  return (
    <Card className={cn('w-full', className)}>
      <CardHeader className="pb-4">
        <CardTitle className="text-lg font-semibold text-slate-700">治理合规</CardTitle>
      </CardHeader>
      <CardContent className="space-y-6">
        {/* Compliance Overview */}
        <div className="flex items-center justify-around">
          {/* Compliance Rate Ring */}
          <div className="relative w-32 h-32">
            <svg className="w-full h-full transform -rotate-90" viewBox="0 0 128 128">
              <circle
                cx="64"
                cy="64"
                r="56"
                stroke="#0a0a0f"
                strokeWidth="8"
                fill="transparent"
              />
              <circle
                cx="64"
                cy="64"
                r="56"
                stroke="#00f5d4"
                strokeWidth="8"
                fill="transparent"
                strokeDasharray={352}
                strokeDashoffset={352 - (352 * compliance_rate / 100)}
                strokeLinecap="round"
              />
            </svg>
            <div className="absolute inset-0 flex items-center justify-center">
              <span className="text-3xl font-bold text-[#00f5d4]">{compliance_rate}%</span>
            </div>
          </div>

          {/* Stats */}
          <div className="space-y-3">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-emerald-100 flex items-center justify-center">
                <svg className="w-5 h-5 text-emerald-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <div>
                <div className="text-xs text-slate-500">活跃规则</div>
                <div className="text-xl font-bold text-slate-700">{actualActiveRules}</div>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-amber-100 flex items-center justify-center">
                <svg className="w-5 h-5 text-amber-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
              </div>
              <div>
                <div className="text-xs text-slate-500">冲突检测</div>
                <div className="text-xl font-bold text-slate-700">{actualConflicts}</div>
              </div>
            </div>
          </div>
        </div>

        {/* Rule Status */}
        <div className="space-y-3">
          <h4 className="text-sm font-semibold text-slate-600">规则状态</h4>
          <div className="grid grid-cols-3 gap-2">
            {/* Constitutional Rules */}
            <div className="p-3 rounded-lg bg-slate-50 border border-slate-100">
              <div className="text-xs text-slate-500 mb-2">宪法规则</div>
              <div className="flex items-center gap-2 text-xs">
                <span className="flex items-center gap-1">
                  <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
                  {activeCount(constitutionalRules)}
                </span>
                <span className="flex items-center gap-1">
                  <span className="w-2 h-2 rounded-full bg-amber-500"></span>
                  {pendingCount(constitutionalRules)}
                </span>
                <span className="flex items-center gap-1">
                  <span className="w-2 h-2 rounded-full bg-slate-400"></span>
                  {revokedCount(constitutionalRules)}
                </span>
              </div>
            </div>

            {/* Meta Rules */}
            <div className="p-3 rounded-lg bg-slate-50 border border-slate-100">
              <div className="text-xs text-slate-500 mb-2">元规则</div>
              <div className="flex items-center gap-2 text-xs">
                <span className="flex items-center gap-1">
                  <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
                  {activeCount(metaRules)}
                </span>
                <span className="flex items-center gap-1">
                  <span className="w-2 h-2 rounded-full bg-amber-500"></span>
                  {pendingCount(metaRules)}
                </span>
                <span className="flex items-center gap-1">
                  <span className="w-2 h-2 rounded-full bg-slate-400"></span>
                  {revokedCount(metaRules)}
                </span>
              </div>
            </div>

            {/* Ethical Rules */}
            <div className="p-3 rounded-lg bg-slate-50 border border-slate-100">
              <div className="text-xs text-slate-500 mb-2">伦理规则</div>
              <div className="flex items-center gap-2 text-xs">
                <span className="flex items-center gap-1">
                  <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
                  {activeCount(ethicalRules)}
                </span>
                <span className="flex items-center gap-1">
                  <span className="w-2 h-2 rounded-full bg-amber-500"></span>
                  {pendingCount(ethicalRules)}
                </span>
                <span className="flex items-center gap-1">
                  <span className="w-2 h-2 rounded-full bg-slate-400"></span>
                  {revokedCount(ethicalRules)}
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Legend */}
        <div className="flex items-center justify-center gap-6 text-xs text-slate-500">
          <span className="flex items-center gap-1">
            <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
            生效
          </span>
          <span className="flex items-center gap-1">
            <span className="w-2 h-2 rounded-full bg-amber-500"></span>
            待审批
          </span>
          <span className="flex items-center gap-1">
            <span className="w-2 h-2 rounded-full bg-slate-400"></span>
            已废除
          </span>
        </div>

        {/* Recent Conflicts */}
        <div className="space-y-3">
          <h4 className="text-sm font-semibold text-slate-600">最近冲突</h4>
          {recent_conflicts.length === 0 ? (
            <div className="text-center text-slate-400 py-4 text-sm">
              暂无冲突记录
            </div>
          ) : (
            <div className="space-y-2 max-h-40 overflow-y-auto">
              {recent_conflicts.slice(0, 5).map((conflict) => (
                <div
                  key={conflict.id}
                  className="flex items-center justify-between p-2 rounded bg-slate-50 text-sm"
                >
                  <div className="flex-1 min-w-0">
                    <div className="text-slate-700 truncate">{conflict.description}</div>
                    <div className="text-xs text-slate-400">
                      {new Date(conflict.created_at).toLocaleString('zh-CN')}
                    </div>
                  </div>
                  <span className={cn(
                    'ml-2 px-2 py-0.5 rounded text-xs font-medium',
                    conflict.status === 'resolved' && 'bg-emerald-100 text-emerald-700',
                    conflict.status === 'pending' && 'bg-amber-100 text-amber-700',
                    conflict.status === 'escalated' && 'bg-rose-100 text-rose-700'
                  )}>
                    {conflict.status === 'resolved' ? '已解决' :
                     conflict.status === 'pending' ? '待处理' : '已升级'}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
}

export default GovernancePanel;
