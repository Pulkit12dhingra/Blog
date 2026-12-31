import asyncio
from vendor import VENDORS, fetch

async def heartbeat():
    await asyncio.sleep(0.05)
    print("heartbeat")

async def main(offload):
    task = asyncio.create_task(heartbeat())
    if offload:
        result = await asyncio.to_thread(fetch, VENDORS[0])
    else:
        result = fetch(VENDORS[0])
    print("vendor:", result)
    await task

if __name__ == "__main__":
    print("blocking:")
    asyncio.run(main(False))
    print("thread:")
    asyncio.run(main(True))
