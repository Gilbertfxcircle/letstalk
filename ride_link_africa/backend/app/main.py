from fastapi import FastAPI, WebSocket
from app.api.routes import router
from app.db.session import Base, engine

app = FastAPI(title="Ride Link Africa")
Base.metadata.create_all(bind=engine)
app.include_router(router, prefix="/api")

@app.get('/health')
def health():
    return {"status": "ok"}

@app.websocket('/ws/tracking/{ride_id}')
async def tracking_ws(websocket: WebSocket, ride_id: int):
    await websocket.accept()
    while True:
        data = await websocket.receive_json()
        await websocket.send_json({"ride_id": ride_id, "echo": data, "message": "Live location update received"})
