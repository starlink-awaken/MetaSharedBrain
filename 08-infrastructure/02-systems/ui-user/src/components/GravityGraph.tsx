"use client";

import React, { useEffect, useRef, useMemo } from 'react';
import ForceGraph3D from 'react-force-graph-3d';
import * as THREE from 'three';

interface Node {
  id: string;
  name: string;
  val: number; // Mass
  color?: string;
  type?: string;
  __threeObj?: THREE.Object3D;
}

interface Link {
  source: string;
  target: string;
  intensity?: number;
  tension?: number;
}

interface GraphData {
  nodes: Node[];
  links: Link[];
}

export const GravityGraph: React.FC<{ data?: GraphData, filter?: (data: any) => GraphData }> = ({ data: initialData, filter }) => {
  const fgRef = useRef<any>(null);
  const [rawData, setRawData] = React.useState<GraphData>(initialData || { nodes: [], links: [] });

  // RFC-016: WebSocket Telemetry Integration
  const socketRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    const socket = new WebSocket('ws://localhost:8001/ws/telemetry');
    socketRef.current = socket;
    
    socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        // Client-side smoothing: Merge new nodes/links with existing ones
        setRawData(prev => {
          const nodeMap = new Map(prev.nodes.map(n => [n.id, n]));
          data.nodes.forEach((n: Node) => {
            const existing = nodeMap.get(n.id);
            nodeMap.set(n.id, { ...existing, ...n });
          });
          
          return {
            nodes: Array.from(nodeMap.values()),
            links: data.edges || data.links || []
          };
        });
      } catch (err) {
        console.error('Failed to parse telemetry:', err);
      }
    };

    return () => socket.close();
  }, []);

  const graphData = useMemo(() => {
    return filter ? filter(rawData) : rawData;
  }, [rawData, filter]);

  // Custom shader for pulsating aura effect
  const nodeThreeObject = useMemo(() => {
    return (node: Node) => {
      // RFC-016 Phase 5: LOD (Level of Detail) optimization
      const mass = node.val || 10;
      const detail = mass > 20 ? 32 : mass > 5 ? 16 : 8;
      
      const geometry = new THREE.SphereGeometry(Math.sqrt(mass) * 1.5, detail, detail);
      
      // Map red_shift to color (0.0 -> Cyan, 1.0 -> Red)
      const redShift = (node as any).red_shift || 0;
      const baseColor = new THREE.Color(0x00ffff);
      const shiftColor = new THREE.Color(0xff0000);
      const finalColor = baseColor.clone().lerp(shiftColor, redShift);

      const material = new THREE.MeshPhongMaterial({
        color: finalColor,
        transparent: true,
        opacity: 0.9,
        emissive: finalColor,
        emissiveIntensity: 0.6,
      });

      const sphere = new THREE.Mesh(geometry, material);

      // Bio-resonant aura - Only for significant nodes (LOD)
      if (mass > 5) {
        const auraGeometry = new THREE.SphereGeometry(Math.sqrt(mass) * 2.2, detail, detail);
        const auraMaterial = new THREE.MeshBasicMaterial({
          color: finalColor,
          transparent: true,
          opacity: 0.1,
          side: THREE.BackSide
        });
        const aura = new THREE.Mesh(auraGeometry, auraMaterial);
        sphere.add(aura);
      }

      return sphere;
    };
  }, []);

  return (
    <div className="w-full h-full bg-black">
      <ForceGraph3D
        ref={fgRef}
        graphData={graphData}
        nodeLabel="name"
        nodeAutoColorBy="type"
        linkDirectionalParticles={3}
        linkDirectionalParticleSpeed={d => (d as any).tension * 0.02 || 0.01}
        nodeThreeObject={nodeThreeObject}
        nodeThreeObjectExtend={false}
        backgroundColor="#000000"
        onNodeDrag={(node, translate) => {
          // Visual feedback during drag: Increase brightness
          if (node.__threeObj) {
            const mesh = node.__threeObj as THREE.Mesh;
            if (mesh.material instanceof THREE.MeshPhongMaterial) {
              mesh.material.opacity = 1.0;
            }
          }
        }}
        onNodeDragEnd={node => {
          // RFC-016 Phase 3: Bi-directional control
          const newMass = (node.val || 10) * 1.2;
          console.log(`🎮 Sending UI Influence: ${node.id} mass -> ${newMass}`);
          
          if (socketRef.current && socketRef.current.readyState === WebSocket.OPEN) {
            socketRef.current.send(JSON.stringify({
              type: 'update_mass',
              id: node.id,
              mass: newMass
            }));
          }
        }}
      />
    </div>
  );
};
