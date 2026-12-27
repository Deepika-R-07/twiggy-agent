from fastapi import FastAPI,HTTPException,Query,Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from datetime import datetime,timedelta,timezone
import secrets
from .database import *
from .auth import router as auth_router,get_current_user
from .models import CartAddRequest,CartUpdateRequest,OrderPreviewRequest,OrderConfirmRequest
app=FastAPI(title="Twiggy Genie Commerce API",version="1.0.0")
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
app.include_router(auth_router)
@app.on_event("startup")
def startup(): connect_database()
@app.get("/")
def root(): return {"message":"Twiggy Genie API is running","docs":"/docs"}
@app.get("/api/health")
def health(): return {"status":"ok","service":"twiggy-genie-api"}
@app.get("/api/restaurants")
def restaurants(search:str="",city:str="",cuisine:str="",limit:int=Query(20,ge=1,le=100)):
 ensure_db(restaurants_collection); q={}
 if search:q={"$or":[{"name":{"$regex":search,"$options":"i"}},{"cuisine":{"$regex":search,"$options":"i"}},{"city":{"$regex":search,"$options":"i"} }]}
 if city:q["city"]={"$regex":city,"$options":"i"}
 if cuisine:q["cuisine"]={"$regex":cuisine,"$options":"i"}
 a=list(restaurants_collection.find(q,{"_id":0}).limit(limit));return {"count":len(a),"restaurants":a}
@app.get("/api/restaurants/{rid}")
def restaurant(rid:str):
 ensure_db(restaurants_collection);r=restaurants_collection.find_one({"id":rid.upper()},{"_id":0})
 if not r:raise HTTPException(404,"Restaurant not found")
 return r
@app.get("/api/restaurants/{rid}/menu")
def menu(rid:str):
 ensure_db(dishes_collection);a=list(dishes_collection.find({"restaurant_id":rid.upper()},{"_id":0}))
 if not a:raise HTTPException(404,"Menu not found")
 return {"restaurant_id":rid.upper(),"count":len(a),"dishes":a}
@app.get("/api/dishes")
def dishes(search:str="",vegetarian:bool=False,jain_friendly:bool=False,max_price:float=Query(10000,ge=0),max_spice:int=Query(5,ge=1,le=5),exclude_allergens:str="",limit:int=Query(30,ge=1,le=100)):
 ensure_db(dishes_collection);q={}
 if search:q={"$or":[{"name":{"$regex":search,"$options":"i"}},{"category":{"$regex":search,"$options":"i"}}]}
 excluded={x.strip().lower() for x in exclude_allergens.split(",") if x.strip()};out=[]
 for d in dishes_collection.find(q,{"_id":0}):
  try:p=float(d.get("price",0))
  except:continue
  if p>max_price or int(d.get("spice_level",0))>max_spice:continue
  if vegetarian and str(d.get("veg_type","")).lower()!="veg":continue
  if jain_friendly and str(d.get("jain_friendly","")).lower() not in ("true","1"):continue
  al=d.get("allergens",[]);al=al.split(";") if isinstance(al,str) else al
  if excluded.intersection({str(x).lower() for x in al}):continue
  out.append(d)
 return {"count":min(len(out),limit),"dishes":out[:limit]}
def cart(uid):return carts_collection.find_one({"user_id":str(uid)}) or {"user_id":str(uid),"items":[]}
def total(items):return round(sum(float(i["price"])*int(i["quantity"]) for i in items),2)
@app.post("/api/cart/add")
def add(b:CartAddRequest,u=Depends(get_current_user)):
 ensure_db(dishes_collection);ensure_db(carts_collection);d=dishes_collection.find_one({"id":b.dish_id},{"_id":0})
 if not d:raise HTTPException(404,"Dish ID not found")
 r=restaurants_collection.find_one({"id":d["restaurant_id"]}) if restaurants_collection is not None else None
 if r and not r.get("is_open",True):raise HTTPException(400,"Restaurant is closed")
 c=cart(u["_id"]);found=False
 for i in c["items"]:
  if i["dish_id"]==b.dish_id:i["quantity"]+=b.quantity;found=True;break
 if not found:c["items"].append({"dish_id":d["id"],"name":d["name"],"restaurant_id":d["restaurant_id"],"price":float(d["price"]),"quantity":b.quantity,"veg_type":d.get("veg_type","unknown"),"allergens":d.get("allergens",[]),"prep_minutes":d.get("prep_minutes",15)})
 carts_collection.replace_one({"user_id":str(u["_id"])},c,upsert=True);return {"message":"Dish added","items":c["items"],"total":total(c["items"])}
