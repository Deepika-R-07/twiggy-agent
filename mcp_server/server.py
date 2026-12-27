import os,httpx
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
load_dotenv();API=os.getenv("API_BASE_URL","http://127.0.0.1:8000");mcp=FastMCP("Twiggy Genie Food Ordering")
def req(method,path,token=None,params=None,data=None):
 try:r=httpx.request(method,API+path,headers={"Authorization":f"Bearer {token}"} if token else {},params=params,json=data,timeout=30);r.raise_for_status();return r.json()
 except httpx.HTTPStatusError as e:return {"error":e.response.status_code,"detail":e.response.text}
 except httpx.RequestError as e:return {"error":"connection_error","detail":str(e)}
@mcp.tool()
def search_restaurants(search:str="",city:str="",cuisine:str="")->dict:
 """Search restaurants by name, cuisine, or city."""
 return req("GET","/api/restaurants",params={"search":search,"city":city,"cuisine":cuisine})
@mcp.tool()
def get_menu(restaurant_id:str)->dict:
 """Get restaurant menu by ID, for example R001."""
 return req("GET",f"/api/restaurants/{restaurant_id}/menu")
@mcp.tool()
def search_dishes(search:str="",vegetarian:bool=False,max_price:float=10000,exclude_allergens:str="")->dict:
 """Search dishes with optional vegetarian, price and allergen filters."""
 return req("GET","/api/dishes",params={"search":search,"vegetarian":vegetarian,"max_price":max_price,"exclude_allergens":exclude_allergens})
@mcp.tool()
def add_to_cart(dish_id:str,quantity:int,auth_token:str)->dict:
 """Add dish by dataset ID to authenticated cart."""
 return req("POST","/api/cart/add",token=auth_token,data={"dish_id":dish_id,"quantity":quantity})
@mcp.tool()
def view_cart(auth_token:str)->dict:
 """View authenticated user's cart."""
 return req("GET","/api/cart",token=auth_token)
@mcp.tool()
def update_cart(dish_id:str,quantity:int,auth_token:str)->dict:
 """Set cart quantity for dish ID."""
 return req("PUT","/api/cart/update",token=auth_token,data={"dish_id":dish_id,"quantity":quantity})
@mcp.tool()
def remove_from_cart(dish_id:str,auth_token:str)->dict:
 """Remove dish ID from cart."""
 return req("DELETE",f"/api/cart/remove/{dish_id}",token=auth_token)
@mcp.tool()
def preview_order(address:str="Address not supplied",budget:float=0,auth_token:str="")->dict:
 """Preview cart and return 5-minute confirmation ID after budget check."""
 data={"address":address};data["budget"]=budget if budget>0 else None
 return req("POST","/api/orders/preview",token=auth_token,data=data)
@mcp.tool()
def place_order(confirmation_id:str,auth_token:str)->dict:
 """Place order only after user explicitly confirms preview."""
 return req("POST","/api/orders/confirm",token=auth_token,data={"confirmation_id":confirmation_id})
@mcp.tool()
def track_order(order_id:str,auth_token:str)->dict:
 """Track an existing order by ID."""
 return req("GET",f"/api/orders/track/{order_id}",token=auth_token)
@mcp.tool()
def cancel_order(order_id:str,auth_token:str)->dict:
 """Cancel an existing order by ID."""
 return req("POST",f"/api/orders/cancel/{order_id}",token=auth_token)
if __name__=="__main__":mcp.run(transport="streamable-http")
