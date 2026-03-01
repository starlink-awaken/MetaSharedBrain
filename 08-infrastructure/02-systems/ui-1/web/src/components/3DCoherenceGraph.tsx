'use client';

import { useEffect, useRef, useState } from 'react';
import { ForceGraph3D } from 'react-force-graph';
import * as THREE from 'three';

interface CoherenceNode {
  id: string;
  pillar: number;
  layer: number;
  name: string;
  type: string;
  status: string;
  maturity: number;
  eu_balance?: number;
  residual_type?: 'PILLAR' | 'DNA_RESIDUAL';
  context_summary?: string;
}

interface CoherenceData {
  nodes: CoherenceNode[];
  links: Array<{ source: string; target: string }>;
  eu_snapshot?: Record<string, number>;
  residual_count?: number;
}

interface CoherenceGraph3DProps {
  data?: CoherenceData;
  className?: string;
  showResiduals?: boolean;
  showEuFlow?: boolean;
}

export function CoherenceGraph3D({ data, className, showResiduals = true, showEuFlow = true }: CoherenceGraph3DProps) {
  const fgRef = useRef<any>();
  const [mounted, setMounted] = useState(false);
  const [hoveredNode, setHoveredNode] = useState<CoherenceNode | null>(null);

  useEffect(() => {
    setMounted(true);
  }, []);

  const getMaturityColor = (maturity: number, residualType?: string) => {
    // DNA residuals use purple/violet palette
    if (residualType === 'DNA_RESIDUAL') {
      if (maturity >= 80) return '#a855f7'; // Violet (Strong gene)
      if (maturity >= 60) return '#d946ef'; // Fuchsia (Active gene)
      return '#ec4899';                     // Pink (Weak gene)
    }
    // Pillar nodes: cyan→yellow→orange→red gravity spectrum
    if (maturity >= 80) return '#00f5d4'; // Cyan (Alive)
    if (maturity >= 60) return '#eab308'; // Yellow (Active)
    if (maturity >= 40) return '#f97316'; // Orange (Stagnant)
    return '#ef4444';                     // Red (Red-shift/Dying)
  };

  const getNodeSize = (node: CoherenceNode) => {
    // EU flow increases node size for PILLAR nodes
    if (showEuFlow && node.eu_balance && node.residual_type !== 'DNA_RESIDUAL') {
      return Math.max(2, (100 - node.maturity) / 10 + 2 + node.eu_balance * 0.5);
    }
    return (100 - node.maturity) / 10 + 2;
  };

  const mockData: CoherenceData = {
    nodes: [
      { id: '08-ILSGateway', pillar: 8, layer: 2, name: 'ILS Gateway', type: 'INFRA', status: 'ACTIVE', maturity: 86, eu_balance: 12.5, residual_type: 'PILLAR' },
      { id: '08-CryptEngine', pillar: 8, layer: 2, name: 'Crypt Engine', type: 'INFRA', status: 'ACTIVE', maturity: 72, eu_balance: 8.0, residual_type: 'PILLAR' },
      { id: '06-RFC', pillar: 6, layer: 1, name: 'RFC Theory', type: 'CONTEXT', status: 'ACTIVE', maturity: 65, eu_balance: 5.0, residual_type: 'PILLAR' },
      { id: '07-memory', pillar: 7, layer: 2, name: 'Memory System', type: 'INFRA', status: 'ACTIVE', maturity: 78, eu_balance: 10.0, residual_type: 'PILLAR' },
      { id: '09-Governance', pillar: 9, layer: 1, name: 'Governance', type: 'GOVERNANCE', status: 'ACTIVE', maturity: 82, eu_balance: 9.5, residual_type: 'PILLAR' },
      // DNA Residual nodes
      { id: 'dna-schnorr_zkp', pillar: 7, layer: 3, name: 'Schnorr ZKP', type: 'DNA_RESIDUAL', status: 'ACTIVE', maturity: 90, eu_balance: 0.95, residual_type: 'DNA_RESIDUAL', context_summary: 'RFC-3526 Group-14 ZKP, 18 tests' },
      { id: 'dna-hive_memory', pillar: 7, layer: 3, name: 'Hive Memory', type: 'DNA_RESIDUAL', status: 'ACTIVE', maturity: 88, eu_balance: 0.92, residual_type: 'DNA_RESIDUAL', context_summary: 'Thread-safe SQLite, 46 tests' },
      { id: 'dna-react_loop', pillar: 7, layer: 3, name: 'ReActLoop', type: 'DNA_RESIDUAL', status: 'ACTIVE', maturity: 85, eu_balance: 0.88, residual_type: 'DNA_RESIDUAL', context_summary: '5-phase cognitive loop, 22 tests' },
    ],
    links: [
      { source: '06-RFC', target: '07-memory' },
      { source: '07-memory', target: '08-ILSGateway' },
      { source: '07-memory', target: '08-CryptEngine' },
      { source: '08-ILSGateway', target: '09-Governance' },
      { source: 'dna-schnorr_zkp', target: '07-memory' },
      { source: 'dna-hive_memory', target: '07-memory' },
      { source: 'dna-react_loop', target: '07-memory' },
    ],
  };

  const graphData = data || mockData;

  // Filter nodes based on display flags
  const filteredNodes = graphData.nodes.filter(node => {
    if (!showResiduals && node.residual_type === 'DNA_RESIDUAL') return false;
    return true;
  });
  const nodeIds = new Set(filteredNodes.map(n => n.id));
  const filteredLinks = graphData.links.filter(
    l => nodeIds.has(String(typeof l.source === 'object' ? (l.source as any).id : l.source))
      && nodeIds.has(String(typeof l.target === 'object' ? (l.target as any).id : l.target))
  );

  const totalEU = Object.values(graphData.eu_snapshot || {}).reduce((a, b) => a + b, 0);

  if (!mounted) return <div className="h-[600px] w-full bg-gray-900 animate-pulse rounded-lg" />;

  return (
    <div className={`relative h-[600px] w-full bg-black rounded-lg shadow-2xl overflow-hidden ${className}`}>
      {/* Overlay: EU flow summary */}
      <div className="absolute top-3 left-3 z-10 text-xs text-gray-400 space-y-1 pointer-events-none">
        <div className="bg-black/60 rounded px-2 py-1">
          <span className="text-cyan-400 font-mono">⚡ EU Total:</span> <span className="text-white font-mono">{totalEU.toFixed(2)}</span>
        </div>
        <div className="bg-black/60 rounded px-2 py-1">
          <span className="text-violet-400 font-mono">🧬 DNA Residuals:</span> <span className="text-white font-mono">{filteredNodes.filter(n => n.residual_type === 'DNA_RESIDUAL').length}</span>
        </div>
      </div>

      {/* Hovered node tooltip */}
      {hoveredNode && (
        <div className="absolute top-3 right-3 z-10 bg-black/80 border border-gray-700 rounded px-3 py-2 text-xs text-white max-w-[200px] pointer-events-none">
          <div className="font-bold text-cyan-400">{hoveredNode.name}</div>
          <div className="text-gray-400">Maturity: {hoveredNode.maturity}%</div>
          {hoveredNode.eu_balance !== undefined && hoveredNode.eu_balance > 0 && (
            <div className="text-yellow-400">EU: {hoveredNode.eu_balance.toFixed(2)}</div>
          )}
          {hoveredNode.context_summary && (
            <div className="text-gray-500 mt-1 text-[10px]">{hoveredNode.context_summary}</div>
          )}
        </div>
      )}

      <ForceGraph3D
        ref={fgRef}
        graphData={{ nodes: filteredNodes, links: filteredLinks }}
        nodeLabel={(node: any) => `${node.name} (${node.maturity}%)`}
        nodeColor={(node: any) => getMaturityColor(node.maturity, node.residual_type)}
        nodeVal={(node: any) => getNodeSize(node)}
        linkDirectionalParticles={2}
        linkDirectionalParticleSpeed={0.005}
        linkColor={(link: any) => {
          // EU flow links glow gold; DNA links pulse violet
          const targetId = typeof link.target === 'object' ? link.target?.id : link.target;
          if (targetId && String(targetId).startsWith('dna-')) return '#a855f7';
          return '#ffffff44';
        }}
        backgroundColor="#000000"
        onNodeHover={(node: any) => setHoveredNode(node || null)}
        onNodeClick={(node: any) => {
          const distance = 40;
          const distRatio = 1 + distance / Math.hypot(node.x || 1, node.y || 1, node.z || 1);
          fgRef.current?.cameraPosition(
            { x: node.x * distRatio, y: node.y * distRatio, z: node.z * distRatio },
            node,
            3000
          );
        }}
        nodeThreeObject={(node: any) => {
          const isDNA = node.residual_type === 'DNA_RESIDUAL';
          // DNA nodes: icosahedron for "life-like" organic shape
          const geometry = isDNA
            ? new THREE.IcosahedronGeometry(4, 0)
            : new THREE.SphereGeometry(5, 8, 8);
          const material = new THREE.MeshPhongMaterial({
            color: getMaturityColor(node.maturity, node.residual_type),
            transparent: true,
            opacity: isDNA ? 0.9 : 0.8,
            shininess: isDNA ? 150 : 100,
            wireframe: isDNA,
          });
          return new THREE.Mesh(geometry, material);
        }}
        nodeThreeObjectExtend={false}
      />
    </div>
  );
}
