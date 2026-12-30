import { NextResponse } from "next/server";

export async function POST(request: Request) {
  try {
    const form = await request.formData();
    const response = await fetch(`${process.env.BACKEND_URL}/api/documents/upload`, {
      method: "POST",
      body: form,
      cache: "no-store",
    });
    const data = await response.json();
    return NextResponse.json(data, { status: response.status });
  } catch {
    return NextResponse.json(
      { detail: "Cannot connect to NEXUS backend." },
      { status: 503 }
    );
  }
}
