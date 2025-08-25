import asyncio

class KVStore:
    def __init__(self):
        self._store = {}

    def set(self, key, value):
        """Store the value for the key."""
        self._store[key] = value
        return "OK" 

    def get(self, key):
        """Retrieve the value for the key. Returns None if key doesn't exist."""
        return self._store.get(key, None)
    

class KVServerProtocol(asyncio.Protocol):
    def __init__(self, kv_store):
        # Each connection gets a reference to the same shared KVStore
        self.kv_store = kv_store
        self.transport = None

    def connection_made(self, transport):
        """Called when a client connects."""
        self.transport = transport
        print(f"Client connected: {transport.get_extra_info('peername')}")

    def data_received(self, data):
        """Called when data is received from client"""
        try:
            message = data.decode().strip()
            parts = message.split()
            if not parts:
                return
            
            command = parts[0].upper()
            if command == "SET" and len(parts) == 3:
                key, value = parts[1], parts[2]
                response = self.kv_store.set(key, value)
            elif command == "GET" and len(parts) == 2:
                key = parts[1]
                response = self.kv_store.get(key)
                if response is None:
                    response = "ERROR: Key not found"
            else: 
                response = "ERROR: Invalid command. Use 'SET <key> <value>' or 'GET <key>'."
            
            # Send the response back to the client
            self.transport.write(f"{response}\n".encode())

        except Exception as e:
            self.transport.write(f"ERROR: {e}\n".encode())
            return
        
async def main(host='127.0.0.1', port=8888):
    kv_store = KVStore()
    loop = asyncio.get_running_loop()
    server = await loop.create_server(
        lambda: KVServerProtocol(kv_store),
        host, port
    )

    print(f"Server started on {host}:{port}")
    async with server:
        await server.serve_forever()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Server shut down.")