import { NextResponse } from 'next/server';
import sqlite3 from 'better-sqlite3';

const DB_PATH = '/Volumes/Model/Workspace/SharedBrain/07-memory/02-state/event_log.db';

export interface AuditLogEntry {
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

export async function GET(request: Request) {
  try {
    const { searchParams } = new URL(request.url);
    const typeFilter = searchParams.get('type') || 'all';
    const resultFilter = searchParams.get('result') || 'all';
    const limit = parseInt(searchParams.get('limit') || '50');

    const db = sqlite3(DB_PATH);

    let query = 'SELECT id, timestamp, type, payload FROM events WHERE type LIKE ?';
    const params: string[] = ['%audit%'];

    const rows = db.prepare(query).all(...params) as Array<{
      id: string;
      timestamp: number;
      type: string;
      payload: string;
    }>;

    // Parse payload and filter
    let auditLogs: AuditLogEntry[] = rows.map((row) => {
      const payload = JSON.parse(row.payload);
      const date = new Date(row.timestamp * 1000);

      // Determine result from permitted field
      let result: 'success' | 'failed' | 'warning' = 'success';
      if (payload.permitted === 'denied') {
        result = 'failed';
      } else if (payload.permitted === 'warning') {
        result = 'warning';
      }

      return {
        id: row.id,
        timestamp: date.toISOString().replace('T', ' ').substring(0, 19),
        type: row.type.replace('audit_', ''),
        actor: payload.actor || 'unknown',
        path: payload.path || '',
        mode: payload.mode || '',
        permitted: payload.permitted || '',
        layer: payload.layer || 0,
        result,
      };
    });

    // Apply type filter
    if (typeFilter !== 'all') {
      auditLogs = auditLogs.filter((log) => log.type === typeFilter);
    }

    // Apply result filter
    if (resultFilter !== 'all') {
      auditLogs = auditLogs.filter((log) => log.result === resultFilter);
    }

    // Sort by timestamp descending and limit
    auditLogs = auditLogs
      .sort((a, b) => b.timestamp.localeCompare(a.timestamp))
      .slice(0, limit);

    db.close();

    return NextResponse.json({
      status: 'success',
      total: auditLogs.length,
      logs: auditLogs,
    });
  } catch (error) {
    console.error('Error fetching audit logs:', error);
    return NextResponse.json(
      { status: 'error', message: 'Failed to fetch audit logs' },
      { status: 500 }
    );
  }
}
