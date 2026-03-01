'use client';

import { useState, ReactNode } from 'react';
import { Sidebar, navItems } from './Sidebar';

interface DashboardLayoutProps {
  children: ReactNode;
  activeNav?: string;
  onNavigate?: (id: string) => void;
}

export function DashboardLayout({
  children,
  activeNav = 'overview',
  onNavigate,
}: DashboardLayoutProps) {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const currentItem = navItems.find((item) => item.id === activeNav);

  return (
    <div className="min-h-screen bg-[#0a0a0f]">
      {/* 移动端菜单按钮 */}
      <button
        onClick={() => setSidebarOpen(!sidebarOpen)}
        className="fixed top-4 left-4 z-50 lg:hidden p-2 rounded-lg bg-cyan-500/10 backdrop-blur-lg border border-cyan-500/20 text-cyan-400"
      >
        <svg
          className="w-6 h-6"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          {sidebarOpen ? (
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          ) : (
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
          )}
        </svg>
      </button>

      {/* 侧边栏 */}
      <Sidebar
        activeItem={activeNav}
        onNavigate={(id) => {
          onNavigate?.(id);
          setSidebarOpen(false);
        }}
        isOpen={sidebarOpen}
        onToggle={() => setSidebarOpen(false)}
      />

      {/* 主内容区 */}
      <main
        className={`
          min-h-screen transition-all duration-300
          lg:ml-[240px]
        `}
      >
        {/* 顶部导航栏 */}
        <header
          className="sticky top-0 z-40 backdrop-blur-xl border-b border-white/5 bg-[#0a0a0f]/80"
        >
          <div className="container mx-auto px-6 py-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-4 pl-12 lg:pl-0">
                <div>
                  <h1 className="text-2xl font-black tracking-tight text-white neural-glow-cyan">
                    {currentItem?.label || 'Dashboard'}
                  </h1>
                  <p className="text-[10px] text-cyan-500/70 uppercase tracking-widest font-bold">Neural Observability Node</p>
                </div>
              </div>
              <div className="flex items-center gap-6">
                <div className="text-right hidden sm:block">
                  <p className="text-[10px] text-gray-500 uppercase font-bold">Local Interface Time</p>
                  <p className="text-xs font-mono text-gray-400">
                    {new Date().toLocaleTimeString()}
                  </p>
                </div>
                <div
                  className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-cyan-500/5 border border-cyan-500/10"
                >
                  <span className="w-1.5 h-1.5 bg-cyan-500 rounded-full animate-pulse shadow-[0_0_8px_#00f5d4]"></span>
                  <span className="text-[10px] font-bold text-cyan-500 uppercase tracking-tighter">Genesis Link Active</span>
                </div>
              </div>
            </div>
          </div>
        </header>

        {/* 页面内容 */}
        <div className="container mx-auto px-6 py-8">
          {children}
        </div>

        {/* 页脚 */}
        <footer className="container mx-auto px-6 py-12">
          <div className="text-center text-[10px] text-gray-700 border-t border-white/5 pt-8 uppercase tracking-[0.3em]">
            <p>SharedBrain Neural Interface v2.1.0 — {new Date().getFullYear()}</p>
          </div>
        </footer>
      </main>
    </div>
  );
}
