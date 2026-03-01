'use client';

import { useEffect, useState } from 'react';
import { HealthScoreCard } from '@/components/HealthScoreCard';
import { ComponentCard } from '@/components/ComponentCard';
import { ChartCard } from '@/components/ChartCard';
import { CoherenceGraph3D } from '@/components/3DCoherenceGraph';
import { EventStream } from '@/components/EventStream';
import { MemorySync } from '@/components/MemorySync';
import { Phase3Gates } from '@/components/Phase3Gates';
import { SkillMatrix } from '@/components/SkillMatrix';
import { GovernancePanel } from '@/components/GovernancePanel';
import { AuditLog } from '@/components/AuditLog';
import { DashboardLayout } from '@/components/DashboardLayout';
import { SystemOverview } from '@/components/SystemOverview';
import { CapabilityMap } from '@/components/CapabilityMap';
import { WorkerGrid } from '@/components/WorkerGrid';
import { ImmuneSystemLog } from '@/components/ImmuneSystemLog';
import { NeuralPulsarStatus } from '@/components/NeuralPulsarStatus';
import { V5SovereignPanel } from '@/components/V5SovereignPanel';
import { ContextBusStream } from '@/components/ContextBusStream';
import { ActiveSquads } from '@/components/ActiveSquads';
import { GovernanceEvolution } from '@/components/GovernanceEvolution';
import PossessionStatus from '@/components/PossessionStatus';
import CognitiveHandoff from '@/components/CognitiveHandoff';


import { fetchDashboardMetrics, fetchMatrixData, fetchMemorySync, fetchSkills, fetchGovernanceCompliance, fetchSystemOverview, fetchCoherenceData } from '@/lib/api';


