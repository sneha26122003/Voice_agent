import httpx
import asyncio
import sys

async def check():
    print("=" * 45)
    print("  Voice AI Desktop Agent — Health Check")
    print("=" * 45)

    checks = {
        "Backend API":    "http://localhost:8000/health",
        "Memory health":  "http://localhost:8000/memory/health",
        "Security stats": "http://localhost:8000/security/stats",
        "Full health":    "http://localhost:8000/health/full",
    }

    all_ok = True
    async with httpx.AsyncClient(timeout=5) as client:
        for name, url in checks.items():
            try:
                r = await client.get(url)
                if r.status_code == 200:
                    print(f"  [OK]   {name}")
                else:
                    print(f"  [FAIL] {name} — status {r.status_code}")
                    all_ok = False
            except Exception as e:
                print(f"  [DOWN] {name} — {e}")
                all_ok = False

    print("=" * 45)
    if all_ok:
        print("  System status: HEALTHY")
        print("  Frontend: http://localhost:5173")
        print("  Backend:  http://localhost:8000/docs")
    else:
        print("  System status: DEGRADED — check logs")
    print("=" * 45)
    return all_ok

if __name__ == "__main__":
    ok = asyncio.run(check())
    sys.exit(0 if ok else 1)