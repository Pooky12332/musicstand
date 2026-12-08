from fastapi import WebSocket


## Connection Manager ##
# Manages the websocket for the frontend to listen to
class ConnectionManager:
	def __init__(self):
		self.active_connections: list[WebSocket] = []

	async def connect(self, websocket: WebSocket):
		await websocket.accept()
		self.active_connections.append(websocket)

	def disconnect(self, websocket: WebSocket):
		self.active_connections.remove(websocket)

	async def broadcast(self, data: dict):
		for connection in self.active_connections:
			await connection.send_json(data)


# One shared instance, used by both the /ws route and the scanner
manager = ConnectionManager()
