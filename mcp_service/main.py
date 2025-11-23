"""MCP Tool Service - FastAPI server providing file and exec tools"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import subprocess
from pathlib import Path
import shutil

app = FastAPI(title="MCP Tool Service")

class ReadFileRequest(BaseModel):
    path: str

class WriteFileRequest(BaseModel):
    path: str
    content: str

class ExecRequest(BaseModel):
    cmd: str
    args: list[str]
    container_id: str = None

# Security: restrict to workspace root
WORKSPACE_ROOT = os.getenv("WORKSPACE_ROOT", "/tmp/workspaces/battles")

def validate_path(path: str, battle_id: str) -> Path:
    """Ensure path is within allowed workspace"""
    base = Path(WORKSPACE_ROOT) / battle_id / "repo"
    target = (base / path).resolve()
    
    if not str(target).startswith(str(base)):
        raise HTTPException(status_code=403, detail="Path escape attempt detected")
    
    return target

@app.post("/tools/readFile")
async def read_file(req: ReadFileRequest, battle_id: str):
    """Read file from workspace"""
    try:
        file_path = validate_path(req.path, battle_id)
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="File not found")
        
        with open(file_path, 'r') as f:
            content = f.read()
        
        return {"content": content, "path": req.path}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/tools/writeFile")
async def write_file(req: WriteFileRequest, battle_id: str):
    """Write file to workspace"""
    try:
        file_path = validate_path(req.path, battle_id)
        print(f"📝 Writing to: {file_path}")
        print(f"   Content length: {len(req.content)} bytes")
        
        # Create backup
        if file_path.exists():
            backup_path = file_path.with_suffix(file_path.suffix + '.bak')
            shutil.copy2(file_path, backup_path)
            print(f"   Created backup: {backup_path}")
        
        # Ensure directory exists
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, 'w') as f:
            bytes_written = f.write(req.content)
        
        print(f"   ✅ Wrote {bytes_written} bytes successfully")
        
        return {"status": "ok", "path": req.path, "bytes_written": bytes_written}
    except HTTPException:
        raise
    except Exception as e:
        print(f"   ❌ Write failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/tools/exec")
async def exec_command(req: ExecRequest):
    """Execute command in Docker container"""
    try:
        container_id = req.container_id
        if not container_id:
            raise HTTPException(status_code=400, detail="container_id required")
        
        # Build docker exec command
        full_cmd = ["docker", "exec", container_id, req.cmd] + req.args
        
        result = subprocess.run(
            full_cmd,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "exit_code": result.returncode
        }
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=408, detail="Command timeout")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