export default function DashboardPage() {
  const [mounted, setMounted] = useState(false);
  const [loading, setLoading] = useState(true);
  const [dashboardMetrics, setDashboardMetrics] = useState<any>(null);
  const [matrixData, setMatrixData] = useState<any>(null);
  const [coherenceData, setCoherenceData] = useState<any>(null);
  const [memorySyncData, setMemorySyncData] = useState<any>(null);
  const [skillsData, setSkillsData] = useState<any>(null);
  const [governanceData, setGovernanceData] = useState<any>(null);
  const [systemOverview, setSystemOverview] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [activeNav, setActiveNav] = useState('overview');

  useEffect(() => {
    setMounted(true);
    async function loadData() {
      console.log('🚀 Initializing Neural Link...');
      
      const safeFetch = async (fetcher: () => Promise<any>, label: string, defaultValue: any = null) => {
        try {
          const start = performance.now();
          const data = await fetcher();
          console.log(`✅ [${label}] Loaded in ${Math.round(performance.now() - start)}ms`);
          return data;
        } catch (err) {
          console.error(`❌ [${label}] Failed to load:`, err);
          return defaultValue;
        }
      };

      // Concurrent fetch but with individual safety
      const [dashboard, matrix, coherence, memorySync, skills, governance, overview] = await Promise.all([
        safeFetch(fetchDashboardMetrics, 'Dashboard'),
        safeFetch(fetchMatrixData, 'Matrix', { nodes: [], relations: [] }),
        safeFetch(fetchCoherenceData, 'Coherence', null),
        safeFetch(fetchMemorySync, 'MemorySync'),
        safeFetch(fetchSkills, 'Skills'),
        safeFetch(fetchGovernanceCompliance, 'Governance'),
        safeFetch(fetchSystemOverview, 'Overview')
      ]);

      if (dashboard) setDashboardMetrics(dashboard);
      if (matrix) setMatrixData(matrix);
      if (coherence) setCoherenceData(coherence);
      if (memorySync) setMemorySyncData(memorySync);
      if (skills) setSkillsData(skills);
      if (governance) setGovernanceData(governance);
      if (overview) setSystemOverview(overview);
      
      setLoading(false);
    }
    loadData();
  }, []);

  // Skip SSR to avoid hydration mismatch
  if (!mounted || loading) {
    return (
      <div
        className="min-h-screen flex items-center justify-center bg-[#0a0a0f]"
      >
        <div className="text-center">
          <div className="relative w-24 h-24 mx-auto">
            <div className="absolute inset-0 rounded-full border-2 border-cyan-500/20 animate-pulse-ring"></div>
            <div className="absolute inset-4 rounded-full border-2 border-purple-500/20 animate-pulse-ring" style={{ animationDelay: '1s' }}></div>
            <div className="absolute inset-0 flex items-center justify-center">
              <span className="text-4xl animate-pulse">🧠</span>
            </div>
          </div>
          <p className="mt-8 text-cyan-400 font-black tracking-[0.2em] uppercase text-sm animate-pulse">Initializing Genesis Link...</p>
          <p className="mt-2 text-[10px] text-gray-600 font-mono">Synchronizing Neural Matrix</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <DashboardLayout activeNav={activeNav} onNavigate={setActiveNav}>
        <div className="min-h-[60vh] flex items-center justify-center">
          <div className="text-center">
            <div
              className="w-20 h-20 mx-auto mb-4 rounded-full flex items-center justify-center"
              style={{ background: 'rgba(244, 63, 94, 0.1)' }}
            >
              <svg className="w-10 h-10" style={{ color: '#f43f5e' }} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </div>
            <p className="text-lg font-semibold" style={{ color: '#f43f5e' }}>加载失败</p>
            <p className="text-sm text-gray-500 mt-2">{error}</p>
            <button
              onClick={() => window.location.reload()}
              className="mt-4 px-4 py-2 text-white rounded-lg transition-all duration-300 hover:shadow-lg"
              style={{
                background: 'linear-gradient(135deg, #00f5d4 0%, #00b8a9 100%)',
              }}
            >
              刷新页面
            </button>
          </div>
        </div>
      </DashboardLayout>
    );
  }

  const components = dashboardMetrics?.components || {};

  // 根据activeNav渲染不同页面
  const renderContent = () => {
    switch (activeNav) {
      case 'architecture':
        return (
          <section>
            <div className="flex items-center gap-2 mb-6">
              <span className="h-6 rounded-full" style={{ width: '4px', background: 'linear-gradient(180deg, #00f5d4 0%, #00b8a9 100%)' }}></span>
              <h2 className="text-lg font-bold text-white">系统架构概览</h2>
            </div>
            <SystemOverview />
          </section>
        );

      case 'capabilities':
        return (
          <section>
            <div className="flex items-center gap-2 mb-6">
              <span className="h-6 rounded-full" style={{ width: '4px', background: 'linear-gradient(180deg, #ffd60a 0%, #ff9500 100%)' }}></span>
              <h2 className="text-lg font-bold text-white">能力地图</h2>
            </div>
            <CapabilityMap />
          </section>
        );

      case 'matrix':
        return (
          <section>
            <div className="flex items-center gap-2 mb-6">
              <span className="h-6 rounded-full" style={{ width: '4px', background: 'linear-gradient(180deg, #9b5de5 0%, #7b68ee 100%)' }}></span>
              <h2 className="text-lg font-bold text-white">Matrix 图谱 (3D)</h2>
            </div>
            <div className="rounded-2xl p-6" style={{ background: 'rgba(255, 255, 255, 0.03)', border: '1px solid rgba(0, 245, 212, 0.1)' }}>
              <CoherenceGraph3D data={coherenceData || matrixData} showResiduals={true} showEuFlow={true} />
            </div>
          </section>
        );

      case 'events':
        return (
          <section>
            <div className="flex items-center gap-2 mb-6">
              <span className="h-6 rounded-full" style={{ width: '4px', background: 'linear-gradient(180deg, #ff006e 0%, #ff4d6a 100%)' }}></span>
              <h2 className="text-lg font-bold text-white">事件流监控</h2>
            </div>
            <EventStream syncData={components['3pc_sync']} />
          </section>
        );

      case 'phase3':
        return (
          <section>
            <div className="flex items-center gap-2 mb-6">
              <span className="h-6 rounded-full" style={{ width: '4px', background: 'linear-gradient(180deg, #00f5d4 0%, #00b8a9 100%)' }}></span>
              <h2 className="text-lg font-bold text-white">Phase3 质量门禁</h2>
            </div>
            <Phase3Gates />
          </section>
        );

      case 'skills':
        return (
          <section>
            <div className="flex items-center gap-2 mb-6">
              <span className="h-6 rounded-full" style={{ width: '4px', background: 'linear-gradient(180deg, #ffd60a 0%, #ff9500 100%)' }}></span>
              <h2 className="text-lg font-bold text-white">技能矩阵</h2>
            </div>
            <SkillMatrix />
          </section>
        );

      case 'memory':
        return (
          <section>
            <div className="flex items-center gap-2 mb-6">
              <span className="h-6 rounded-full" style={{ width: '4px', background: 'linear-gradient(180deg, #00f5d4 0%, #00b8a9 100%)' }}></span>
              <h2 className="text-lg font-bold text-white">记忆同步</h2>
            </div>
            <div className="rounded-2xl p-6" style={{ background: 'rgba(255, 255, 255, 0.03)', border: '1px solid rgba(0, 245, 212, 0.1)' }}>
              <MemorySync data={memorySyncData} />
            </div>
          </section>
        );

      case 'governance':
        return (
          <section>
            <div className="flex items-center gap-2 mb-6">
              <span className="h-6 rounded-full" style={{ width: '4px', background: 'linear-gradient(180deg, #9b5de5 0%, #7b68ee 100%)' }}></span>
              <h2 className="text-lg font-bold text-white">治理合规</h2>
            </div>
            <GovernancePanel />
          </section>
        );

      case 'audit':
        return (
          <section>
            <div className="flex items-center gap-2 mb-6">
              <span className="h-6 rounded-full" style={{ width: '4px', background: 'linear-gradient(180deg, #00f5d4 0%, #00b8a9 100%)' }}></span>
              <h2 className="text-lg font-bold text-white">审计日志</h2>
            </div>
            <AuditLog />
          </section>
        );

      case 'overview':
      default:
        return (
          <div className="space-y-8 pb-12">
            {/* Top Row: System Heartbeat & Health */}
            <div className="grid gap-6 lg:grid-cols-3">
              <HealthScoreCard
                className="lg:col-span-2"
                score={dashboardMetrics?.overall_health_score || 0}
                status={dashboardMetrics?.overall_status || 'critical'}
              />
              <NeuralPulsarStatus data={components.neural_pulsar || {}} />
            </div>

            {/* V5 Sovereign Context */}
            <div className="mt-2 mb-6">
               <V5SovereignPanel />
            </div>

            {/* Soul Context: Who is possessing and what are they thinking */}
            <div className="grid gap-6 lg:grid-cols-3">
               <PossessionStatus />
               <div className="lg:col-span-2">
                  <CognitiveHandoff />
               </div>
            </div>

            {/* Neural Mirror: Matrix, Governance & Bus */}

            <div className="grid gap-6 lg:grid-cols-2">
               <section>
                  <div className="flex items-center gap-2 mb-4">
                    <span className="h-4 w-1 bg-cyan-500 rounded-full"></span>
                    <h2 className="text-sm font-bold uppercase tracking-widest text-gray-400">Coherence Matrix (3D)</h2>
                  </div>
                  <div className="neural-card rounded-2xl p-6 h-[400px] overflow-hidden relative">
                    <CoherenceGraph3D data={coherenceData || matrixData} showResiduals={true} showEuFlow={true} />
                  </div>
               </section>
               <section>
                  <div className="flex items-center gap-2 mb-4">
                    <span className="h-4 w-1 bg-purple-500 rounded-full"></span>
                    <h2 className="text-sm font-bold uppercase tracking-widest text-gray-400">Governance Evolution</h2>
                  </div>
                  <div className="h-[400px]">
                    <GovernanceEvolution rules={dashboardMetrics?.learned_governance || []} />
                  </div>
               </section>
            </div>

            <div className="grid gap-6 lg:grid-cols-3">
               <div className="lg:col-span-2">
                  <ImmuneSystemLog intercepts={dashboardMetrics?.recent_intercepts || []} />
               </div>
               <ContextBusStream />
            </div>
            <div className="grid gap-6 lg:grid-cols-3">
               <section className="lg:col-span-2">
                  <div className="flex items-center gap-2 mb-4">
                    <span className="h-4 w-1 bg-purple-500 rounded-full"></span>
                    <h2 className="text-sm font-bold uppercase tracking-widest text-gray-400">Worker Hive & Cognitive Load</h2>
                  </div>
                  <WorkerGrid 
                    workers={systemOverview?.workers || []} 
                    loads={dashboardMetrics?.worker_load || {}} 
                  />
               </section>
               <ActiveSquads />
            </div>


            {/* Pillar Status */}
            <section>
              <div className="flex items-center gap-2 mb-4">
                <span className="h-4 w-1 bg-blue-500 rounded-full"></span>
                <h2 className="text-sm font-bold uppercase tracking-widest text-gray-400">Subsystem Integrity</h2>
              </div>
              <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
                {components.neural_pulsar && <ComponentCard name="Pulsar Daemon" status={components.neural_pulsar} />}
                {components.matrix && <ComponentCard name="Matrix Engine" status={components.matrix} />}
                {components['3pc_sync'] && <ComponentCard name="Memory Sync" status={components['3pc_sync']} />}
                {components.governance && <ComponentCard name="Immune Core" status={components.governance} />}
              </div>
            </section>

            {/* Latest Brain Reports (Knowledge Distillation) */}
            {dashboardMetrics?.latest_reports && dashboardMetrics.latest_reports.length > 0 && (
              <section>
                <div className="flex items-center gap-2 mb-4">
                  <span className="h-4 w-1 bg-emerald-500 rounded-full"></span>
                  <h2 className="text-sm font-bold uppercase tracking-widest text-gray-400">Latest Brain Evolutions</h2>
                </div>
                <div className="grid gap-4 md:grid-cols-3">
                  {dashboardMetrics.latest_reports.map((report: any, idx: number) => (
                    <div key={idx} className="neural-card p-4 rounded-xl group cursor-pointer">
                      <div className="flex justify-between items-start mb-2">
                        <span className="text-[10px] text-emerald-500 font-bold uppercase">Distilled Knowledge</span>
                        <span className="text-[10px] text-gray-600">{new Date(report.created_at).toLocaleDateString()}</span>
                      </div>
                      <h4 className="text-sm font-bold text-gray-200 group-hover:text-cyan-400 transition-colors truncate">{report.title}</h4>
                      <div className="mt-4 flex items-center gap-2 text-[10px] text-gray-500">
                        <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /></svg>
                        {report.filename}
                      </div>
                    </div>
                  ))}
                </div>
              </section>
            )}
          </div>
        );
    }
  };

  return (
    <DashboardLayout activeNav={activeNav} onNavigate={setActiveNav}>
      {renderContent()}
    </DashboardLayout>
  );
}
