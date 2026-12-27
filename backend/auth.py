import secrets
from fastapi import APIRouter,HTTPException,Header
from .database import users_collection
from .models import RegisterRequest,LoginRequest
router=APIRouter(prefix="/api/auth",tags=["auth"])
@router.post("/register")
def register(b:RegisterRequest):
 if users_collection is None: raise HTTPException(503,"MongoDB not configured")
 email=b.email.strip().lower()
 if users_collection.find_one({"email":email}): raise HTTPException(409,"Email already registered")
 token=secrets.token_urlsafe(32); users_collection.insert_one({"email":email,"password":b.password,"city":b.city,"diet":b.diet,"allergens":b.allergens,"budget":b.budget,"token":token})
 return {"message":"Registered","token":token,"profile":{"email":email,"city":b.city,"diet":b.diet,"allergens":b.allergens,"budget":b.budget}}
@router.post("/login")
def login(b:LoginRequest):
 if users_collection is None: raise HTTPException(503,"MongoDB not configured")
 u=users_collection.find_one({"email":b.email.strip().lower(),"password":b.password})
 if not u: raise HTTPException(401,"Invalid email or password")
 token=u.get("token") or secrets.token_urlsafe(32); users_collection.update_one({"_id":u["_id"]},{"$set":{"token":token}})
 return {"message":"Login successful","token":token,"profile":{"email":u["email"],"city":u.get("city","Chennai"),"diet":u.get("diet","any"),"allergens":u.get("allergens",[]),"budget":u.get("budget",2000)}}
def get_current_user(authorization:str=Header(default="")):
 if users_collection is None: raise HTTPException(503,"MongoDB not configured")
 token=authorization.replace("Bearer ","").strip(); u=users_collection.find_one({"token":token}) if token else None
 if not u: raise HTTPException(401,"Missing or invalid bearer token")
 return u
