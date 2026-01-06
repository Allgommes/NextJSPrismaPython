/**
 * POST /api/slides
 * Add slide content to a presentation
 */

import { NextRequest, NextResponse } from 'next/server';
import { prisma } from '@/lib/prisma';

export async function POST(request: NextRequest) {
  try {
    const { presentationId, slideNumber, header, bodyText } = await request.json();

    if (!presentationId || slideNumber === undefined || !header || !bodyText) {
      return NextResponse.json(
        { error: 'Missing required fields: presentationId, slideNumber, header, bodyText' },
        { status: 400 }
      );
    }

    // Verify presentation exists
    const presentation = await prisma.presentation.findUnique({
      where: { id: presentationId },
    });

    if (!presentation) {
      return NextResponse.json(
        { error: `Presentation ${presentationId} not found` },
        { status: 404 }
      );
    }

    // Create or update slide content
    const slide = await prisma.slideContent.upsert({
      where: {
        presentationId_slideNumber: {
          presentationId,
          slideNumber,
        },
      },
      update: {
        header,
        bodyText,
      },
      create: {
        presentationId,
        slideNumber,
        header,
        bodyText,
      },
    });

    return NextResponse.json(slide, { status: 201 });
  } catch (error) {
    console.error('Error creating/updating slide:', error);
    return NextResponse.json(
      { error: 'Failed to create/update slide' },
      { status: 500 }
    );
  }
}
