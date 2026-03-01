'use client';

import { useState } from 'react';
import { cn } from '@/lib/utils';

interface NavItem {
  id: string;
  label: string;
  icon: string;
}

const navItems: NavItem[] = [
  { id: 'overview', label: '总览', icon: '📊' },
  { id: 'architecture', label: '架构', icon: '🏗️' },
  { id: 'capabilities', label: '能力', icon: '💪' },
  { id: 'matrix', label: 'Matrix图谱', icon: '🔮' },
  { id: 'events', label: '事件流', icon: '⚡' },
  { id: 'phase3', label: 'Phase3', icon: '🎯' },
  { id: 'skills', label: '技能', icon: '🛠️' },
  { id: 'memory', label: '记忆', icon: '🧠' },
  { id: 'governance', label: '治理', icon: '⚖️' },
  { id: 'audit', label: '审计', icon: '📋' },
];

interface SidebarProps {
  activeItem?: string;
  onNavigate?: (id: string) => void;
  isOpen?: boolean;
  onToggle?: () => void;
}

export function Sidebar({ activeItem = 'overview', onNavigate, isOpen = true, onToggle }: SidebarProps) {
  const [hoveredItem, setHoveredItem] = useState<string | null>(null);

  return (
    <>
      {/* 移动端遮罩层 */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-black/80 backdrop-blur-sm z-40 lg:hidden"
          onClick={onToggle}
        />
      )}

      {/* 侧边栏 */}
      <aside
        className={`
          fixed top-0 left-0 h-full z-50
          transition-transform duration-300 ease-in-out
          ${isOpen ? 'translate-x-0' : '-translate-x-full'}
          lg:translate-x-0 bg-[#0a0a0f] border-r border-white/5
        `}
        style={{ width: '240px' }}
      >
        {/* Logo区域 */}
        <div className="p-6 border-b border-white/5 mb-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-cyan-500/10 border border-cyan-500/20 flex items-center justify-center shadow-[0_0_15px_rgba(0,245,212,0.1)]">
              <span className="text-xl">🧠</span>
            </div>
            <div>
              <h1 className="text-lg font-black tracking-tight text-white leading-none">SharedBrain</h1>
              <p className="text-[9px] text-cyan-500 font-bold uppercase tracking-widest mt-1">Core Interface</p>
            </div>
          </div>
        </div>

        {/* 导航菜单 */}
        <nav className="px-3 space-y-1">
          {navItems.map((item) => {
            const isActive = activeItem === item.id;
            const isHovered = hoveredItem === item.id;

            return (
              <button
                key={item.id}
                onClick={() => onNavigate?.(item.id)}
                onMouseEnter={() => setHoveredItem(item.id)}
                onMouseLeave={() => setHoveredItem(null)}
                className={cn(
                  "w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-300 text-left relative overflow-hidden group",
                  isActive 
                    ? "bg-cyan-500/10 text-cyan-400 border border-cyan-500/20 shadow-[0_0_20px_rgba(0,245,212,0.05)]" 
                    : "text-gray-500 hover:text-gray-200 hover:bg-white/5"
                )}
              >
                {isActive && (
                  <span className="absolute left-0 top-1/4 bottom-1/4 w-1 bg-cyan-500 rounded-full shadow-[0_0_8px_#00f5d4]"></span>
                )}
                <span className={cn("text-lg", isActive ? "opacity-100" : "opacity-50 grayscale group-hover:opacity-100 group-hover:grayscale-0 transition-all")}>
                  {item.icon}
                </span>
                <span className="text-xs font-bold uppercase tracking-wider">{item.label}</span>
              </button>
            );
          })}
        </nav>

        {/* 底部信息 */}
        <div className="absolute bottom-0 left-0 right-0 p-4">
          <div className="p-4 rounded-2xl bg-cyan-500/5 border border-cyan-500/10 text-center">
            <div className="flex items-center justify-center gap-2 mb-1">
              <span className="w-1.5 h-1.5 bg-cyan-500 rounded-full animate-pulse shadow-[0_0_8px_#00f5d4]"></span>
              <span className="text-[10px] text-cyan-500 font-black uppercase tracking-tighter">System Online</span>
            </div>
            <p className="text-[8px] text-gray-600 font-mono">NODE_GENESIS_01</p>
          </div>
        </div>
      </aside>
    </>
  );
}

export { navItems };
