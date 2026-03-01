'use client';

import { useEffect, useState } from 'react';
import { fetchSkills, SkillsMatrix, Skill } from '@/lib/api';

const CATEGORY_LABELS: Record<string, { zh: string; en: string; color: string }> = {
  Execution: { zh: '执行类', en: 'Execution', color: 'bg-blue-500' },
  Thinking: { zh: '思考类', en: 'Thinking', color: 'bg-purple-500' },
  Perception: { zh: '感知类', en: 'Perception', color: 'bg-amber-500' },
  Verification: { zh: '验证类', en: 'Verification', color: 'bg-emerald-500' },
  Collaboration: { zh: '协作类', en: 'Collaboration', color: 'bg-rose-500' },
  core: { zh: '核心', en: 'Core', color: 'bg-blue-500' },
  testing: { zh: '测试', en: 'Testing', color: 'bg-emerald-500' },
  governance: { zh: '治理', en: 'Governance', color: 'bg-rose-500' },
  analytics: { zh: '分析', en: 'Analytics', color: 'bg-purple-500' },
  unknown: { zh: '未知', en: 'Unknown', color: 'bg-slate-500' },
};

function mapCategory(cat: string): string {
  const mapping: Record<string, string> = {
    core: 'Execution',
    testing: 'Verification',
    governance: 'Collaboration',
    analytics: 'Thinking',
  };
  return mapping[cat] || cat;
}

interface SkillCardProps {
  skill: Skill;
}

function SkillCard({ skill }: SkillCardProps) {
  const displayCategory = mapCategory(skill.category);
  const categoryInfo = CATEGORY_LABELS[displayCategory] || CATEGORY_LABELS[skill.category] || CATEGORY_LABELS.unknown;

  return (
    <div className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-lg p-3 hover:border-[#00f5d4] transition-all">
      <div className="flex items-start justify-between gap-2 mb-2">
        <span className="text-[#00f5d4] font-medium text-sm">{skill.name}</span>
        <span className={`text-xs px-2 py-0.5 rounded-full ${categoryInfo.color} text-white`}>
          {categoryInfo.zh}
        </span>
      </div>
      <p className="text-xs text-[#a0a0a0] line-clamp-2">{skill.description}</p>
    </div>
  );
}

interface CategoryStatsProps {
  skills: Skill[];
}

function CategoryStats({ skills }: CategoryStatsProps) {
  const categoryCounts: Record<string, number> = {};

  skills.forEach(skill => {
    const cat = mapCategory(skill.category);
    categoryCounts[cat] = (categoryCounts[cat] || 0) + 1;
  });

  const categories = ['Execution', 'Thinking', 'Perception', 'Verification', 'Collaboration'];

  return (
    <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
      {categories.map(cat => {
        const info = CATEGORY_LABELS[cat];
        const count = categoryCounts[cat] || 0;
        return (
          <div
            key={cat}
            className="bg-[#1e293b] border border-[rgba(0,245,212,0.1)] rounded-lg p-3 text-center"
          >
            <div className="text-2xl font-bold text-white mb-1">{count}</div>
            <div className="text-xs text-[#a0a0a0]">{info.zh}</div>
          </div>
        );
      })}
    </div>
  );
}

export function SkillMatrix() {
  const [data, setData] = useState<SkillsMatrix | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadData() {
      try {
        const result = await fetchSkills();
        setData(result);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load skills');
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-[#00f5d4]">加载中...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-red-400">错误: {error}</div>
      </div>
    );
  }

  if (!data) {
    return null;
  }

  return (
    <div className="space-y-6">
      {/* Stats Summary */}
      <div className="grid grid-cols-3 gap-4">
        <div className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-lg p-4 text-center">
          <div className="text-3xl font-bold text-[#00f5d4]">{data.total_skills}</div>
          <div className="text-sm text-[#a0a0a0] mt-1">总技能数</div>
        </div>
        <div className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-lg p-4 text-center">
          <div className="text-3xl font-bold text-emerald-400">{data.usage_stats.active}</div>
          <div className="text-sm text-[#a0a0a0] mt-1">活跃技能</div>
        </div>
        <div className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-lg p-4 text-center">
          <div className="text-3xl font-bold text-white">{Object.keys(data.categories).length}</div>
          <div className="text-sm text-[#a0a0a0] mt-1">分类数</div>
        </div>
      </div>

      {/* Category Breakdown */}
      <CategoryStats skills={data.skills} />

      {/* Skills Grid */}
      <div>
        <h3 className="text-lg font-semibold text-white mb-4">技能列表</h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
          {data.skills.map(skill => (
            <SkillCard key={skill.id} skill={skill} />
          ))}
        </div>
        {data.skills.length === 0 && (
          <div className="text-center text-[#a0a0a0] py-8">暂无技能数据</div>
        )}
      </div>
    </div>
  );
}