@app.get("/api/cart")
def view_cart(u=Depends(get_current_user)):
 c=cart(u["_id"]);return {"items":c["items"],"total":total(c["items"]),"count":len(c["items"])}
@app.put("/api/cart/update")
def update(b:CartUpdateRequest,u=Depends(get_current_user)):
 c=cart(u["_id"]);found=False
 for i in c["items"]:
  if i["dish_id"]==b.dish_id:i["quantity"]=b.quantity;found=True
 if not found:raise HTTPException(404,"Dish not in cart")
 carts_collection.replace_one({"user_id":str(u["_id"])},c,upsert=True);return {"message":"Cart updated","items":c["items"]}
@app.delete("/api/cart/remove/{dish_id}")
def remove(dish_id:str,u=Depends(get_current_user)):
 c=cart(u["_id"]);c["items"]=[i for i in c["items"] if i["dish_id"]!=dish_id];carts_collection.replace_one({"user_id":str(u["_id"])},c,upsert=True);return {"message":"Removed","items":c["items"]}
@app.post("/api/orders/preview")
def preview(b:OrderPreviewRequest,u=Depends(get_current_user)):
 ensure_db(previews_collection);c=cart(u["_id"]);t=total(c["items"])
 if not c["items"]:raise HTTPException(400,"Cart is empty")
 budget=float(b.budget if b.budget is not None else u.get("budget",2000))
 if t>budget:raise HTTPException(400,f"Total ₹{t:.2f} exceeds budget ₹{budget:.2f}. Change cart or budget.")
 cid=secrets.token_urlsafe(16);previews_collection.insert_one({"confirmation_id":cid,"user_id":str(u["_id"]),"items":c["items"],"total":t,"budget":budget,"address":b.address,"expires_at":datetime.now(timezone.utc)+timedelta(minutes=5),"status":"pending"})
 return {"message":"Preview ready; explicit confirmation required","confirmation_id":cid,"items":c["items"],"total":t,"budget":budget,"address":b.address,"expires_in_minutes":5}
@app.post("/api/orders/confirm")
def confirm(b:OrderConfirmRequest,u=Depends(get_current_user)):
 ensure_db(previews_collection);ensure_db(orders_collection);p=previews_collection.find_one({"confirmation_id":b.confirmation_id,"user_id":str(u["_id"]),"status":"pending"})
 if not p:raise HTTPException(404,"Preview not found or already used")
 exp=p["expires_at"];exp=exp.replace(tzinfo=timezone.utc) if exp.tzinfo is None else exp
 if datetime.now(timezone.utc)>exp:raise HTTPException(400,"Preview expired; preview again")
 oid="TG-"+secrets.token_hex(4).upper();eta=sum(int(i.get("prep_minutes",15))*int(i["quantity"]) for i in p["items"])
 o={"order_id":oid,"user_id":str(u["_id"]),"items":p["items"],"total":p["total"],"address":p["address"],"status":"confirmed","created_at":datetime.now(timezone.utc).isoformat(),"eta_minutes":eta};orders_collection.insert_one(o);previews_collection.update_one({"_id":p["_id"]},{"$set":{"status":"used"}});carts_collection.replace_one({"user_id":str(u["_id"])},{"user_id":str(u["_id"]),"items":[]},upsert=True);return {"message":"Order placed","order_id":oid,"total":o["total"],"status":o["status"],"eta_minutes":eta}
@app.get("/api/orders/track/{oid}")
def track(oid:str,u=Depends(get_current_user)):
 ensure_db(orders_collection);o=orders_collection.find_one({"order_id":oid,"user_id":str(u["_id"])},{"_id":0})
 if not o:raise HTTPException(404,"Order not found")
 return o
@app.post("/api/orders/cancel/{oid}")
def cancel(oid:str,u=Depends(get_current_user)):
 ensure_db(orders_collection);o=orders_collection.find_one({"order_id":oid,"user_id":str(u["_id"])})
 if not o:raise HTTPException(404,"Order not found")
 if o.get("status") in ("delivered","cancelled"):raise HTTPException(400,"Order cannot be cancelled")
 orders_collection.update_one({"_id":o["_id"]},{"$set":{"status":"cancelled"}});return {"message":"Order cancelled","order_id":oid,"status":"cancelled"}

# Serve the simple browser UI at /ui on the same deployed host.
app.mount("/ui", StaticFiles(directory="frontend", html=True), name="frontend")
