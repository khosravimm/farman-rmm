import asyncio, json, base64, uuid, os
from mcp import types
from ghost_provider import GhostProvider

def install(mcp, enqueue, status, result, root):
    schemas=json.loads((root/'skills/ghost-native/tools.json').read_text())
    names={t['name'] for t in schemas}
    device_id=int(os.environ.get('FARMAN_GHOST_DEVICE_ID','1'))
    transport=os.environ.get('FARMAN_GHOST_TRANSPORT',r'D:\AI-LAB\Releases\Ghost\0.24.8\transport')
    task_name=os.environ.get('FARMAN_GHOST_TASK','Farman-Ghost-MCP-Invoke')
    timeout=int(os.environ.get('FARMAN_GHOST_TIMEOUT','1500'))
    linux_schemas=json.loads((root/'skills/ghost-native/linux-tools.json').read_text(encoding='utf-8'))
    linux_device_id=int(os.environ.get('FARMAN_GHOST_LINUX_DEVICE_ID','4'))
    linux_prefix=os.environ.get('FARMAN_GHOST_LINUX_PREFIX','lab_gitlab_')
    class Client:
        async def request(self, method, params):
            if method=='tools/list': return {'tools':schemas}
            req=base64.b64encode(json.dumps({'jsonrpc':'2.0','id':2,'method':method,'params':params},ensure_ascii=False).encode()).decode()
            script=r"""
$ErrorActionPreference='Stop'
$d='__TRANSPORT__'
Remove-Item "$d\call.json","$d\error.txt" -ErrorAction SilentlyContinue
[IO.File]::WriteAllText("$d\request.json",[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('__REQ__')))
Start-ScheduledTask -TaskName '__TASK__'
while($true){
 if(Test-Path "$d\call.json"){Get-Content "$d\call.json" -Raw;exit 0}
 if(Test-Path "$d\error.txt"){throw (Get-Content "$d\error.txt" -Raw)}
 Start-Sleep -Milliseconds 500
}
""".replace('__REQ__',req).replace('__TRANSPORT__',transport.replace("'","''")).replace('__TASK__',task_name.replace("'","''"))
            j=enqueue(device_id,'powershell',script,timeout,str(uuid.uuid4()))
            while True:
                j=status(j['id'])
                if j['state'] in ('done','failed','cancelled','expired'):break
                await asyncio.sleep(1)
            if j['state']!='done':raise RuntimeError('Ghost job '+j['id']+' '+j['state'])
            r=result(json.loads(j['result'])['run_id'])
            if r.get('exit_code')!=0 or r.get('truncated') or r.get('timed_out'):raise RuntimeError('Ghost transport output incomplete')
            v=json.loads(r['output'])['tools']
            if 'error' in v:raise RuntimeError(str(v['error']))
            return v['result']
    provider=GhostProvider(Client())
    linux_names={f'{linux_prefix}{t["name"]}':t["name"] for t in linux_schemas}
    async def linux_call(name, arguments):
        payload=json.dumps({'jsonrpc':'2.0','id':2,'method':'tools/call','params':{'name':name,'arguments':arguments}},ensure_ascii=False)
        encoded=base64.b64encode(payload.encode()).decode()
        script="""set -euo pipefail
python3 - <<'PY'
import subprocess,json,base64
p=subprocess.Popen(['/opt/farman/ghost/0.24.8/ghost-mcp'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
try:
 for req in [{'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'farman','version':'0.2.0'}}},{'jsonrpc':'2.0','method':'notifications/initialized'},json.loads(base64.b64decode('__PAYLOAD__'))]:
  p.stdin.write(json.dumps(req)+'\\n');p.stdin.flush()
  if 'id' in req:
   while True:
    line=p.stdout.readline()
    if not line: raise RuntimeError('Ghost closed stdout')
    response=json.loads(line)
    if response.get('id')==req['id']:break
   if 'error' in response:raise RuntimeError(str(response['error']))
 print(json.dumps(response['result'],ensure_ascii=False))
finally:
 p.terminate();p.wait(timeout=5)
PY
""".replace('__PAYLOAD__',encoded)
        j=enqueue(linux_device_id,'bash',script,timeout,str(uuid.uuid4()))
        while True:
            j=status(j['id'])
            if j['state'] in ('done','failed','cancelled','expired'):break
            await asyncio.sleep(1)
        if j['state']!='done':raise RuntimeError('Ghost job '+j['id']+' '+j['state'])
        r=result(json.loads(j['result'])['run_id'])
        if r.get('exit_code')!=0 or r.get('truncated') or r.get('timed_out'):raise RuntimeError('Ghost transport output incomplete')
        return types.CallToolResult.model_validate(json.loads(r['output'].strip().splitlines()[-1]))

    @mcp._mcp_server.list_tools()
    async def list_all():
        return await mcp.list_tools()+[types.Tool.model_validate(t) for t in await provider.list_tools()]+[types.Tool.model_validate(dict(t,name=linux_prefix+t['name'])) for t in linux_schemas]
    @mcp._mcp_server.call_tool(validate_input=False)
    async def call_all(name,arguments):
        if name in linux_names:return await linux_call(linux_names[name],arguments)
        if name in names:return types.CallToolResult.model_validate(await provider.call_tool(name,arguments))
        return await mcp.call_tool(name,arguments)

