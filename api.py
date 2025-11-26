from fastapi import FastAPI
from datetime import datetime
import os
import socket

app = FastAPI()

@app.get('/health')
async def health():
    return {
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'pod_name': os.environ.get('HOSTNAME', socket.gethostname()),
        'pod_ip': socket.gethostbyname(socket.gethostname())
    }