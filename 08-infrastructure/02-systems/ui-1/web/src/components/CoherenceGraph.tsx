'use client';

import { useCallback, useState } from 'react';
import ReactFlow, {
  Node,
  Edge,
  Controls,
  Background,
  BackgroundVariant,
  useNodesState,
  useEdgesState,
  NodeTypes,
  Handle,
  Position,
} from 'reactflow';
import 'reactflow/dist/style.css';
import { cn } from '@/lib/utils';

interface MatrixNode {
  id: string;
  pillar: number;
  layer: number;
  name: string;
  type: string;
  status: string;
  maturity: number;
}

interface MatrixData {
  nodes: MatrixNode[];
  edges?: Array<{ source: string; target: string }>;
}

interface CoherenceGraphProps {
  data?: MatrixData;
  className?: string;
}

const getMaturityColor = (maturity: number) => {
  if (maturity >= 80) return '#22c55e';
  if (maturity >= 60) return '#eab308';
  if (maturity >= 40) return '#f97316';
  return '#ef4444';
};

const getNodeTypeStyle = (type: string) => {
  switch (type) {
    case 'INFRA': return { border: '#3b82f6', bg: '#dbeafe' };
    case 'CONTEXT': return { border: '#8b5cf6', bg: '#ede9fe' };
    case 'GOVERNANCE': return { border: '#ec4899', bg: '#fce7f3' };
    default: return { border: '#6b7280', bg: '#f3f4f6' };
  }
};

const CustomNode = ({ id, data, selected }: any) => {
  const style = getNodeTypeStyle(data.type);
  const maturityColor = getMaturityColor(data.maturity);

  return (
    <div className={`px-4 py-2 rounded-lg shadow-md border-2 transition-all ${selected ? 'ring-2 ring-blue-500' : ''}`}
      style={{ backgroundColor: style.bg, borderColor: style.border }}>
      <Handle type="target" position={Position.Top} />
      <div className="flex items-center gap-2">
        <div className="w-3 h-3 rounded-full" style={{ backgroundColor: maturityColor }} />
        <div>
          <div className="text-sm font-semibold text-gray-900">{data.name}</div>
          <div className="text-xs text-gray-500">Maturity: {data.maturity}% | Layer: {data.layer}</div>
        </div>
      </div>
      <Handle type="source" position={Position.Bottom} />
    </div>
  );
};

const nodeTypes: NodeTypes = { custom: CustomNode };

export function CoherenceGraph({ data, className }: CoherenceGraphProps) {
  const mockData: MatrixData = {
    nodes: [
      { id: '08-ILSGateway', pillar: 8, layer: 2, name: 'ILS Gateway', type: 'INFRA', status: 'ACTIVE', maturity: 86 },
      { id: '08-CryptEngine', pillar: 8, layer: 2, name: 'Crypt Engine', type: 'INFRA', status: 'ACTIVE', maturity: 72 },
      { id: '06-RFC', pillar: 6, layer: 1, name: 'RFC Theory', type: 'CONTEXT', status: 'ACTIVE', maturity: 65 },
      { id: '07-Memory', pillar: 7, layer: 2, name: 'Memory System', type: 'INFRA', status: 'ACTIVE', maturity: 78 },
      { id: '09-Governance', pillar: 9, layer: 1, name: 'Governance', type: 'GOVERNANCE', status: 'ACTIVE', maturity: 82 },
    ],
    edges: [
      { source: '06-RFC', target: '07-Memory' },
      { source: '07-Memory', target: '08-ILSGateway' },
      { source: '07-Memory', target: '08-CryptEngine' },
      { source: '08-ILSGateway', target: '09-Governance' },
    ],
  };

  const matrixData = data || mockData;

  const initialNodes: Node[] = matrixData.nodes.map((node, index) => ({
    id: node.id,
    type: 'custom',
    position: { x: (index % 3) * 250 + 50, y: Math.floor(index / 3) * 150 + 50 },
    data: { name: node.name, type: node.type, maturity: node.maturity, layer: node.layer },
  }));

  const initialEdges: Edge[] = (matrixData.edges || []).map((edge) => ({
    id: `${edge.source}-${edge.target}`,
    source: edge.source,
    target: edge.target,
    animated: true,
    style: { stroke: '#6b7280', strokeWidth: 2 },
  }));

  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges);

  return (
    <div className={`h-[600px] w-full bg-white rounded-lg shadow-lg ${className}`}>
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        nodeTypes={nodeTypes}
        fitView
        attributionPosition="bottom-right"
      >
        <Controls />
        <Background variant={BackgroundVariant.Dots} gap={12} size={1} color="#00f5d4" />
      </ReactFlow>
    </div>
  );
}
