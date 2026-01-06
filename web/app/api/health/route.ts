/**
 * GET /api/health
 * Health check endpoint with Alchemy and Flask status
 */

import { NextRequest, NextResponse } from 'next/server';
import { prisma } from '@/lib/prisma';
import { flaskClient } from '@/lib/flask-client';
import { alchemyService } from '@/lib/alchemy-service';

export async function GET(request: NextRequest) {
  try {
    // Check database connection
    let dbHealthy = false;
    try {
      await prisma.user.count();
      dbHealthy = true;
    } catch (error) {
      console.error('Database health check failed:', error);
    }

    // Check Flask API
    let flaskHealthy = false;
    try {
      flaskHealthy = await flaskClient.health();
    } catch (error) {
      console.error('Flask health check failed:', error);
    }

    // Check Alchemy (if configured)
    let alchemyHealthy = false;
    try {
      alchemyHealthy = await alchemyService.isHealthy();
    } catch (error) {
      console.error('Alchemy health check failed:', error);
    }

    const allHealthy = dbHealthy && flaskHealthy;

    return NextResponse.json(
      {
        status: allHealthy ? 'healthy' : 'degraded',
        timestamp: new Date().toISOString(),
        services: {
          database: dbHealthy ? 'up' : 'down',
          flask: flaskHealthy ? 'up' : 'down',
          alchemy: alchemyHealthy ? 'up' : 'down',
        },
      },
      { status: allHealthy ? 200 : 503 }
    );
  } catch (error) {
    console.error('Health check error:', error);
    return NextResponse.json(
      {
        status: 'unhealthy',
        error: 'Health check failed',
      },
      { status: 500 }
    );
  }
}
