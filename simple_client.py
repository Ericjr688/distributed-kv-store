import asyncio

async def test_client():
    reader, writer = await asyncio.open_connection('127.0.0.1', 8888)
    
    # Test a SET command
    writer.write(b"SET greeting hello\n")
    await writer.drain()  # Ensure the data is sent
    response = await reader.readline()
    print(f"Server replied to SET: {response.decode().strip()}")
    
    # Test a GET command
    writer.write(b"GET greeting\n")
    await writer.drain()
    response = await reader.readline()
    print(f"Server replied to GET: {response.decode().strip()}")
    
    writer.close()
    await writer.wait_closed()

asyncio.run(test_client())