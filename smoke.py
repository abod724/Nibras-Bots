import os, json, urllib.request, urllib.error, uuid
base=os.getenv("API_URL","http://127.0.0.1:8080")
key=os.environ["GAME_DB_KEY"]
path="/v1/players/"+str(uuid.uuid4())
def call(method,path,expected,data=None,version=None,auth=True):
    headers={"Content-Type":"application/json"}
    if auth: headers["Authorization"]="Bearer "+key
    if version is not None: headers["If-Match"]=str(version)
    req=urllib.request.Request(base+path, data=json.dumps(data).encode() if data is not None else None,headers=headers,method=method)
    try:
        with urllib.request.urlopen(req,timeout=10) as r: status=r.status; body=json.load(r)
    except urllib.error.HTTPError as e: status=e.code; body=json.load(e)
    assert status==expected,(status,expected,body)
    return body
call("GET","/health",401,auth=False)
call("GET","/health",200)
call("POST",path,201,{"wood":5})
assert call("GET",path,200)["data"]["wood"]==5
call("POST",path,409,{"wood":0})
call("PUT",path,200,{"wood":6},1)
call("PUT",path,409,{"wood":0},1)
call("DELETE",path,200,version=2)
call("GET",path,404)
print("CRUD, authorization and stale-write checks passed")
